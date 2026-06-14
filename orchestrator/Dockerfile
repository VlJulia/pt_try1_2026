FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    docker.io \
    docker-compose \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY orchestrator.py .

RUN mkdir -p /data

EXPOSE 8001
USER root
CMD ["python", "orchestrator.py"]