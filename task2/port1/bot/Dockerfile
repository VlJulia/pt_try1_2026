FROM ghcr.io/puppeteer/puppeteer:21.5.0

USER root

# Устанавливаем рабочую директорию
WORKDIR /app

# Инициализируем проект и ставим Puppeteer
RUN npm init -y && npm install puppeteer@21.5.0

# Копируем код бота
COPY bot.js .

CMD ["node", "bot.js"]
