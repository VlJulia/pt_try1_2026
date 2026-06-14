FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV LABS_ROOT=/shared

RUN apt-get update && apt-get install -y \
    wget gnupg2 lsb-release curl libaio1 \
    python3 python3-pip \
    git foremost john openssl xxd grep tar gzip extundelete ext4magic sleuthkit testdisk hashcat mesa-opencl-icd libssl-dev \
    sudo vim \
    && rm -rf /var/lib/apt/lists/*

RUN wget -q https://repo.percona.com/apt/percona-release_latest.generic_all.deb && \
    dpkg -i percona-release_latest.generic_all.deb && \
    percona-release setup ps57 && \
    apt-get update && \
    apt-get install -y percona-server-server-5.7 && \
    rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir mysql-connector-python pycryptodome flask

RUN mkdir -p /var/www/webapp /shared /usr/share/wordlists

COPY generator_service.py /root/generator_service.py
COPY comp.csv /root/comp.csv
EXPOSE 8080

CMD ["python3", "/root/generator_service.py"]