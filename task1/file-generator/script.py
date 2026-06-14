import argparse
import sys

import pyzipper
from dotenv import load_dotenv
import os
import random
from datetime import datetime, timedelta
from dataclasses import dataclass

@dataclass
class BrowserLogEntry:
    site_url: str
    messages: list

load_dotenv()
Logs_len = 1000

github_messages = [
    "[Violation] Forced reflow while executing JavaScript took 30ms.",
    "[Violation] 'setTimeout' handler took 108ms",
    "POST https://collector.github.com/github/collect 503",
    "send @ analytics-client.js:125",
    "sendEvent @ analytics-client.js:58",
    "iE @ react-dom-client.production.js:10120",
    "iC @ react-dom-client.production.js:10101",
    "requestIdleCallback",
    "create-safe-indexed-db-storage.ts",
    "Navigated to https://github.com/"
]

portal_messages = [
    "GET https://document_management.internal/get_file/?file=lease_agreement.txt 200",
    "GET https://document_management.internal/document_categories/ 200",
    "POST https://document_management.internal/send_document/ 201",
    "[Error] Failed to load document: financial_report.txt not found",
    "[Warning] Invalid file type requested: invoice.pdf",
    "GET https://document_management.internal/?user_type=employee 200",
    "[Violation] Long task took 2500ms. Tasks longer than 50ms are reported only when this option is enabled.",
    "POST https://document_management.internal/send_document/ 400",
    "GET https://document_management.internal/get_file/?file=acceptance_certificate.txt 200",
    "[Error] Cannot access file payment_details.txt - permission denied",
    "XMLHttpRequest @ document-handler.js:45",
    "sendDocument @ app.js:120",
    "fetchCategories @ api-client.js:78",
    "GET https://document_management.internal/?user_type=manager 200",
    "[Violation] Forced reflow while executing JavaScript took 45ms.",
    "GET https://document_management.internal/get_file/?file=technical_passport.txt 200",
    "GET https://document_management.internal/document_categories/ 200",
    "POST https://document_management.internal/send_document/ 200",
    "[Warning] Slow network: document upload took 3200ms",
    "GET https://document_management.internal/get_file/?file=service_application.txt 200",
    "Navigated to https://document_management.internal/",
    "[Violation] 'setTimeout' handler took 156ms",
    "POST https://document_management.internal/send_document/ 500",
    "[Error] Unexpected response format",
    "request @ xhr-wrapper.js:32"
]

google_messages = [
    "GET https://www.google.com/search?q=python 200",
    "GET https://www.google.com/search?q=locust 200",
    "GET https://www.google.com/search?q=load+testing 200",
    "GET https://www.google.com/search?q=performance+testing 200",
    "GET https://www.google.com/search?q=web+development 200",
    "GET https://www.google.com/search?q=machine+learning 200",
    "Failed to load resource: the server responded with a status of 499 ()",
    "Загрузка Fetch завершена: POST (https://play.google.com/log?format=json...)",
]

wikipedia_messages = [
    "GET https://wikipedia.org/wiki/Python_(programming_language) 200",
    "GET https://wikipedia.org/wiki/Locust_(software) 200",
    "GET https://wikipedia.org/wiki/Load_testing 200",
    "GET https://wikipedia.org/wiki/Performance_testing 200",
    "GET https://wikipedia.org/wiki/Web_development 200",
    "GET https://wikipedia.org/wiki/Machine_learning 200",
    "[Error] Failed to load resource: the server responded with a status of 404 ()",
    "Navigated to https://wikipedia.org/wiki/Main_Page",
    "[Violation] 'requestAnimationFrame' handler took 103ms",
    "[Violation] Forced reflow while executing JavaScript took 71ms",
    "This page is using the deprecated ResourceLoader module 'moment'.",
    "Forced reflow while executing JavaScript"
]

youtube_messages = [
    "LegacyDataMixin will be applied to all legacy elements.",
    "Set `_legacyUndefinedCheck: true` on element class to enable.",
    "GET https://youtube.com/watch?v=dQw4w9WgXcQ 200",
    "[Violation] Added non-passive event listener to a scroll-blocking event",
    "GET https://youtube.com/channel/UC-9-kyTW8ZkZNDHQJ6FgpwQ 200",
    "Failed to load resource: the server responded with a status of 403",
    "GET https://youtube.com/user/Google 200",
    "Navigated to https://youtube.com/",
    "[Violation] 'setTimeout' handler took 200ms",
]

