from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.models.models import Dialog, User
from app.schemas.schemas import ChatRequest, ChatResponse, DialogResponse
from app.api.deps import get_current_user
from app.services.ai_service import AIService
import json

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AI 对话接口"""
    ai_service = AIService()

    # 获取历史对话
    messages = []
    if request.dialog_id:
        dialog = db.query(Dialog).filter(
            Dialog.dialog_id == request.dialog_id,
            Dialog.user_id == current_user.user_id
        ).first()

        if dialog:
            messages = json.loads(dialog.content)

    # 添加用户消息
    messages.append({"role": "user", "content": request.message})

    # 调用 AI 服务生成回复（传入 db_session 用于检索知识库）
    response_text, sources = await ai_service.generate_response(
        messages=messages,
        user_id=current_user.user_id,
        db_session=db
    )

    # 添加助手回复
    messages.append({"role": "assistant", "content": response_text})

    # 保存或更新对话
    if request.dialog_id:
        dialog.content = json.dumps(messages, ensure_ascii=False)
        db.commit()
        dialog_id = request.dialog_id
    else:
        new_dialog = Dialog(
            user_id=current_user.user_id,
            content=json.dumps(messages, ensure_ascii=False),
            context=""
        )
        db.add(new_dialog)
        db.commit()
        db.refresh(new_dialog)
        dialog_id = new_dialog.dialog_id

    return {
        "response": response_text,
        "dialog_id": dialog_id,
        "sources": sources
    }

@router.get("/dialogs", response_model=List[DialogResponse])
async def get_dialogs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """获取用户对话历史"""
    dialogs = db.query(Dialog).filter(
        Dialog.user_id == current_user.user_id
    ).order_by(Dialog.create_time.desc()).offset(skip).limit(limit).all()

    return dialogs

@router.delete("/dialogs/{dialog_id}")
async def delete_dialog(
    dialog_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除对话"""
    dialog = db.query(Dialog).filter(
        Dialog.dialog_id == dialog_id,
        Dialog.user_id == current_user.user_id
    ).first()

    if not dialog:
        raise HTTPException(status_code=404, detail="对话不存在")

    db.delete(dialog)
    db.commit()

    return {"message": "删除成功"}
