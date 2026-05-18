import sys
sys.path.insert(0, r'C:\Users\沈\Desktop\智慧水利应用\smart-water-system\backend')

from app.core.config import settings

print("=" * 50)
print("配置加载测试")
print("=" * 50)
print(f"DATABASE_URL: {settings.DATABASE_URL}")
print(f"DB_HOST: {settings.DB_HOST}")
print(f"DB_PASSWORD: {settings.DB_PASSWORD}")
print(f"SECRET_KEY: {settings.SECRET_KEY[:20]}...")
print(f"DEEPSEEK_API_KEY: {settings.DEEPSEEK_API_KEY[:20]}..." if settings.DEEPSEEK_API_KEY else "DEEPSEEK_API_KEY: 未配置")
print("=" * 50)

# 测试数据库连接
from app.db.database import SessionLocal, engine
from app.models.models import User
from sqlalchemy import text

try:
    db = SessionLocal()
    db.execute(text("SELECT 1"))
    print("✓ 数据库连接成功！")
    
    # 检查用户表
    users = db.query(User).all()
    print(f"✓ 用户表中有 {len(users)} 个用户")
    for user in users:
        print(f"  - 用户 ID: {user.user_id}, 用户名：{user.username}, 角色：{user.role}")
    
    db.close()
except Exception as e:
    print(f"✗ 数据库连接失败：{e}")
