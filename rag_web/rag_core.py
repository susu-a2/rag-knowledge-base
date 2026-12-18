import os
import chromadb
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

def embed(texts):
    out = []
    for i in range(0,len(texts),10):
        batch = texts[i:i+10]
        resp = client.embeddings.create(model="text-embedding-v3", input=batch)
        out.extend([item.embedding for item in resp.data])
    return out

# 关键：启动时读一次文档、建一次库；放进 ask() 里每次提问都重建，又慢又费钱
with open("mydata.txt", encoding="utf-8") as f:
    docs = [p.strip() for p in f.read().split("\n\n") if len(p.strip()) > 10]

chroma = chromadb.Client()
try:
    chroma.delete_collection("mydata")
except Exception:
    pass
col = chroma.create_collection("mydata")
col.add(documents=docs, embeddings=embed(docs),
        ids=[str(i) for i in range(len(docs))])



def ask(q):
     hits = col.query(query_embeddings=embed([q]), n_results=3)["documents"][0]
     context = "\n---\n".join(hits)
     resp = client.chat.completions.create(
        model="qwen-plus",
        messages=[
            {"role": "system", "content": f"你是严格问答机器人。只能根据<资料>回答。如果<资料>里没有相关信息，必须回答'资料中没有相关信息'，禁止使用你自己的知识。\n<资料>\n{context}\n</资料>"},
            {"role": "user", "content": q},
        ],
    )
     return resp.choices[0].message.content
