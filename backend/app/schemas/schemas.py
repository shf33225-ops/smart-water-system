from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# 用户相关
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    user_id: int
    role: int
    create_time: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

# 对话相关
class Message(BaseModel):
    role: str = Field(..., description="user 或 assistant")
    content: str

class DialogCreate(BaseModel):
    messages: List[Message]
    context: Optional[str] = None

class DialogResponse(BaseModel):
    dialog_id: int
    user_id: int
    content: str
    context: Optional[str]
    create_time: datetime

    class Config:
        from_attributes = True

# 知识库相关
class KnowledgeCreate(BaseModel):
    title: str
    type: str = Field(..., description="规范/案例/数据")
    content: str

class KnowledgeResponse(BaseModel):
    know_id: int
    title: str
    type: str
    content: str
    status: int
    create_time: datetime

    class Config:
        from_attributes = True

# 方案相关
class SchemeCreate(BaseModel):
    title: str
    content: str
    session_id: Optional[int] = None

class SchemeResponse(BaseModel):
    scheme_id: int
    session_id: Optional[int]
    user_id: int
    title: str
    content: str
    version: int
    is_final: int
    status: int
    create_time: datetime

    class Config:
        from_attributes = True

# AI 对话请求
class ChatRequest(BaseModel):
    message: str
    dialog_id: Optional[int] = None

class ChatResponse(BaseModel):
    response: str
    dialog_id: int
    sources: Optional[List[str]] = None

# ============ 方案生成相关 Schemas ============

class SchemeSessionCreate(BaseModel):
    """创建方案会话"""
    scheme_type: Optional[str] = None

class SchemeSessionResponse(BaseModel):
    """方案会话响应"""
    session_id: int
    user_id: int
    scheme_type: Optional[str]
    status: str
    current_stage: int
    title: Optional[str]
    outline: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class SchemeParameterCreate(BaseModel):
    """创建方案参数"""
    param_name: str
    param_value: str
    param_unit: Optional[str] = None

class SchemeParameterResponse(BaseModel):
    """方案参数响应"""
    param_id: int
    session_id: int
    param_name: str
    param_value: str
    param_unit: Optional[str]
    is_confirmed: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ParameterUpdate(BaseModel):
    """更新参数"""
    param_value: str
    is_confirmed: Optional[bool] = None

class ChatWithSessionRequest(BaseModel):
    """带会话的对话请求"""
    message: str
    session_id: Optional[int] = None

class SchemeStageResponse(BaseModel):
    """方案生成各阶段响应"""
    session_id: int
    current_stage: int
    status: str
    message: str  # AI 回复
    data: Optional[Dict[str, Any]] = None  # 额外数据（如参数列表、大纲等）

class OutlineChapter(BaseModel):
    """大纲章节"""
    title: str
    description: str

class OutlineGenerateRequest(BaseModel):
    """生成大纲请求"""
    session_id: int

class OutlineGenerateResponse(BaseModel):
    """生成大纲响应"""
    outline: List[OutlineChapter]
    message: str

class ContentGenerateRequest(BaseModel):
    """生成内容请求"""
    session_id: int
    chapter_index: Optional[int] = None  # 指定章节，不传则生成全部

class ContentGenerateResponse(BaseModel):
    """生成内容响应"""
    content: str
    chapter_title: Optional[str]
    message: str

class SchemeCompleteResponse(BaseModel):
    """方案完成响应"""
    scheme_id: int
    title: str
    content: str
    download_url: Optional[str] = None
