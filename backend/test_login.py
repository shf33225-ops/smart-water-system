import sys, json
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')

from app.db.database import SessionLocal
from app.models.models import User
from app.schemas.schemas import Token, UserResponse
from app.core.security import verify_password, create_access_token

db = SessionLocal()
user = db.query(User).filter(User.username == 'admin').first()

token = create_access_token(data={"sub": user.user_id})

# 尝试构建 UserResponse
user_resp = UserResponse(
    user_id=user.user_id,
    username=user.username,
    role=user.role,
    create_time=user.create_time
)

# 尝试构建 Token 响应
token_resp = Token(
    access_token=token,
    token_type="bearer",
    user=user_resp
)

print("Token response model created successfully!")
print(json.dumps(token_resp.model_dump(), indent=2, default=str))
