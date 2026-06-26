import os
from openai import OpenAI

# 设置openai api key
client = OpenAI(
    api_key=os.getenv.get("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)
