# 我的知识库问答系统（RAG + Django）

一个能「照着资料回答」的 AI 问答网页。用大模型 API + 向量检索（RAG）实现：先把文档切成块存进向量库，用户提问时检索出相关段落，再让大模型**只依据这些段落作答**——从根上抑制「一本正经地胡说八道」。

## 效果演示

输入 `Pod 是干什么的？`，系统从自建文档中检索到相关段落并生成答案：

![问答效果演示](rag_web/screenshot.png)

知识库内容可替换——把 `mydata.txt` 换成课程笔记、产品手册、法律条文，同一个程序立刻变成对应领域的问答机器人。

## 解决什么问题

直接用大模型问答有两个先天缺陷：

1. **会幻觉**——不知道的事也敢编；
2. **不知道你的私有数据**——你的文档、公司内部资料它从没见过。

RAG（检索增强生成）的思路很朴素：**开卷考试**。先从资料库翻出相关段落摊在模型面前，让它照着答。这样答案可溯源、不瞎编，而且换一份文档就换一个领域，无需训练模型。

## 技术栈

| 层次 | 技术 |
|---|---|
| 大模型 | 阿里通义千问 `qwen-plus`（对话）、`text-embedding-v3`（向量化） |
| 向量库 | ChromaDB（本地） |
| 后端 | Python 3.11 + Django 5 |
| SDK | OpenAI 兼容接口 |
| 部署 | Docker（已写好 Dockerfile，见下方） |

## 项目结构

```
.
├── first_llm.py       # 第 1 步：调通大模型 API
├── rag_demo.py        # 第 2 步：RAG 最小闭环（4 条测试资料）
├── rag_project.py     # 第 3 步：读真实文档 + 检索问答
├── mydata.txt         # 知识库文档，按空行分段（可替换）
├── rag_web/           # 第 4 步：Django Web 应用
│   ├── rag_core.py    # 可复用 RAG 内核：embed() + 建库 + ask()
│   ├── qa/            # Django app：视图、页面模板、路由
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── templates/index.html
│   ├── manage.py
│   └── screenshot.png
└── README.md
```

代码演进路线：`first_llm.py`（调 API）→ `rag_demo.py`（跑通检索+生成）→ `rag_project.py`（读真实文档）→ `rag_core.py`（抽成可复用内核）→ Django 套壳成网页。体现了从脚本到服务、从 demo 到工程的完整过程。

## 本地运行

```bash
# 1. 安装依赖
pip install openai chromadb django

# 2. 设置 API Key（在阿里云百炼控制台申请，不要写进代码或提交到仓库）
export DASHSCOPE_API_KEY="你的 API Key"

# 3. 进入 Django 项目并启动服务
cd rag_web
python manage.py runserver

# 4. 浏览器访问 http://127.0.0.1:8000/
```

> **安全提示**：API Key 只通过环境变量读取，代码中用 `os.environ.get()` 获取，仓库里没有任何明文密钥。

### Docker 部署

`rag_web/` 目录下已备好 `Dockerfile`、`requirements.txt`、`.dockerignore`。装好 Docker Desktop 后：

```bash
cd rag_web

# 构建镜像（首次会拉基础镜像 + 装依赖，约数百 MB，请留意流量）
docker build -t rag-qa .

# 启动容器：Key 用 -e 传入，端口映射 8000:8000
docker run -d -p 8000:8000 -e DASHSCOPE_API_KEY="你的 API Key" rag-qa

# 浏览器访问 http://127.0.0.1:8000/
```

> Dockerfile 里把 `ALLOWED_HOSTS` 放开为 `["*"]`、`runserver` 绑定 `0.0.0.0`，这是 Django 容器化的标准动作；生产环境需改用 gunicorn 并收紧 host。

## 核心实现要点

- **文档切块**：按空行分段，每段作为一条独立知识。
- **分批向量化**：embedding 接口单次最多 10 条，超过需分批调用（否则报 400）。
- **幂等建库**：每次启动先删旧集合再建新集合，保证换文档后索引同步更新。
- **启动时建库一次**：昂贵的读文件 + 向量化只在服务启动时做一次，提问时只做轻量检索 + 生成。
- **Top3 检索 + 硬约束 Prompt**：system prompt 强制模型「只根据资料回答，资料里没有就回答『资料中没有相关信息』」，杜绝偷用自身知识。

## 踩坑记录

从 0 到跑通踩过的一串坑，每个都是真实的排错经验：

| 报错 | 原因 | 解决 |
|---|---|---|
| `403 Forbidden` | workspace 专属域名与 Key 不绑定 | 换通用域名 `dashscope.aliyuncs.com/compatible-mode/v1` |
| `404 model does not exist` | embedding 模型名笔误 | 逐字核对，确认用 `text-embedding-v3` |
| `IndentationError: unindent does not match` | 多打了一个空格 | 用 `awk` 打印每行前导空格数定位 |
| `NameError: include is not defined` | 用了 `include()` 但 import 漏了 | 导入行补上 `include` |
| `Collection already exists` | 重启时重复建同名集合 | 建库前先 `delete_collection`（幂等化） |
| `400 batch size > 10` | 一次传入超过 10 条文本 | `embed()` 改为每批最多 10 条 |

完整排错思路整理见后续总结文档。

## 关于

云计算技术应用专业学生的 AI 工程化实践项目——不训练模型，专注把模型接进应用、部署上线、稳定可用。
