import os
import chromadb
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

def embed(texts):
    resp = client.embeddings.create(model="text-embedding-v3", input=texts)
    return [item.embedding for item in resp.data]


# ① 读文档 + 按空行切块
with open("mydata.txt", encoding="utf-8") as f:
    docs=[p.strip() for p in f.read().split("\n\n") if len(p.strip()) > 10]
print(f"切出 {len(docs)} 块资料")


# ② 建库
chroma = chromadb.Client()
col = chroma.create_collection("mydata")
col.add(documents=docs, embeddings=embed(docs),
        ids=[str(i) for i in range(len(docs))])

# ③ 问答：检索 Top3 + 硬约束
q = "Service 是干什么的？"
hits = col.query(query_embeddings=embed([q]), n_results=3)["documents"][0]
context = "\n---\n".join(hits)
print("检索到的资料：\n" + context)

resp = client.chat.completions.create(
    model="qwen-plus",
    messages=[
        {"role": "system", "content": f"你是严格问答机器人。只能根据<资料>回答。如果<资料>里没有相关信息，必须回答'资料中没有相关信息'，禁止使用你自己的知识。\n<资料>\n{context}\n</资料>"},
        {"role": "user", "content": q},
    ],
)
print("模型回答：", resp.choices[0].message.content)
