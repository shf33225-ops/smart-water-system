import sys
sys.stdout = open('config_check.log', 'w', encoding='utf-8')
sys.stderr = open('config_check.log', 'a', encoding='utf-8')

from app.core.config import settings

print(f"DEEPSEEK_API_KEY: '{settings.DEEPSEEK_API_KEY}'")
print(f"DEEPSEEK_BASE_URL: '{settings.DEEPSEEK_BASE_URL}'")
print(f"LLM_MODEL: '{settings.LLM_MODEL}'")
print(f"API Key 是否为空：{not settings.DEEPSEEK_API_KEY}")
