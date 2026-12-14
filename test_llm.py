import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)
r = client.chat.completions.create(
    model="deepseek-chat",  # use the same model name as in Module 1
    messages=[{"role": "user", "content": "Say hi in 3 words"}],
)
print(r.choices[0].message.content)