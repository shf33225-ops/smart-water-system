"""
测试方案生成 API
"""
import httpx
import asyncio

BASE_URL = "http://localhost:8000"

async def test_scheme_api():
    print("=" * 60)
    print("方案生成 API 测试")
    print("=" * 60)
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        # 1. 登录获取 Token
        print("\n1. 登录获取 Token...")
        login_response = await client.post(
            f"{BASE_URL}/api/auth/login",
            data={"username": "admin", "password": "admin123"}
        )
        
        if login_response.status_code != 200:
            print(f"登录失败：{login_response.text}")
            return
        
        token = login_response.json()["access_token"]
        print(f"✓ 登录成功，Token: {token[:50]}...")
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. 创建方案会话
        print("\n2. 创建方案会话...")
        session_response = await client.post(
            f"{BASE_URL}/api/scheme/sessions",
            json={},
            headers=headers
        )
        
        if session_response.status_code != 200:
            print(f"创建会话失败：{session_response.text}")
            return
        
        session = session_response.json()
        session_id = session["session_id"]
        print(f"✓ 会话创建成功，ID: {session_id}")
        
        # 3. 第一轮对话：类型识别
        print("\n3. 测试对话：类型识别...")
        chat_response = await client.post(
            f"{BASE_URL}/api/scheme/sessions/{session_id}/chat",
            json={"message": "我想设计一个灌溉工程"},
            headers=headers
        )
        
        if chat_response.status_code != 200:
            print(f"对话失败：{chat_response.text}")
            return
        
        result = chat_response.json()
        print(f"✓ AI 回复：{result['message'][:100]}...")
        print(f"  当前阶段：{result['current_stage']}")
        
        # 4. 第二轮对话：参数收集
        print("\n4. 测试对话：参数收集...")
        chat_response = await client.post(
            f"{BASE_URL}/api/scheme/sessions/{session_id}/chat",
            json={"message": "500 亩"},
            headers=headers
        )
        
        if chat_response.status_code == 200:
            result = chat_response.json()
            print(f"✓ AI 回复：{result['message'][:100]}...")
        
        # 5. 获取会话参数
        print("\n5. 获取会话参数...")
        params_response = await client.get(
            f"{BASE_URL}/api/scheme/sessions/{session_id}/parameters",
            headers=headers
        )
        
        if params_response.status_code == 200:
            params = params_response.json()
            print(f"✓ 已收集 {len(params)} 个参数")
            for p in params:
                print(f"  - {p['param_name']}: {p['param_value']}{p['param_unit'] or ''}")
        
        print("\n" + "=" * 60)
        print("测试完成！")
        print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_scheme_api())
