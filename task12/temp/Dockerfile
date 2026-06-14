FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
# Системные утилиты и зависимости сборки
RUN apt-get update && apt-get install -y \
openssh-server \
wget gnupg2 lsb-release curl libaio1 \
python3 python3-pip \
git foremost openssl xxd grep tar gzip \
extundelete ext4magic sleuthkit testdisk hashcat \
mesa-opencl-icd libssl-dev \
sudo vim build-essential \
&& rm -rf /var/lib/apt/lists/*

# Установка Percona Server 5.7
RUN wget -q https://repo.percona.com/apt/percona-release_latest.generic_all.deb && \
dpkg -i percona-release_latest.generic_all.deb && \
percona-release setup ps57 && \
apt-get update && \
apt-get install -y percona-server-server-5.7 && \
    rm -rf /var/lib/apt/lists/*
    
    # Сборка и установка John the Ripper (jumbo-версия) из исходников
    WORKDIR /opt
    RUN git clone https://github.com/openwall/john.git && \
    cd john/src && \
    ./configure && \
    make -j$(nproc) && \
    make install && \
    cd /opt && rm -rf john   # оставляем только бинарники в /usr/local/bin (или /usr/local/sbin)
    
    # Проверим, что john установлен (jumbo)
    RUN john | head -1
    
    # Установка Python-библиотек для генератора
    RUN pip3 install mysql-connector-python pycryptodome
    
    # Скачиваем и распаковываем rockyou.txt
    RUN mkdir -p /usr/share/wordlists && \
    cd /usr/share/wordlists && \
    wget -q https://github.com/brannondorsey/naive-hashcat/releases/download/data/rockyou.txt && \
    echo "Rockyou.txt downloaded."
    
    # Дополнительно можно скачать rockyou с другого источника, если этот недоступен.
    # На всякий случай проверим целостность (опционально)
    RUN ls -lh /usr/share/wordlists/rockyou.txt
    
    # Приветственное сообщение
    RUN echo "========================================" > /etc/motd && \
    echo "   Welcome to CTF Forensic Lab" >> /etc/motd && \
    echo "   Unauthorized access prohibited" >> /etc/motd && \
    echo "========================================" >> /etc/motd
    
    

RUN mkdir -p /var/run/sshd
RUN sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config
RUN ssh-keygen -A
RUN sed -i 's@session\s*required\s*pam_loginuid.so@session optional pam_loginuid.so@g' /etc/pam.d/sshd

ARG TASK_12_PASSWORD
ARG TASK_12_NAME
RUN useradd -m -s /bin/bash ${TASK_12_NAME}
RUN echo "${TASK_12_NAME} ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers
RUN echo "root:${TASK_12_PASSWORD}" | chpasswd
RUN echo "${TASK_12_NAME}:${TASK_12_PASSWORD}" | chpasswd

EXPOSE 8000 22

CMD ["/usr/sbin/sshd", "-D", "-e"]
