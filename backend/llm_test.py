import requests
import sys

sys.stdout = open('llm_test.log', 'w', encoding='utf-8')
sys.stderr = open('llm_test.log', 'a', encoding='utf-8')

BASE = 'http://localhost:8001'

# 1. Login
print("1. 登录...")
r = requests.post(f'{BASE}/api/auth/login', json={'username': 'admin', 'password': 'admin123'})
token = r.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

# 2. Chat - 测试大模型
print("2. 发送问题到 AI...")
r = requests.post(
    f'{BASE}/api/chat/chat',
    json={'message': '请为我设计一个500亩农田的滴灌灌溉方案，主要种植玉米，位于华北平原'},
    headers=headers,
    timeout=120
)
print(f"   状态码: {r.status_code}")
data = r.json()
print(f"\n   AI 回复:\n{'='*50}")
print(data.get('response', data.get('detail', '无回复')))
print(f"{'='*50}")
if data.get('sources'):
    print(f"\n   参考来源: {data['sources']}")
print("\n测试完成!")
