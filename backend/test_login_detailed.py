import httpx
import asyncio

async def test_login():
    print("=" * 50)
    print("测试登录接口")
    print("=" * 50)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            # 测试登录
            print("\n发送登录请求...")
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
                print(f"✓ 登录成功！")
                print(f"  Token: {result['access_token'][:50]}...")
                print(f"  用户：{result['user']['username']}")
                print(f"  角色：{result['user']['role']}")
            else:
                print(f"✗ 登录失败")
                print(f"  响应：{response.text}")
                
        except httpx.ConnectError as e:
            print(f"✗ 无法连接到后端服务：{e}")
            print(f"  请确认后端是否在 http://localhost:8000 运行")
        except Exception as e:
            print(f"✗ 错误：{e}")

if __name__ == "__main__":
    asyncio.run(test_login())
