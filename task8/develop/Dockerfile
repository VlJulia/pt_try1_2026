
FROM python:3.11-slim
ARG TASK_8_PASSWORD
ARG TASK_8_NAME

RUN apt-get update && apt-get install -y \
    openssh-server \
    gcc \
    sudo \
    libpq-dev \
    # НАБОР ДЛЯ РЕАЛИЗМА:
    net-tools \
    iproute2 \
    iputils-ping \
    procps \
    htop \
    nano \
    vim \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /var/run/sshd


# Приветственное сообщение (как на реальном ПК)
RUN echo "========================================" > /etc/motd && \
echo "   Welcome to CTF Log Server" >> /etc/motd && \
echo "   Unauthorized access prohibited" >> /etc/motd && \
echo "========================================" >> /etc/motd

RUN sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config
RUN sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config
RUN sed -i 's/#PrintMotd yes/PrintMotd yes/' /etc/ssh/sshd_config

WORKDIR /app

COPY django_app/ /app/

RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY logs/ /var/log/
COPY logs/nginx/access.log /var/log/nginx/access.log
EXPOSE 8000 22

RUN useradd -m -s /bin/bash ${TASK_8_NAME}
RUN echo "${TASK_8_NAME} ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

RUN echo "root:${TASK_8_PASSWORD}" | chpasswd
RUN echo "${TASK_8_NAME}:${TASK_8_PASSWORD}" | chpasswd

CMD service ssh start && python corporate_website/manage.py migrate && python corporate_website/manage.py runserver 0.0.0.0:8000