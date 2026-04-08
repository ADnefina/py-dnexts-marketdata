# 使用 Python 3.13 官方镜像
#FROM python:3.13-slim
# FROM python:3.11-slim
FROM --platform=linux/amd64 python:3.11-slim

WORKDIR /app

# 安装编译工具（解决 brotli 等 C 扩展构建失败）
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libc-dev \
    && rm -rf /var/lib/apt/lists/*

# 拷贝依赖文件
COPY requirements.txt /app/

# 安装 Python 包
RUN pip install --no-cache-dir -r requirements.txt
# RUN pip install --no-cache-dir -r requirements.txt \
#     -i https://mirrors.aliyun.com/pypi/simple/ \
#     --trusted-host mirrors.aliyun.com \
#     --default-timeout=100 \
#     --retries=10

# 拷贝代码
COPY runner.sh /app/

# 拷贝 src 下的所有内容到容器的 /app
COPY src/ /app/src/

#   拷贝配置文件
COPY .yml-docker /app/.yml

# 确保脚本可执行
RUN chmod +x /app/runner.sh

# 默认入口
CMD ["/app/runner.sh"]
