FROM python:3.10-slim

# Установка рабочей директории
RUN pip install --no-cache-dir pyzipper python-dotenv

COPY . .


ENTRYPOINT ["python", "script.py"]
CMD ["--count", "5"]
