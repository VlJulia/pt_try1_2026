FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    docker.io \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY rotator.py .
COPY scripts/ ./scripts/


RUN mkdir -p /data

CMD ["python", "-u", "rotator.py"]