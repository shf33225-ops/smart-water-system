from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.models.models import Knowledge, User
from app.schemas.schemas import KnowledgeCreate, KnowledgeResponse
from app.api.deps import get_current_user, get_current_admin

router = APIRouter()

@router.post("/", response_model=KnowledgeResponse)
async def create_knowledge(
    knowledge: KnowledgeCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """创建知识（仅管理员）"""
    new_knowledge = Knowledge(**knowledge.dict())
    db.add(new_knowledge)
    db.commit()
    db.refresh(new_knowledge)
    return new_knowledge

@router.get("/", response_model=List[KnowledgeResponse])
async def get_knowledge_list(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50,
    type: str = None
):
    """获取知识列表"""
    query = db.query(Knowledge).filter(Knowledge.status == 1)

    if type:
        query = query.filter(Knowledge.type == type)

    knowledge_list = query.offset(skip).limit(limit).all()
    return knowledge_list

@router.get("/{know_id}", response_model=KnowledgeResponse)
async def get_knowledge(
    know_id: int,
    db: Session = Depends(get_db)
):
    """获取知识详情"""
    knowledge = db.query(Knowledge).filter(Knowledge.know_id == know_id).first()
    if not knowledge:
        raise HTTPException(status_code=404, detail="知识不存在")
    return knowledge
