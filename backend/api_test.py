import requests
import sys

sys.stdout = open('api_test.log', 'w', encoding='utf-8')
sys.stderr = open('api_test.log', 'a', encoding='utf-8')

BASE = 'http://localhost:8001'

# 1. Login
print("1. Testing login...")
r = requests.post(f'{BASE}/api/auth/login', json={'username': 'admin', 'password': 'admin123'})
print(f'   Status: {r.status_code}')
data = r.json()
token = data['access_token']
print(f'   Token: {token[:30]}...')

# 2. Chat
print("\n2. Testing chat...")
headers = {'Authorization': f'Bearer {token}'}
r = requests.post(f'{BASE}/api/chat/chat', json={'message': '设计一个小型农田灌溉方案'}, headers=headers)
print(f'   Status: {r.status_code}')
print(f'   Response: {r.text[:200]}')

# 3. Dialog list
print("\n3. Testing dialog list...")
r = requests.get(f'{BASE}/api/chat/dialogs', headers=headers)
print(f'   Status: {r.status_code}')
print(f'   Response: {r.text[:200]}')

# 4. Knowledge
print("\n4. Testing knowledge...")
r = requests.get(f'{BASE}/api/knowledge/')
print(f'   Status: {r.status_code}')
print(f'   Count: {len(r.json())}')

# 5. Knowledge detail
print("\n5. Testing knowledge detail...")
r = requests.get(f'{BASE}/api/knowledge/1')
print(f'   Status: {r.status_code}')
print(f'   Title: {r.json().get("title", "N/A")}')

# 6. Health
print("\n6. Testing health...")
r = requests.get(f'{BASE}/health')
print(f'   Status: {r.status_code}')
print(f'   Response: {r.json()}')

print("\n=== ALL TESTS DONE ===")
