"""
使用 SQLAlchemy 执行数据库迁移
"""
import sys
sys.path.insert(0, '.')

from app.db.database import engine, Base
from app.models.models import SchemeSession, SchemeParameter, Scheme

def migrate():
    """使用 SQLAlchemy 创建所有表"""
    print("正在创建数据库表...")
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    print("✅ 数据库表创建完成！")
    print("\n已创建的表:")
    print("  - users (用户表)")
    print("  - dialogs (对话表)")
    print("  - knowledge (知识库表)")
    print("  - scheme_sessions (方案会话表) - 新增")
    print("  - scheme_parameters (方案参数表) - 新增")
    print("  - schemes (方案表) - 已更新")
    print("  - logs (操作日志表)")

if __name__ == '__main__':
    migrate()
