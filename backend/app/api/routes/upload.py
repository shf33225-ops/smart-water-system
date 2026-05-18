from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
from app.db.database import get_db
from app.models.models import Knowledge
from app.services.document_parser import DocumentParser

router = APIRouter()

# 上传目录
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')

# 支持的文件格式
SUPPORTED_FORMATS = {'.pdf', '.docx', '.txt', '.md'}

# 确保上传目录存在
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_knowledge_file(
    file: UploadFile = File(...),
    knowledge_type: str = Form(default="规范"),
    db: Session = Depends(get_db)
):
    """
    上传知识文档
    
    支持的格式：.pdf, .docx, .txt, .md
    """
    # 检查文件格式
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式：{ext}，支持的格式：{', '.join(SUPPORTED_FORMATS)}"
        )
    
    # 生成唯一文件名
    unique_filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    try:
        # 保存上传的文件
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 解析文档
        title, content = DocumentParser.parse_file(file_path)
        
        # 存入知识库
        knowledge = Knowledge(
            title=title,
            type=knowledge_type,
            content=content[:65000],  # 限制内容长度
            status=1  # 直接发布
        )
        
        db.add(knowledge)
        db.commit()
        db.refresh(knowledge)
        
        return {
            "message": "上传成功",
            "know_id": knowledge.know_id,
            "title": title,
            "type": knowledge_type,
            "content_length": len(content),
            "original_filename": file.filename
        }
        
    except Exception as e:
        # 解析失败，删除文件
        if os.path.exists(file_path):
            os.remove(file_path)
        
        raise HTTPException(
            status_code=500,
            detail=f"文件解析失败：{str(e)}"
        )


@router.post("/upload/batch")
async def upload_batch_files(
    files: List[UploadFile] = File(...),
    knowledge_type: str = Form(default="规范"),
    db: Session = Depends(get_db)
):
    """
    批量上传知识文档
    """
    results = []
    errors = []
    
    for file in files:
        try:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in SUPPORTED_FORMATS:
                errors.append({"filename": file.filename, "error": f"不支持的格式：{ext}"})
                continue
            
            unique_filename = f"{uuid.uuid4()}{ext}"
            file_path = os.path.join(UPLOAD_DIR, unique_filename)
            
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            title, doc_content = DocumentParser.parse_file(file_path)
            
            knowledge = Knowledge(
                title=title,
                type=knowledge_type,
                content=doc_content[:65000],
                status=1
            )
            
            db.add(knowledge)
            db.commit()
            
            results.append({
                "filename": file.filename,
                "title": title,
                "know_id": knowledge.know_id,
                "status": "success"
            })
            
        except Exception as e:
            errors.append({"filename": file.filename, "error": str(e)})
    
    return {
        "success_count": len(results),
        "error_count": len(errors),
        "results": results,
        "errors": errors
    }


@router.get("/formats")
async def get_supported_formats():
    """获取支持的文件格式"""
    return {
        "formats": list(SUPPORTED_FORMATS),
        "descriptions": {
            ".pdf": "PDF 文档",
            ".docx": "Word 文档",
            ".txt": "文本文件",
            ".md": "Markdown 文件"
        }
    }
