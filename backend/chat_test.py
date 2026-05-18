import requests
import sys
from jose import jwt

sys.stdout = open('chat_test.log', 'w', encoding='utf-8')
sys.stderr = open('chat_test.log', 'a', encoding='utf-8')

BASE = 'http://localhost:8001'
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"

# 1. Login
print("1. Login...")
r = requests.post(f'{BASE}/api/auth/login', json={'username': 'admin', 'password': 'admin123'})
data = r.json()
token = data['access_token']
print(f"   Token obtained")

# 2. Decode token to check
print("2. Decode token...")
payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
print(f"   sub: {payload.get('sub')} (type: {type(payload.get('sub'))})")
print(f"   exp: {payload.get('exp')}")

# 3. Chat
print("3. Chat...")
headers = {'Authorization': f'Bearer {token}'}
r = requests.post(f'{BASE}/api/chat/chat', 
    json={'message': '设计一个小型农田灌溉方案'}, 
    headers=headers)
print(f"   Status: {r.status_code}")
print(f"   Response: {r.text[:300]}")

print("\n=== DONE ===")
