FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

RUN apt-get update && apt-get install -y --no-install-recommends curl

RUN pip install --no-cache-dir -r requirements.txt

COPY . .


WORKDIR /app/enter_pr

RUN python manage.py collectstatic --noinput



RUN groupadd -g 2000 usergroup \
    && useradd -u 2000 -g usergroup -m user

RUN chown -R user:usergroup  /app/enter_pr/staticfiles/

USER user


CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--worker-class", "gthread", "--workers", "9", "--threads", "2", "enter_pr_config.wsgi:application"]




