import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("OPENAI_API_KEY missing: check your .env file")

client = OpenAI()

# 1. Which models can this key use?
ids = sorted(m.id for m in client.models.list())
for kw in ("embedding", "nano", "mini"):
    print(kw, "->", [i for i in ids if kw in i][:8])

# 2. Embeddings
emb = client.embeddings.create(model="text-embedding-3-small", input="hello world")
print("embedding length:", len(emb.data[0].embedding))

# 3. One short answer
model = os.getenv("LLM_MODEL", "")
if model:
    r = client.responses.create(model=model, input="Reply with the single word: ready", max_output_tokens=200)
    print("reply:", r.output_text, "| tokens:", r.usage.total_tokens)
else:
    print("Set LLM_MODEL in .env, then run again")