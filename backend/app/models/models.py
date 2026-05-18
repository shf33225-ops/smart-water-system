from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from app.db.database import Base

class User(Base):
    """用户表"""
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(Integer, default=0, comment="0:普通用户 1:管理员")
    create_time = Column(DateTime, server_default=func.now())

class Dialog(Base):
    """对话表"""
    __tablename__ = "dialogs"

    dialog_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    content = Column(Text, nullable=False, comment="多轮对话内容 JSON")
    context = Column(Text, comment="上下文信息")
    create_time = Column(DateTime, server_default=func.now())

class Knowledge(Base):
    """知识库表"""
    __tablename__ = "knowledge"

    know_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    type = Column(String(50), comment="规范/案例/数据")
    content = Column(Text, nullable=False)
    status = Column(Integer, default=1, comment="0:草稿 1:已发布")
    create_time = Column(DateTime, server_default=func.now())

class SchemeSession(Base):
    """方案会话表 - 用于多轮方案生成"""
    __tablename__ = "scheme_sessions"

    session_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    scheme_type = Column(String(50), comment="方案类型：灌溉/供水/水库/排水")
    status = Column(String(20), default="collecting", comment="状态：collecting/outline_confirming/generating/completed")
    current_stage = Column(Integer, default=1, comment="当前阶段：1-类型识别 2-参数收集 3-大纲确认 4-内容生成 5-评审修改 6-定稿")
    title = Column(String(200), comment="方案标题")
    outline = Column(Text, comment="方案大纲 JSON")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class SchemeParameter(Base):
    """方案参数表"""
    __tablename__ = "scheme_parameters"

    param_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("scheme_sessions.session_id"), nullable=False)
    param_name = Column(String(100), nullable=False, comment="参数名")
    param_value = Column(Text, comment="参数值")
    param_unit = Column(String(20), comment="单位")
    is_confirmed = Column(Boolean, default=False, comment="是否已确认")
    created_at = Column(DateTime, server_default=func.now())

class Scheme(Base):
    """方案表"""
    __tablename__ = "schemes"

    scheme_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("scheme_sessions.session_id"), comment="关联会话 ID")
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    version = Column(Integer, default=1, comment="版本号")
    is_final = Column(Integer, default=0, comment="是否最终版 0:否 1:是")
    status = Column(Integer, default=0, comment="0:草稿 1:已完成")
    create_time = Column(DateTime, server_default=func.now())

class Log(Base):
    """操作日志表"""
    __tablename__ = "logs"

    log_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    operation = Column(String(100), nullable=False)
    result = Column(Integer, comment="0:失败 1:成功")
    create_time = Column(DateTime, server_default=func.now())
