FROM ubuntu:22.04

# Отключаем интерактивные запросы
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

# Установка Apache и PHP для WordPress
RUN apt-get update && apt-get install -y \
    apache2 \
    libapache2-mod-php \
    php \
    php-mysql \
    php-xml \
    php-zip \
    php-curl \
    wget \
    curl \
    unzip \
    iproute2 \
    iputils-ping \
    ca-certificates \
    gnupg2 \
    tzdata \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

ENV DEBIAN_FRONTEND=

# Настройка Apache для порта 8082
RUN sed -i 's/Listen 80/Listen 8082/' /etc/apache2/ports.conf && \
    sed -i 's/:80/:8082/' /etc/apache2/sites-available/000-default.conf && \
    echo "ServerName 172.26.173.151:8082" >> /etc/apache2/apache2.conf

# Активация PHP
RUN a2enmod php8.1 || true
RUN a2enmod rewrite || true

# Копируем конфиг виртуального хоста
COPY my-vhost.conf /etc/apache2/sites-available/000-default.conf

#  WordPress
COPY ./wordpress /var/www/html/wordpress
COPY wp-config.php /var/www/html/wordpress
COPY wordpress/tests.php /var/www/html/wordpress/tests.php

#  права
RUN chown -R www-data:www-data /var/www/html/wordpress


# Открываем порт
EXPOSE 8082

# Запуск 
CMD ["/usr/sbin/apache2ctl", "-D", "FOREGROUND"]