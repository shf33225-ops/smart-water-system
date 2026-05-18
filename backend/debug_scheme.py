"""
调试方案生成 API
"""
import httpx
import asyncio

BASE_URL = "http://localhost:8000"

async def debug_api():
    print("=" * 60)
    print("调试方案生成 API")
    print("=" * 60)
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        # 登录
        print("\n1. 登录...")
        login_response = await client.post(
            f"{BASE_URL}/api/auth/login",
            data={"username": "admin", "password": "admin123"}
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✓ 登录成功")
        
        # 创建会话
        print("\n2. 创建会话...")
        session_response = await client.post(
            f"{BASE_URL}/api/scheme/sessions",
            json={},
            headers=headers
        )
        session = session_response.json()
        session_id = session["session_id"]
        print(f"✓ 会话 ID: {session_id}, 类型：{session['scheme_type']}, 阶段：{session['current_stage']}")
        
        # 获取会话详情
        print("\n3. 获取会话详情...")
        detail_response = await client.get(
            f"{BASE_URL}/api/scheme/sessions/{session_id}",
            headers=headers
        )
        detail = detail_response.json()
        print(f"  类型：{detail['scheme_type']}")
        print(f"  阶段：{detail['current_stage']}")
        print(f"  状态：{detail['status']}")
        
        # 对话 - 类型识别
        print("\n4. 对话：类型识别...")
        chat_response = await client.post(
            f"{BASE_URL}/api/scheme/sessions/{session_id}/chat",
            json={"message": "我想设计灌溉工程"},
            headers=headers
        )
        result = chat_response.json()
        print(f"✓ AI 回复：{result['message'][:100]}...")
        print(f"  当前阶段：{result['current_stage']}")
        
        # 再次获取会话详情
        print("\n5. 获取会话详情（对话后）...")
        detail_response = await client.get(
            f"{BASE_URL}/api/scheme/sessions/{session_id}",
            headers=headers
        )
        detail = detail_response.json()
        print(f"  类型：{detail['scheme_type']}")
        print(f"  阶段：{detail['current_stage']}")
        print(f"  状态：{detail['status']}")
        
        # 对话 - 参数收集
        print("\n6. 对话：参数收集（500 亩）...")
        chat_response = await client.post(
            f"{BASE_URL}/api/scheme/sessions/{session_id}/chat",
            json={"message": "500 亩"},
            headers=headers
        )
        result = chat_response.json()
        print(f"✓ AI 回复：{result['message'][:200]}...")
        
        # 获取参数
        print("\n7. 获取参数...")
        params_response = await client.get(
            f"{BASE_URL}/api/scheme/sessions/{session_id}/parameters",
            headers=headers
        )
        params = params_response.json()
        print(f"  参数数量：{len(params)}")
        for p in params:
            print(f"    {p['param_name']}: {p['param_value']}{p['param_unit'] or ''}")

if __name__ == "__main__":
    asyncio.run(debug_api())
