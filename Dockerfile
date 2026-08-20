FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1
ENV MINI_REDIS_HOST=0.0.0.0
ENV MINI_REDIS_TCP_PORT=6379
ENV MINI_REDIS_DATA_DIR=/data

EXPOSE 6379

CMD ["python", "server.py"]
