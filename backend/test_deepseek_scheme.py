"""
测试 DeepSeek API 方案生成
"""
import asyncio
import sys
import os

# 添加后端路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from app.core.config import settings
from app.services.ai_service import AIService

async def test():
    print("=" * 60)
    print("DeepSeek API 方案生成测试")
    print("=" * 60)
    
    print(f"\n配置检查:")
    print(f"  API Key: {settings.DEEPSEEK_API_KEY[:20] if settings.DEEPSEEK_API_KEY else '未配置'}...")
    print(f"  Base URL: {settings.DEEPSEEK_BASE_URL}")
    print(f"  模型：{settings.LLM_MODEL}")
    
    ai_service = AIService()
    
    # 测试一个简单的生成请求
    test_prompt = """你是水利工程设计专家，请生成以下内容：

【章节信息】
- 章节：一、工程概况
- 简介：项目背景、工程等级、防洪标准

【项目参数】
- 灌溉面积：1000 亩
- 水源类型：地表水

请生成内容：
"""
    
    print(f"\n正在请求 DeepSeek API...")
    try:
        response = await ai_service._call_qwen_api([{"role": "user", "content": test_prompt}])
        print(f"\n✓ API 调用成功!")
        print(f"\n回复内容 (前 500 字符):")
        print("-" * 60)
        print(response[:500])
        print("-" * 60)
    except Exception as e:
        print(f"\n✗ API 调用失败：{e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
