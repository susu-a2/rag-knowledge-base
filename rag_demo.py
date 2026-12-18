import os
import chromadb
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

# 把文字变成向量
def embed(texts):
    resp = client.embeddings.create(model="text-embedding-v3", input=texts)
    return [item.embedding for item in resp.data]

# ① 建库：塞进去 4 条假资料（下步才换成你的爬虫数据）
docs = [
    "酥酥榕是一棵扎根数字世界的榕树，温暖随和，靠谱时绝不含糊。",
    "Docker 是开源容器引擎，把应用和依赖打包成可移植的容器。",
    "Kubernetes 是容器编排系统，自动部署、扩展和管理容器化应用。",
    "RAG 是检索增强生成，先从资料库找相关段落，再让模型照着答。",
]
chroma = chromadb.Client()
col = chroma.create_collection("demo")
col.add(documents=docs, embeddings=embed(docs),
        ids=[str(i) for i in range(len(docs))])

# ② 问答：提问 → 检索 → 照着资料答
q = "Kubernetes 和 Docker 有什么区别？"
hit = col.query(query_embeddings=embed([q]), n_results=1)["documents"][0][0]
print("检索到的资料：", hit)

resp = client.chat.completions.create(
    model="qwen-plus",
    messages=[
        {"role": "system", "content": f"你是严格问答机器人。只能根据<资料>回答。如果<资料>里没有相关信息，必须回答'资料中没有相关信息'，禁止使用你自己的知识。\n<资料>\n{hit}\n</资料>"},
        {"role": "user", "content": q},
    ],
)
print("模型回答：", resp.choices[0].message.content)
