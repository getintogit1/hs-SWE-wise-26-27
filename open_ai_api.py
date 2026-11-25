from dotenv import load_dotenv
import os

load_dotenv()

from openai import OpenAI

client = OpenAI()
print(sorted(m.id for m in client.models.list() if "gpt-4" in m.id))


client = OpenAI(
    base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"]
)

response = client.chat.completions.create(
    model="openai/gpt-4",
    messages=[{"role": "user", "content": "Say hello"}],
    max_tokens=2048,
    temperature=0.3,
    n=1,
)
print(response.model, response.usage, response.choices[0].message.content)
