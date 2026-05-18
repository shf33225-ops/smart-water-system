"""
重置 admin 用户密码
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from app.db.database import SessionLocal
from app.models.models import User
from app.core.security import get_password_hash

db = SessionLocal()

try:
    # 查找 admin 用户
    admin = db.query(User).filter(User.username == "admin").first()
    
    if admin:
        # 重置密码为 admin123
        new_password = "admin123"
        hashed_password = get_password_hash(new_password)
        admin.password = hashed_password
        
        db.commit()
        
        print(f"✓ admin 用户密码已重置为：{new_password}")
        print(f"  新的密码哈希：{hashed_password}")
    else:
        # 创建 admin 用户
        new_password = "admin123"
        hashed_password = get_password_hash(new_password)
        
        new_admin = User(
            username="admin",
            password=hashed_password,
            role=1  # 管理员
        )
        
        db.add(new_admin)
        db.commit()
        
        print(f"✓ 已创建 admin 用户")
        print(f"  用户名：admin")
        print(f"  密码：{new_password}")
        print(f"  角色：管理员")
        
finally:
    db.close()
