FROM python:3.11-slim

WORKDIR /app

# 复制后端代码和依赖
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制全部项目文件
COPY backend/ ./backend/
COPY frontend/ ./frontend/

# 暴露端口
EXPOSE 5001

# 启动服务
CMD ["python3", "backend/app.py"]
