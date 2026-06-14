STATIC_FILE="/opt/init_pads/static-pads.txt"
API_KEY_FILE="/opt/etherpad/APIKEY.txt"

echo "ожидаем генерацию файла APIKEY.txt от Etherpad..."
COUNTER=0
until [ -f "$API_KEY_FILE" ] || [ $COUNTER -eq 30 ]; do
    sleep 1
    COUNTER=$((COUNTER + 1))
done

if [ ! -f "$API_KEY_FILE" ]; then
    echo "ОШИБКА: ФАЙЛ APIKEY.txt ТАК И НЕ ПОЯВИЛСЯ. Выход."
    exit 1
fi

REAL_KEY=$(cat "$API_KEY_FILE")
echo "API-ключ успешно прочитан из файла."

echo "ожидаем готовность порта 9001 через Node.js..."
NODE_PATH=/opt/etherpad/node_modules node -e '
const net = require("net");
const check = () => {
  const client = net.createConnection({ port: 9001, host: "127.0.0.1" }, () => {
    client.end();
    process.exit(0);
  });
  client.on("error", () => { setTimeout(check, 1000); });
};
check();
'

sleep 4
echo "cервер готов. Запускаем JS-скрипт создания падов..."

NODE_PATH=/opt/etherpad/node_modules EP_API_KEY_LOCAL="$REAL_KEY" node -e '
const http = require("http");
const querystring = require("querystring");
const fs = require("fs");

const apiKey = process.env.EP_API_KEY_LOCAL;
const staticFile = "/opt/init_pads/static-pads.txt";

if (!apiKey) {
  console.error("[Auto-Init-JS] КРИТИЧЕСКАЯ ОШИБКА: Ключ пуст внутри Node.js!");
  process.exit(1);
}

const sendRequest = (path, postData) => {
  return new Promise((resolve) => {
    const options = {
      hostname: "127.0.0.1",
      port: 9001,
      path: path,
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
        "Content-Length": Buffer.byteLength(postData)
      }
    };
    const req = http.request(options, (res) => {
      let data = "";
      res.on("data", (chunk) => { data += chunk; });
      res.on("end", () => { resolve(data); });
    });
    req.on("error", (e) => { resolve(JSON.stringify({code: -1, message: e.message})); });
    req.write(postData);
    req.end();
  });
};

const createPadWithText = async (padId, text) => {
  console.log(`[Auto-Init-JS] Создаем пад: ${padId}`);
  const createData = querystring.stringify({ apikey: apiKey, padID: padId });
  await sendRequest("/api/1/createPad", createData);

  const textData = querystring.stringify({ apikey: apiKey, padID: padId, text: text });
  const res = await sendRequest("/api/1/setText", textData);
  console.log(`[Auto-Init-JS] Результат для /p/${padId}: ${res.trim()}`);
};

async function main() {
  if (fs.existsSync(staticFile)) {
    const content = fs.readFileSync(staticFile, "utf8");
    const lines = content.split(/\r?\n/);
    for (let line of lines) {
      line = line.trim();
      if (!line || line.startsWith("#")) continue;
      const index = line.indexOf("=");
      if (index === -1) continue;
      const padId = line.substring(0, index).trim();
      const padText = line.substring(index + 1);
      await createPadWithText(padId, padText);
    }
  }

  for (const [key, value] of Object.entries(process.env)) {
    if (key.startsWith("INIT_PAD_") && key !== "INIT_PAD_version_info") {
      const padId = key.replace("INIT_PAD_", "");
      await createPadWithText(padId, value);
    }
  }
  console.log("[Auto-Init-JS] Инициализация документов успешно завершена.");
}

main();
'

# echo "проверяем зависимости для бота"

# if [ ! -d "/opt/etherpad/node_modules/puppeteer" ]; then
#    echo "[Auto-Init] Модуль puppeteer не найден. Устанавливаем..."
#    cd /opt/etherpad && npm install --no-save puppeteer@1.20.0
# fi

# echo "запуск бота"
# NODE_PATH=/opt/etherpad/node_modules node /opt/init_pads/bot.js &

# echo "скрипт инициализации успешно завершил работу."
