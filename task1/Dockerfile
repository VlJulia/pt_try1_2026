FROM python:3.11-slim

WORKDIR /first_pt_config

COPY requirements.txt .

RUN apt-get update && apt-get install -y --no-install-recommends curl
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

COPY . .



WORKDIR /first_pt_config/first_pt_config

RUN python manage.py collectstatic --noinput

RUN groupadd -g 2000 usergroup \
    && useradd -u 2000 -g usergroup -m user

RUN chown -R user:usergroup /first_pt_config/first_pt_config/first_pt_app/static/images/

USER user




CMD ["gunicorn", "--bind", "0.0.0.0:8001", "first_pt_config.wsgi"]