corporate_website_messages = [
    "GET https://corporate_website.com/login/ 200",
    "POST https://corporate_website.com/login/ 302",
    "Payload: username=admin@company.com&password=[REDACTED]",
    "GET https://corporate_website.com/dashboard/ 200",
    "GET https://corporate_website.com/chat/ 200",
    "GET https://corporate_website.com/documents/ 200",
    "GET https://corporate_website.com/api/documents/ 200",
    "[Error] У вас нет доступа к этому документу. 403",
    "GET https://corporate_website.com/api/documents/?category=reports 200",
    "Payload: username=user@company.com&password=[REDACTED]",
    "GET https://corporate_website.com/tasks/ 200",
    "POST https://corporate_website.com/api/documents/download/5 200",
    "Payload: username=unknown&password=[REDACTED]",
    "GET https://corporate_website.com/api/documents/download/3 404",
    "POST https://corporate_website.com/login/ 200",
    "Payload: username=admin@company.com&password=[REDACTED]",
    "GET https://corporate_website.com/ 302",
    "[Error] Документ не найден. 404",
    "Navigated to https://corporate_website.com/dashboard/",
    "[Violation] Forced reflow while executing JavaScript took 52ms.",
]

sites = [
    BrowserLogEntry(site_url="https://www.google.com/", messages=google_messages),
    BrowserLogEntry(site_url="https://wikipedia.org/wiki/", messages=wikipedia_messages),
    BrowserLogEntry(site_url="https://corporate_website.com", messages=corporate_website_messages),
    BrowserLogEntry(site_url="https://documents_portal.com", messages=portal_messages),
    BrowserLogEntry(site_url="https://youtube.com/", messages=youtube_messages),
    BrowserLogEntry(site_url="https://github.com", messages=github_messages),

]



def browser_logs_create(count=1):
    TARGET_DIR = os.getenv('TARGET_DIR','./')
    ZIP_PASSWORD = os.getenv('ZIP_PASSWORD','123321')
    ANSWER_LOGIN_5 = os.getenv('ANSWER_LOGIN_5','asds')
    target_row=f"https://corporate_website.com - POST https://corporate_website.com/login?username=markc21&password={ANSWER_LOGIN_5} 401"
    set_row = random.randint(0,count)
    with pyzipper.AESZipFile(
        TARGET_DIR+f"browser_activity.zip",
        mode='w',
        compression=pyzipper.ZIP_LZMA,
        encryption=pyzipper.WZ_AES
    ) as archive:
        archive.setpassword(ZIP_PASSWORD.encode('utf-8'))
        for k in range(count):
            d = datetime.now() - timedelta(days=k)
            d2 = datetime.now() - timedelta(days=k+1)
            zip_time = (d.year, d.month, d.day, 0, 0, 0)
            filename = f"browser-activity-{d2.date()}.log"
            with archive.open(filename, 'w') as log_file:
                
                random.seed(f'{datetime.now()}')
                answer_line = random.randint(0, Logs_len-1)

                is_site_change = 1
                prev_site = ""

                for i in range(Logs_len):

                    if (i == answer_line) and set_row:
                        log_file.write(f'{target_row}\n'.encode('utf-8'))
                    else:
                        # случайно собираем строку из Сайт - Дата - Время - Метод - URL - Код ответа
                        if is_site_change == 1:
                            site = random.choice(sites)
                            prev_site = site
                            is_site_change = random.randint(0, 1)
                        else:
                            site = prev_site
                            is_site_change = 1          
                        log_file.write(f'{site.site_url} - {random.choice(site.messages)}\n'.encode('utf-8'))
            archive.NameToInfo[filename].date_time = zip_time








if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create browser logs.")
    parser.add_argument("--count", type=int, default=5)
    

    parser.add_argument("--wipe", action="store_true")
    
    args = parser.parse_args()
    
    browser_logs_create(args.count)
    print("Browser activity log created successfully.")

    if args.wipe:
        try:
            with open(__file__, 'w') as self_file:
                self_file.write("")
            print("Script credentials successfully wiped.")
        except Exception as e:
            print(f"Wipe skipped or blocked by read-only filesystem: {e}")
