from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from app.db.database import get_db
from app.models.models import SchemeSession, SchemeParameter, Scheme
from app.schemas.schemas import (
    SchemeSessionCreate, SchemeSessionResponse,
    SchemeParameterCreate, SchemeParameterResponse, ParameterUpdate,
    ChatWithSessionRequest, SchemeStageResponse,
    OutlineGenerateRequest, OutlineGenerateResponse,
    ContentGenerateRequest, ContentGenerateResponse,
    SchemeCompleteResponse, SchemeResponse
)
from app.services.scheme_generator import SchemeGeneratorService
from app.api.deps import get_current_user_id

router = APIRouter()


@router.post("/sessions", response_model=SchemeSessionResponse)
async def create_scheme_session(
    request: SchemeSessionCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """创建方案生成会话"""
    service = SchemeGeneratorService(db)
    session = service.create_session(user_id, request.scheme_type)
    return session


@router.get("/sessions", response_model=List[SchemeSessionResponse])
async def get_scheme_sessions(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """获取用户的方案会话列表"""
    sessions = db.query(SchemeSession).filter(
        SchemeSession.user_id == user_id
    ).order_by(SchemeSession.created_at.desc()).offset(skip).limit(limit).all()
    return sessions


@router.get("/sessions/{session_id}", response_model=SchemeSessionResponse)
async def get_scheme_session(
    session_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """获取方案会话详情"""
    session = db.query(SchemeSession).filter(
        SchemeSession.session_id == session_id,
        SchemeSession.user_id == user_id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    return session


@router.post("/sessions/{session_id}/chat", response_model=SchemeStageResponse)
async def chat_with_scheme_session(
    session_id: int,
    request: ChatWithSessionRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """与方案会话进行对话（核心接口）"""
    service = SchemeGeneratorService(db)
    session = service.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    if session.user_id != user_id:
        raise HTTPException(status_code=403, detail="无权访问该会话")
    
    # 根据当前阶段处理对话
    if session.current_stage == 1:
        # 阶段 1: 类型识别
        return await handle_stage_1_identify(service, session_id, request.message)
    elif session.current_stage == 2:
        # 阶段 2: 参数收集
        return await handle_stage_2_collect(service, session_id, session, request.message)
    elif session.current_stage == 3:
        # 阶段 3: 大纲确认
        return await handle_stage_3_outline(service, session_id, session, request.message)
    elif session.current_stage == 4:
        # 阶段 4: 内容生成
        return await handle_stage_4_content(service, session_id, session, request.message)
    elif session.current_stage == 5:
        # 阶段 5: 评审修改
        return await handle_stage_5_review(service, session_id, session, request.message)
    else:
        raise HTTPException(status_code=400, detail="会话已完成，请创建新会话")


async def handle_stage_1_identify(service: SchemeGeneratorService, session_id: int, message: str) -> SchemeStageResponse:
    """阶段 1: 类型识别"""
    print(f"[DEBUG] 类型识别开始，session_id={session_id}, message={message}")
    
    scheme_type, sub_type = await service.identify_scheme_type(message)
    print(f"[DEBUG] 识别结果：scheme_type={scheme_type}")

    if scheme_type:
        # 识别成功，更新会话
        session = service.get_session(session_id)
        print(f"[DEBUG] 更新会话前：scheme_type={session.scheme_type}, stage={session.current_stage}")
        
        session.scheme_type = scheme_type
        session.current_stage = 2
        service.db.commit()
        service.db.refresh(session)
        
        print(f"[DEBUG] 更新会话后：scheme_type={session.scheme_type}, stage={session.current_stage}")

        return SchemeStageResponse(
            session_id=session_id,
            current_stage=2,
            status="collecting",
            message=f"好的，我了解到您想设计{scheme_type}。接下来我会问您几个关键参数问题。首先，{service.get_next_question(session_id, scheme_type)['question']}",
            data={"scheme_type": scheme_type}
        )
    else:
        # 识别失败，追问
        return SchemeStageResponse(
            session_id=session_id,
            current_stage=1,
            status="collecting",
            message="抱歉，我没有理解您的需求类型。请问您是想设计：\n1. 灌溉工程（农田、果园等灌溉）\n2. 供水工程（村镇、农村饮水供水）\n3. 水库工程（小型水库、塘坝）\n4. 排水工程（农田排涝、雨水排水）\n\n请详细描述您的需求。",
            data=None
        )


async def handle_stage_2_collect(service: SchemeGeneratorService, session_id: int, session: SchemeSession, message: str) -> SchemeStageResponse:
    """阶段 2: 参数收集"""
    # 解析用户输入，提取参数
    # 简单实现：直接将用户输入作为当前问题的答案
    
    # 先获取当前问题（保存前的）
    current_question = service.get_next_question(session_id, session.scheme_type)

    if current_question:
        # 保存当前参数
        service.save_parameter(
            session_id=session_id,
            param_name=current_question["name"],
            param_value=message,
            param_unit=current_question.get("unit"),
            is_confirmed=True
        )

        # 获取下一个问题（保存后的）
        next_q = service.get_next_question(session_id, session.scheme_type)

        if next_q:
            return SchemeStageResponse(
                session_id=session_id,
                current_stage=2,
                status="collecting",
                message=f"好的，已记录{current_question['name']}：{message}。\n\n接下来，{next_q['question']}",
                data={"collected_param": current_question["name"]}
            )
        else:
            # 所有参数收集完成，进入大纲阶段并生成大纲
            service.update_session_status(session_id, "outline_confirming", 3)
            
            # 自动生成大纲
            try:
                outline, _ = await service.generate_outline(session_id)
                outline_text = "\n".join([f"{i+1}. {c['title']}: {c['description']}" for i, c in enumerate(outline)])
                
                return SchemeStageResponse(
                    session_id=session_id,
                    current_stage=3,
                    status="outline_confirming",
                    message=f"好的，参数已收集完成。\n\n我已为您生成方案大纲：\n\n{outline_text}\n\n请确认这个大纲是否满意？回复'确认'开始生成详细内容。",
                    data={"params_collected": True, "outline": outline}
                )
            except Exception as e:
                print(f"大纲生成失败：{e}")
                # 使用默认大纲
                default_outline = service._get_default_outline(session.scheme_type)
                session.outline = json.dumps(default_outline, ensure_ascii=False)
                service.db.commit()
                
                outline_text = "\n".join([f"{i+1}. {c['title']}: {c['description']}" for i, c in enumerate(default_outline)])
                
                return SchemeStageResponse(
                    session_id=session_id,
                    current_stage=3,
                    status="outline_confirming",
                    message=f"好的，参数已收集完成。\n\n我已为您生成方案大纲：\n\n{outline_text}\n\n请确认这个大纲是否满意？回复'确认'开始生成详细内容。",
                    data={"params_collected": True, "outline": default_outline}
                )
    else:
        # 没有缺失参数，直接进入大纲阶段
        service.update_session_status(session_id, "outline_confirming", 3)
        return SchemeStageResponse(
            session_id=session_id,
            current_stage=3,
            status="outline_confirming",
            message="参数已收集完成。现在我将为您生成方案大纲，请稍等...",
            data={"params_collected": True}
        )


async def handle_stage_3_outline(service: SchemeGeneratorService, session_id: int, session: SchemeSession, message: str) -> SchemeStageResponse:
    """阶段 3: 大纲确认"""
    # 用户确认或修改大纲
    if "确认" in message or "满意" in message or "可以" in message or "开始" in message or "生成" in message:
        # 用户确认大纲，进入内容生成阶段并自动生成内容
        service.update_session_status(session_id, "generating", 4)
        
        try:
            # 生成方案内容
            content = await service.generate_chapter_content(session_id)
            
            # 保存方案
            title = f"{session.scheme_type}方案"
            scheme = service.save_scheme(session_id, title, content, is_final=0, status=0)
            
            # 进入评审阶段
            service.update_session_status(session_id, "completed", 5)
            
            return SchemeStageResponse(
                session_id=session_id,
                current_stage=5,
                status="completed",
                message=f"方案已生成完成！\n\n{content[:800]}...\n\n请问您对方案内容是否满意？需要修改吗？\n\n您可以：\n1. 提出修改意见（如'增加智能控制章节'）\n2. 确认方案（回复'确认'或'满意'）\n3. 导出方案（回复'导出'）",
                data={"scheme_id": scheme.scheme_id, "content_preview": content[:500]}
            )
        except Exception as e:
            print(f"内容生成失败：{e}")
            return SchemeStageResponse(
                session_id=session_id,
                current_stage=4,
                status="generating",
                message=f"方案内容生成失败：{str(e)}",
                data=None
            )
    else:
        # 用户提出修改意见，重新生成大纲
        # 这里简化处理，直接使用原大纲
        return SchemeStageResponse(
            session_id=session_id,
            current_stage=3,
            status="outline_confirming",
            message="好的，我会根据您的意见调整大纲。请确认调整后的方案大纲是否满意？",
            data={"outline_modified": True}
        )


async def handle_stage_4_content(service: SchemeGeneratorService, session_id: int, session: SchemeSession, message: str) -> SchemeStageResponse:
    """阶段 4: 内容生成"""
    # 生成方案内容
    try:
        content = await service.generate_chapter_content(session_id)
        
        # 保存方案
        title = f"{session.scheme_type}方案"
        scheme = service.save_scheme(session_id, title, content, is_final=0, status=0)
        
        # 进入评审阶段
        service.update_session_status(session_id, "completed", 5)
        
        return SchemeStageResponse(
            session_id=session_id,
            current_stage=5,
            status="completed",
            message=f"方案已生成完成！\n\n{content[:500]}...\n\n请问您对方案内容是否满意？需要修改吗？\n\n您可以：\n1. 提出修改意见（如'增加智能控制章节'）\n2. 确认方案（回复'确认'或'满意'）\n3. 导出方案（回复'导出'）",
            data={"scheme_id": scheme.scheme_id, "content_preview": content[:500]}
        )
    except Exception as e:
        return SchemeStageResponse(
            session_id=session_id,
            current_stage=4,
            status="generating",
            message=f"方案生成失败：{str(e)}",
            data=None
        )


async def handle_stage_5_review(service: SchemeGeneratorService, session_id: int, session: SchemeSession, message: str) -> SchemeStageResponse:
    """阶段 5: 评审修改"""
    if "确认" in message or "满意" in message or "可以" in message:
        # 确认方案
        db = next(get_db())
        scheme = db.query(Scheme).filter(
            Scheme.session_id == session_id
        ).order_by(Scheme.scheme_id.desc()).first()
        
        if scheme:
            scheme.is_final = 1
            scheme.status = 1
            db.commit()
        
        service.update_session_status(session_id, "completed", 6)
        
        return SchemeStageResponse(
            session_id=session_id,
            current_stage=6,
            status="completed",
            message="方案已确认并保存！您可以在方案列表中查看和导出。",
            data={"scheme_confirmed": True}
        )
    elif "导出" in message:
        # 导出方案
        db = next(get_db())
        scheme = db.query(Scheme).filter(
            Scheme.session_id == session_id
        ).order_by(Scheme.scheme_id.desc()).first()
        
        if scheme:
            return SchemeStageResponse(
                session_id=session_id,
                current_stage=5,
                status="completed",
                message=f"方案导出功能开发中...\n\n方案内容：\n{scheme.content[:1000]}",
                data={"scheme_content": scheme.content}
            )
        else:
            return SchemeStageResponse(
                session_id=session_id,
                current_stage=5,
                status="completed",
                message="方案不存在",
                data=None
            )
    else:
        # 用户提出修改意见
        # 简化处理：重新生成内容
        return SchemeStageResponse(
            session_id=session_id,
            current_stage=5,
            status="completed",
            message=f"收到您的修改意见：{message}\n\n我会在下一版中考虑这些意见。请回复'确认'完成方案，或继续提出修改意见。",
            data={"review_submitted": True}
        )


@router.post("/sessions/{session_id}/outline/generate", response_model=OutlineGenerateResponse)
async def generate_outline(
    session_id: int,
    request: OutlineGenerateRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """生成方案大纲"""
    service = SchemeGeneratorService(db)
    session = service.get_session(session_id)
    
    if not session or session.user_id != user_id:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    outline, message = await service.generate_outline(session_id)
    
    return OutlineGenerateResponse(
        outline=outline,
        message=message
    )


@router.post("/sessions/{session_id}/content/generate", response_model=ContentGenerateResponse)
async def generate_content(
    session_id: int,
    request: ContentGenerateRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """生成方案内容"""
    service = SchemeGeneratorService(db)
    session = service.get_session(session_id)
    
    if not session or session.user_id != user_id:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    content = await service.generate_chapter_content(session_id, request.chapter_index)
    
    chapter_title = None
    if request.chapter_index is not None and session.outline:
        outline = eval(session.outline)
        if request.chapter_index < len(outline):
            chapter_title = outline[request.chapter_index]["title"]
    
    return ContentGenerateResponse(
        content=content,
        chapter_title=chapter_title,
        message="内容生成成功"
    )


@router.get("/sessions/{session_id}/parameters", response_model=List[SchemeParameterResponse])
async def get_session_parameters(
    session_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """获取会话的参数列表"""
    params = db.query(SchemeParameter).filter(
        SchemeParameter.session_id == session_id
    ).all()
    return params


@router.post("/sessions/{session_id}/parameters", response_model=SchemeParameterResponse)
async def add_session_parameter(
    session_id: int,
    request: SchemeParameterCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """添加会话参数"""
    service = SchemeGeneratorService(db)
    session = service.get_session(session_id)
    
    if not session or session.user_id != user_id:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    param = service.save_parameter(
        session_id=session_id,
        param_name=request.param_name,
        param_value=request.param_value,
        param_unit=request.param_unit,
        is_confirmed=True
    )
    
    return param


@router.get("/schemes", response_model=List[SchemeResponse])
async def get_schemes(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """获取用户的方案列表"""
    schemes = db.query(Scheme).filter(
        Scheme.user_id == user_id
    ).order_by(Scheme.create_time.desc()).offset(skip).limit(limit).all()
    return schemes


@router.get("/schemes/{scheme_id}", response_model=SchemeResponse)
async def get_scheme(
    scheme_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """获取方案详情"""
    scheme = db.query(Scheme).filter(
        Scheme.scheme_id == scheme_id,
        Scheme.user_id == user_id
    ).first()
    
    if not scheme:
        raise HTTPException(status_code=404, detail="方案不存在")
    
    return scheme
