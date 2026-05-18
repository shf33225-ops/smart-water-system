import httpx
import asyncio

async def test_login():
    print("测试登录接口...")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # 测试登录 - 使用 form-data 格式
        response = await client.post(
            "http://localhost:8000/api/auth/login",
            data={
                "username": "admin",
                "password": "admin123"
            }
        )
        
        print(f"状态码：{response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"登录成功！Token: {result['access_token'][:50]}...")
            print(f"用户：{result['user']['username']}")
        else:
            print(f"响应：{response.text}")

if __name__ == "__main__":
    asyncio.run(test_login())
