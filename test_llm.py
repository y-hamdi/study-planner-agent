import os
from dotenv import load_dotenv
from openai import OpenAI

# Same settings as agent.py, so this tests whatever provider .env points at
load_dotenv()
client = OpenAI(
    api_key=os.getenv("LLM_API_KEY") or os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL", "https://api.deepseek.com"),
)
model = os.getenv("LLM_MODEL", "deepseek-chat")
r = client.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": "Say hi in 3 words"}],
)
print(f"[{model}]", r.choices[0].message.content)
