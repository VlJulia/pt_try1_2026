FROM python:3.9-slim

COPY requirements.txt .

RUN apt-get update && apt-get install -y --no-install-recommends curl
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

COPY . .
WORKDIR /fifth_pt
RUN python manage.py collectstatic --noinput

RUN groupadd -g 2000 usergroup \
    && useradd -u 2000 -g usergroup -m user

RUN chown -R user:usergroup /fifth_pt/fifth_pt_app/media/
RUN chown -R user:usergroup /fifth_pt/fifth_pt_config/secret/

RUN python manage.py create_secretfile

USER user




CMD ["gunicorn", "--bind", "0.0.0.0:8005", "fifth_pt_config.wsgi"]