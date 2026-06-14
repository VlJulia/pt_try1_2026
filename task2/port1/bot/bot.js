const puppeteer = require('puppeteer');

const PADS_NETWORK_URL = process.env.ETHERPAD_INTERNAL_URL || 'http://etherpad-app:9001';
const initPadKey = Object.keys(process.env).find(key => key.startsWith('INIT_PAD_'));
const PAD_ID = initPadKey ? initPadKey.replace('INIT_PAD_', '') : 'version_info';
const TARGET_URL = `${PADS_NETWORK_URL}/p/${PAD_ID}`;

async function runBot() {
    console.log(`[Puppeteer-Bot] Запуск браузера. Цель: ${TARGET_URL}`);
    
    const browser = await puppeteer.launch({
        headless: true,
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    });

    const page = await browser.newPage();

    async function visit() {
        try {
            console.log(`[Puppeteer-Bot] [${new Date().toISOString()}] Открываю страницу пэда...`);
            await page.goto(TARGET_URL, { waitUntil: 'networkidle2' });

        } catch (err) {
            console.error(`[Puppeteer-Bot] Ошибка: ${err.message}`);
        }
    }

    setInterval(visit, 10000);
    await visit();
}

setTimeout(runBot, 10000);
