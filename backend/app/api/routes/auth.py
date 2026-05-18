from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.models import User, Log
from app.core.security import verify_password, get_password_hash, create_access_token
from app.schemas.schemas import UserResponse, Token
import json

router = APIRouter()

async def get_request_body(request: Request):
    """获取请求体，支持 JSON 和 form-data"""
    content_type = request.headers.get("content-type", "")
    
    if "application/json" in content_type:
        return await request.json()
    else:
        body = await request.body()
        data = {}
        for item in body.decode("utf-8").split("&"):
            if "=" in item:
                key, value = item.split("=", 1)
                data[key] = value
        return data

@router.post("/register", response_model=UserResponse)
async def register(request: Request, db: Session = Depends(get_db)):
    """用户注册"""
    try:
        data = await get_request_body(request)
        username = data.get("username")
        password = data.get("password")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"请求格式错误：{str(e)}"
        )
    
    if not username or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名和密码不能为空"
        )
    
    # 检查用户名是否存在
    db_user = db.query(User).filter(User.username == username).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 创建新用户
    hashed_password = get_password_hash(password)
    new_user = User(
        username=username,
        password=hashed_password,
        role=0
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # 记录日志
    log = Log(user_id=new_user.user_id, operation="用户注册", result=1)
    db.add(log)
    db.commit()

    return new_user

@router.post("/login", response_model=Token)
async def login(request: Request, db: Session = Depends(get_db)):
    """用户登录"""
    try:
        data = await get_request_body(request)
        username = data.get("username")
        password = data.get("password")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"请求格式错误：{str(e)}"
        )
    
    if not username or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名和密码不能为空"
        )

    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(password, user.password):
        # 记录失败日志
        if user:
            log = Log(user_id=user.user_id, operation="用户登录", result=0)
            db.add(log)
            db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 创建访问令牌
    access_token = create_access_token(data={"sub": str(user.user_id)})

    # 记录成功日志
    log = Log(user_id=user.user_id, operation="用户登录", result=1)
    db.add(log)
    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }
