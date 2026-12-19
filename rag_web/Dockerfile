# 基础镜像：轻量版 Python 3.11
FROM python:3.11-slim

# 容器内工作目录
WORKDIR /app

# 先拷依赖清单并安装（利用 Docker 分层缓存：代码变了不用重装依赖）
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 再拷项目代码（.dockerignore 里排除的东西不会进来）
COPY . .

# 声明容器监听端口（仅文档作用，真正的映射在 docker run -p 时做）
EXPOSE 8000

# 启动 Django 服务：0.0.0.0 表示监听所有网卡，容器外才能访问
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
