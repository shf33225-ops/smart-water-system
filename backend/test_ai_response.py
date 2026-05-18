"""
测试 AI 服务响应完整性
"""
import asyncio
import sys
import os
from dotenv import load_dotenv

# 加载 .env 文件
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)

# 添加后端路径到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from app.services.ai_service import AIService
from app.core.config import settings

async def test_long_response():
    """测试长文本生成"""
    print("=" * 60)
    print("AI 服务长文本生成测试")
    print("=" * 60)
    
    # 检查 API 配置
    print(f"\n配置检查:")
    print(f"  API Key: {'已配置' if settings.DEEPSEEK_API_KEY else '未配置'}")
    print(f"  模型：{settings.LLM_MODEL}")
    print(f"  API URL: {settings.DEEPSEEK_BASE_URL}")
    
    ai_service = AIService()
    
    # 测试问题 - 需要一个较长的回答
    test_messages = [
        {"role": "user", "content": "请详细设计一个完整的农村供水工程方案，包括水源选择、净水处理、输配水管网、设备选型、投资估算等全部内容。"}
    ]
    
    print(f"\n测试问题：{test_messages[0]['content']}")
    print("\n正在生成回复...")
    
    try:
        response, sources = await ai_service.generate_response(
            messages=test_messages,
            user_id=999
        )
        
        print("\n" + "=" * 60)
        print("生成的回复:")
        print("=" * 60)
        print(response)
        print("=" * 60)
        
        # 统计信息
        char_count = len(response)
        word_count = len(response.split())
        
        print(f"\n回复统计:")
        print(f"  字符数：{char_count}")
        print(f"  词数：{word_count}")
        
        if sources:
            print(f"\n参考来源:")
            for s in sources:
                print(f"  - {s}")
        
        # 检查是否完整
        if response.endswith("。") or response.endswith("）") or response.endswith("?"):
            print("\n✓ 回复看起来是完整的")
        else:
            print("\n⚠ 回复可能被截断（结尾标点不完整）")
            
    except Exception as e:
        print(f"\n❌ 错误：{e}")

if __name__ == "__main__":
    asyncio.run(test_long_response())
