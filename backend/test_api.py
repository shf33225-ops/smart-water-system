"""
直接测试 DeepSeek API 网络通断（不依赖项目框架）
用法：python test_api.py
"""
import httpx
import asyncio

api_key = "sk-9ce7f159d0d4415f9287f5f4e66574ad"
base_url = "https://api.deepseek.com/v1/chat/completions"

payload = {
    "model": "deepseek-chat",
    "messages": [{"role": "user", "content": "你好"}]
}
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

async def test():
    print(f"正在请求：{base_url}")
    print(f"模型：deepseek-chat")
    print("-" * 50)

    async with httpx.AsyncClient(
        timeout=15.0,
        follow_redirects=True,
        trust_env=False  # 忽略系统代理
    ) as client:
        try:
            response = await client.post(base_url, json=payload, headers=headers)
            print(f"状态码：{response.status_code}")
            if response.status_code == 200:
                data = response.json()
                reply = data["choices"][0]["message"]["content"]
                print(f"AI 回复：{reply}")
            else:
                print(f"错误响应：{response.text}")
        except httpx.TimeoutException:
            print("请求超时")
        except httpx.ConnectError:
            print("连接失败")
        except Exception as e:
            print(f"异常：{e}")

asyncio.run(test())
