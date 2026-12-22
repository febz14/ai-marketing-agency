import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")


def ask(role, task):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to the .env file.")
    client = Groq(api_key=key)
    r = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": role},
                  {"role": "user", "content": task}],
        temperature=0, seed=42, max_completion_tokens=2000,
        reasoning_effort="low")
    return r.choices[0].message.content.strip()