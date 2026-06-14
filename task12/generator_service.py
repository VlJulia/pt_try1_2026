#!/usr/bin/env python3
"""
HTTP-сервис генератора лабораторных данных.

POST /generate
{
  "folder": "lab_001"
}

Создаёт /shared/lab_001 и выполняет весь сценарий заново:
- Percona Server 5.7
- старые бэкапы
- keyring_file
- зашифрованные таблицы
- webapp
- актуальный зашифрованный backup
- evidence.img
"""
import traceback
import base64
import hashlib
import os
import random
import re
import shutil
import string
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import mysql.connector
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Util.Padding import pad
from flask import Flask, jsonify, request

# ============================================================
# Конфигурационные параметры
# ============================================================
LABS_ROOT = Path(os.environ.get("LABS_ROOT", "/shared")).resolve()

ROOT_PASS = "Recovery5"
USER_PASS = "Welcome2026!"
TARGET_USERNAME = "e.egor"
TARGET_FULLNAME = "Ермолаев	Егор"
TARGET_POSITION = "Системный администратор"
FLAG = f"FLAG{os.environ.get("FLAG")}"

BACKUP_YEAR = 2026
BACKUP_MONTH = 5
BACKUP_DAY = 11
BACKUP_DATE = f"{BACKUP_YEAR}-{BACKUP_MONTH:02d}-{BACKUP_DAY:02d}"

OLD1_DATE = f"{BACKUP_YEAR}-{max(1, BACKUP_MONTH-2):02d}-{BACKUP_DAY:02d}"
OLD2_DATE = f"{BACKUP_YEAR}-{max(1, BACKUP_MONTH-1):02d}-{BACKUP_DAY:02d}"

MIN_USERS = 10
MAX_USERS = 20
NUM_MESSAGES = 25

WEBAPP_DIR = Path("/var/www/webapp")
MYSQL_DATA_DIR = Path("/var/lib/mysql")
MYSQL_KEYRING_CONF = Path("/etc/mysql/percona-server.conf.d/keyring.cnf")

FOLDER_RE = re.compile(r"^[A-Za-z0-9._-]+$")

# Русские справочники
COMP_FILE = "/root/comp.csv" 
BASE=[]
def f():
    try:
        with open(COMP_FILE, 'r', encoding='utf-8') as f:
            for i in f:
                BASE.append((i.split(';')))
        print(BASE)
    except:...

    return 0
def load_comp():
    global BASE

    BASE.clear()

    with open(COMP_FILE, "r", encoding="utf-8") as fp:
        for line in fp:
            row = line.strip().split(";")

            if len(row) >= 4:
                BASE.append(row)

    print(f"Loaded {len(BASE)} employees")

    if not BASE:
        raise RuntimeError("comp.csv пуст")
MESSAGE_POOL = [
    "Привет! Как продвигается работа по проекту?",
    "Встреча перенесена на [время].",
    "Нужно срочно обновить сервер баз данных.",
    "Отправил отчёт на почту, проверь.",
    "Проблема с доступом к VPN, помоги!",
    "Собрание команды в пятницу, не забудь.",
    "Готово ли обновление безопасности?",
    "Не могу найти документацию по API.",
    "Обед в [время]?",
    "Запланировал митинг на завтра.",
    "Проверь логи, там что-то подозрительное.",
    "Сделай резервную копию перед обновлением.",
    "Новый сотрудник получил доступы.",
    "Сервер перегружен, нужно оптимизировать запросы.",
    "Поздравляю с днём рождения!",
    "Когда будет готов дизайн-макет?",
    "Тесты провалены, нужно исправлять.",
    "Кто забрал посылку с курьером?",
    "Предлагаю перенести встречу на час позже.",
    "Спасибо, всё работает."
]

# ============================================================
# Flask
# ============================================================
app = Flask(__name__)
generation_lock = threading.Lock()


# ============================================================
# Вспомогательные утилиты
# ============================================================
def run(cmd, check=True, **kwargs):
    """Выполнить shell-команду с выводом."""
    print(f"  RUN: {cmd}")
    return subprocess.run(cmd, shell=True, check=check, **kwargs)


def wait_for_mysql(password=None, database=None, timeout=180):
    """Ждать пока MySQL станет доступен."""
    deadline = time.time() + timeout
    last_exc = None

    while time.time() < deadline:
        try:
            conn_kwargs = {
                "user": "root",
                "host": "localhost",
            }
            if password is not None:
                conn_kwargs["password"] = password
            if database:
                conn_kwargs["database"] = database

            conn = mysql.connector.connect(**conn_kwargs)
            conn.close()
            return
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            time.sleep(2)

    raise RuntimeError(f"MySQL не поднялся за {timeout} секунд: {last_exc}")


def mysql_cmd(query, user="root", password=ROOT_PASS, database=None, connect_opts=""):
    opts = f"-u {user} --default-character-set=utf8mb4"
    if password is not None:
        if password == "":
            opts += " --skip-password"
        else:
            opts += f" -p{password}"
    if database:
        opts += f" {database}"
    run(f'mysql {connect_opts} {opts} -e "{query}"')


def transliterate(name):
    """Примитивная транслитерация русского в латиницу для username."""
    mapping = {
        "А": "A", "Б": "B", "В": "V", "Г": "G", "Д": "D", "Е": "E", "Ё": "E", "Ж": "Zh", "З": "Z",
        "И": "I", "Й": "I", "К": "K", "Л": "L", "М": "M", "Н": "N", "О": "O", "П": "P", "Р": "R",
        "С": "S", "Т": "T", "У": "U", "Ф": "F", "Х": "Kh", "Ц": "Ts", "Ч": "Ch", "Ш": "Sh", "Щ": "Shch",
        "Ъ": "", "Ы": "Y", "Ь": "", "Э": "E", "Ю": "Yu", "Я": "Ya",
    }
    return "".join(mapping.get(ch.upper(), ch) for ch in name)


def safe_folder_name(folder: str) -> str:
    folder = folder.strip()
    if not folder or not FOLDER_RE.fullmatch(folder):
        raise ValueError("folder должен быть простым именем без слэшей и спецсимволов")
    return folder


def cleanup_loop_by_file(image_path, mount_point=None):
    """
    Безопасно размонтирует точку (если задана) и удаляет все loop-устройства,
    связанные с указанным файлом образа. Не трогает другие устройства.
    """
    if mount_point:
        run(f"umount -l {mount_point} 2>/dev/null || true", check=False)
    result = subprocess.run(
        f"losetup -j '{image_path}'",
        shell=True, capture_output=True, text=True
    )
    for line in result.stdout.strip().split("\n"):
        if not line:
            continue
        device = line.split(":")[0]
        if device:
            run(f"losetup -d {device} 2>/dev/null || true", check=False)


# ============================================================
# Шаг 1: Установка / сброс Percona Server 5.7
# ============================================================

def install_percona():
    if not shutil.which("mysqld"):
        print("[*] Установка Percona Server 5.7...")
        run("apt-get update -qq")
        run("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq wget gnupg2 lsb-release curl libaio1")
        run("wget -q https://repo.percona.com/apt/percona-release_latest.generic_all.deb")
        run("dpkg -i percona-release_latest.generic_all.deb > /dev/null")
        run("percona-release setup ps57 > /dev/null")
        run("apt-get update -qq")
        run("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq percona-server-server-5.7")

    print("[*] Сброс MySQL datadir...")
    run("service mysql stop", check=False)
    run(f"rm -rf {MYSQL_DATA_DIR}")
    run(f"mkdir -p {MYSQL_DATA_DIR}")
    run(f"chown mysql:mysql {MYSQL_DATA_DIR}")
    run(f"mysqld --initialize-insecure --user=mysql --datadir={MYSQL_DATA_DIR}")
    run("service mysql start")
    wait_for_mysql(password="")
    mysql_cmd(
        f"ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '{ROOT_PASS}';"
        "FLUSH PRIVILEGES;",
        password="",
        connect_opts="--connect-expired-password"
    )
    wait_for_mysql(password=ROOT_PASS)


# ============================================================
# Шаг 2: Создание старых бэкапов (без j.doe, без шифрования)
# ============================================================
def create_old_backups(work_dir: Path):
    print("[*] Генерация старых пользователей и бэкапов...")
    mysql_cmd("CREATE DATABASE IF NOT EXISTS corp_messenger CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    mysql_cmd(
        "USE corp_messenger;"
        "CREATE TABLE users ("
        "  id INT AUTO_INCREMENT PRIMARY KEY,"
        "  username VARCHAR(50) UNIQUE,"
        "  password_hash VARCHAR(128),"
        "  encrypted_auth_key VARCHAR(256),"
        "  full_name VARCHAR(100),"
        "  position VARCHAR(100),"
        "  hint VARCHAR(255)"
        ") ENGINE=InnoDB;"
        "CREATE TABLE messages ("
        "  id INT AUTO_INCREMENT PRIMARY KEY,"
        "  sender_id INT,"
        "  recipient_ids VARCHAR(255),"
        "  encrypted_data TEXT,"
        "  sent_at DATETIME"
        ") ENGINE=InnoDB;"
    )

    total_users = random.randint(MIN_USERS, MAX_USERS)
    other_count = total_users - 1

    for _ in range(other_count):
        hum = random.choice(BASE)
        lname = hum[0]
        fname = hum[1]
        pos = hum[3]

        username_base = transliterate(fname[0]) + "." + transliterate(lname)
        username = username_base.lower()
        if username == TARGET_USERNAME:
            username = (transliterate(fname[:2]) + "." + transliterate(lname)).lower()

        fullname = f"{fname} {lname}"
        pwd = "".join(random.choices(string.ascii_letters + string.digits, k=12))
        salt = hashlib.md5(os.urandom(8)).hexdigest()[:8]
        password_hash = subprocess.check_output(
            f"openssl passwd -1 -salt '{salt}' '{pwd}'", shell=True
        ).decode().strip()

        mysql_cmd(
            f"INSERT IGNORE INTO users (username, password_hash, encrypted_auth_key, full_name, position, hint) "
            f"VALUES ('{username}', '{password_hash}', NULL, '{fullname}', '{pos}', NULL);",
            database="corp_messenger"
        )

    run("service mysql stop")
    backup1 = work_dir / f"backup_{OLD1_DATE}.tar.gz"
    run(f"tar czf {backup1} -C / var/lib/mysql /var/www/webapp 2>/dev/null || true")
    run("service mysql start")
    wait_for_mysql(password=ROOT_PASS)

    for _ in range(random.randint(2, 4)):
        hum = random.choice(BASE)
        lname = hum[0]
        fname = hum[1]
        pos = hum[3]

        username = (transliterate(fname[0]) + "." + transliterate(lname)).lower()
        if username == TARGET_USERNAME:
            username = (transliterate(fname[:2]) + "." + transliterate(lname)).lower()

        fullname = f"{fname} {lname}"
        pwd = "".join(random.choices(string.ascii_letters + string.digits, k=12))
        salt = hashlib.md5(os.urandom(8)).hexdigest()[:8]
        password_hash = subprocess.check_output(
            f"openssl passwd -1 -salt '{salt}' '{pwd}'", shell=True
        ).decode().strip()

        mysql_cmd(
            f"INSERT IGNORE INTO users (username, password_hash, encrypted_auth_key, full_name, position, hint) "
            f"VALUES ('{username}', '{password_hash}', NULL, '{fullname}', '{pos}', NULL);",
            database="corp_messenger"
        )

    run("service mysql stop")
    backup2 = work_dir / f"backup_{OLD2_DATE}.tar.gz"
    run(f"tar czf {backup2} -C / var/lib/mysql /var/www/webapp 2>/dev/null || true")
    run("service mysql start")
    wait_for_mysql(password=ROOT_PASS)

    return backup1, backup2


# ============================================================
# Шаг 3: Включение keyring_file и создание зашифрованных таблиц
# ============================================================
def setup_keyring_and_target():
    print("[*] Настройка keyring_file и добавление целевых данных...")

    MYSQL_KEYRING_CONF.parent.mkdir(parents=True, exist_ok=True)
    with open(MYSQL_KEYRING_CONF, "w", encoding="utf-8") as f:
        f.write(
            "[mysqld]\n"
            "early-plugin-load = keyring_file.so\n"
            "keyring_file_data = /var/lib/mysql/keyring\n"
        )

    run("touch /var/lib/mysql/keyring")
    run("chown mysql:mysql /var/lib/mysql/keyring")
    run("service mysql restart")
    wait_for_mysql(password=ROOT_PASS)

    mysql_cmd("DROP DATABASE IF EXISTS corp_messenger;")
    mysql_cmd("CREATE DATABASE IF NOT EXISTS corp_messenger CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    mysql_cmd(
        "USE corp_messenger;"
        "CREATE TABLE users ("
        "  id INT AUTO_INCREMENT PRIMARY KEY,"
        "  username VARCHAR(50) UNIQUE,"
        "  password_hash VARCHAR(128),"
        "  encrypted_auth_key VARCHAR(256),"
        "  full_name VARCHAR(100),"
        "  position VARCHAR(100),"
        "  hint VARCHAR(255)"
        ") ENGINE=InnoDB ENCRYPTION='Y';"
        "CREATE TABLE messages ("
        "  id INT AUTO_INCREMENT PRIMARY KEY,"
        "  sender_id INT,"
        "  recipient_ids VARCHAR(255),"
        "  encrypted_data TEXT,"
        "  sent_at DATETIME"
        ") ENGINE=InnoDB ENCRYPTION='Y';"
    )

    auth_key = os.urandom(32)
    user_key = SHA256.new(USER_PASS.encode()).digest()
    iv_zero = b"\x00" * 16
    cipher = AES.new(user_key, AES.MODE_CBC, iv=iv_zero)
    encrypted_auth_key = cipher.encrypt(pad(auth_key, AES.block_size))
    enc_auth_key_b64 = base64.b64encode(encrypted_auth_key).decode()

    jdoe_hash = subprocess.check_output(
        f"openssl passwd -1 -salt 'abcdefgh' '{USER_PASS}'", shell=True
    ).decode().strip()

    conn = mysql.connector.connect(user="root", password=ROOT_PASS, database="corp_messenger")
    cur = conn.cursor()

    total_users = random.randint(MIN_USERS, MAX_USERS)

    for _ in range(total_users - 1):
        hum = random.choice(BASE)
        lname = hum[0]
        fname = hum[1]
        pos = hum[3]

        username = (transliterate(fname[0]) + "." + transliterate(lname)).lower()
        if username == TARGET_USERNAME:
            username = (transliterate(fname[:2]) + "." + transliterate(lname)).lower()

        fullname = f"{fname} {lname}"
        pwd = "".join(random.choices(string.ascii_letters + string.digits, k=12))
        salt = hashlib.md5(os.urandom(8)).hexdigest()[:8]
        password_hash = subprocess.check_output(
            f"openssl passwd -1 -salt '{salt}' '{pwd}'", shell=True
        ).decode().strip()

        cur.execute(
            "INSERT IGNORE INTO users (username, password_hash, encrypted_auth_key, full_name, position, hint) "
            "VALUES (%s, %s, NULL, %s, %s, NULL)",
            (username, password_hash, fullname, pos)
        )

    cur.execute(
        "INSERT IGNORE INTO users (username, password_hash, encrypted_auth_key, full_name, position, hint) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (TARGET_USERNAME, jdoe_hash, enc_auth_key_b64, TARGET_FULLNAME, TARGET_POSITION,
         "распространённое английское слово + год + !")
    )
    conn.commit()

    cur.execute("SELECT id FROM users ORDER BY id")
    all_ids = [row[0] for row in cur.fetchall()]

    def encrypt_message(plaintext: str) -> str:
        iv = os.urandom(16)
        cipher = AES.new(auth_key, AES.MODE_CBC, iv=iv)
        ct = cipher.encrypt(pad(plaintext.encode(), AES.block_size))
        return base64.b64encode(iv + ct).decode()

    for _ in range(NUM_MESSAGES):
        sender_id = random.choice(all_ids)
        possible_recipients = [uid for uid in all_ids if uid != sender_id]
        if not possible_recipients:
            continue

        recip_id = random.choice(possible_recipients)
        recipient_ids = f",{recip_id},"
        text = random.choice(MESSAGE_POOL)

        if "[время]" in text:
            h = random.randint(0, 23)
            m = random.randint(0, 59)
            text = text.replace("[время]", f"{h:02d}:{m:02d}")

        month = random.choice([4, 5])
        day = random.randint(1, 28)
        hour = random.randint(8, 19)
        minute = random.randint(0, 59)
        sent_at = f"2026-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:00"

        enc_data = encrypt_message(text)
        cur.execute(
            "INSERT IGNORE INTO messages (sender_id, recipient_ids, encrypted_data, sent_at) "
            "VALUES (%s, %s, %s, %s)",
            (sender_id, recipient_ids, enc_data, sent_at)
        )

    flag_msg = f"Джон, вот код доступа к архиву с отчётами: {FLAG}. Удали это сообщение после прочтения."
    target_id = all_ids[-1]
    sender_for_flag = random.choice([uid for uid in all_ids if uid != target_id])
    enc_flag = encrypt_message(flag_msg)

    cur.execute(
        "INSERT INTO messages (sender_id, recipient_ids, encrypted_data, sent_at) "
        "VALUES (%s, %s, %s, %s)",
        (sender_for_flag, f",{target_id},", enc_flag, "2026-05-03 09:45:00")
    )

    conn.commit()
    cur.close()
    conn.close()

    return auth_key


# ============================================================
# Шаг 4: Создание актуального бэкапа и его шифрование
# ============================================================
def create_encrypted_backup(output_dir: Path, work_dir: Path):
    print("[*] Создание и шифрование актуального бэкапа...")
    run("service mysql stop")

    tar_path = work_dir / f"backup_{BACKUP_DATE}.tar.gz"
    enc_path = output_dir / "backup_full.tar.gz.enc"

    run(f"tar czf {tar_path} -C / var/lib/mysql /var/www/webapp")
    run(
        f"openssl enc -aes-256-cbc -pbkdf2 -salt -in {tar_path} "
        f"-out {enc_path} -pass pass:{ROOT_PASS}"
    )


# ============================================================
# Шаг 5: Вспомогательные файлы
# ============================================================
def create_webapp():
    print("[*] Создание PHP-скриптов...")
    shutil.rmtree(WEBAPP_DIR, ignore_errors=True)
    WEBAPP_DIR.mkdir(parents=True, exist_ok=True)

    with open(WEBAPP_DIR / "config.php", "w", encoding="utf-8") as f:
        f.write(
            "<?php\n"
            "define('DB_HOST', 'localhost');\n"
            "define('DB_USER', 'root');\n"
            f"define('DB_PASS', '{ROOT_PASS}');\n"
            "define('DB_NAME', 'corp_messenger');\n"
            "// Уязвимость: IV для шифрования ключей — строка из 16 нулевых байт!\n"
            "define('ENCRYPTION_IV', \"\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\");\n"
        )

    with open(WEBAPP_DIR / "login.php", "w", encoding="utf-8") as f:
        f.write(
            "<?php require_once 'config.php';\n"
            "function authenticate($user, $pass) {\n"
            "    return crypt($pass, '$1$abcdefgh$');\n"
            "}\n"
        )


def write_text_files(output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "backup.sh", "w", encoding="utf-8") as f:
        f.write(
            "#!/bin/bash\n"
            "DATE=$(date +%Y-%m-%d)\n"
            "tar czf /backups/backup_${DATE}.tar.gz /var/lib/mysql /var/www/webapp\n"
            "# Пароль для шифрования бэкапа совпадает с паролем root MySQL\n"
        )

    with open(output_dir / "cron.log", "w", encoding="utf-8") as f:
        f.write(f"{BACKUP_DATE} 02:00:01 CRON[1234]: (root) CMD (/usr/local/bin/backup.sh)\n")

    with open(output_dir / "todo.txt", "w", encoding="utf-8") as f:
        f.write(
            "TODO:\n"
            "- Удалять старые бэкапы чаще (место на диске)!\n"
            "- Небезопасный пароль - его нужно менять каждый месяц полностью, а не менять цифру в конце каждый раз. \n"
            "- Не, серьёзно: увижу 6 в конце пароля в июне - уволю весь отдел безопасности \n"
            "- IV для шифрования auth_key всё ещё из 16 нулей. Срочно заменить!\n"
            "- Проверить переписку j.doe — подозрение на утечку.\n"
            "- Пароль для расшифровки бэкапа = пароль root MySQL.\n"
        )


# ============================================================
# Шаг 6: Создание образа диска
# ============================================================
def create_image(output_dir: Path, work_dir: Path, backup1: Path, backup2: Path):
    print("[*] Создание образа диска...")
    img_path = output_dir / "evidence.img"
    mnt = Path(tempfile.mkdtemp(prefix="evidence_mnt_", dir="/mnt"))

    cleanup_loop_by_file(str(img_path), str(mnt))

    run(f"dd if=/dev/zero of={img_path} bs=1M count=200 status=none")
    run(f"mkfs.ext4 -F -O ^metadata_csum,^64bit {img_path} >/dev/null 2>&1")

    mnt.mkdir(parents=True, exist_ok=True)
    run(f"mount -o loop {img_path} {mnt}")
    run(f"mkdir -p {mnt}/backups")

    files_visible = {
        f"backup_{OLD1_DATE}.tar.gz": str(backup1),
        f"backup_{OLD2_DATE}.tar.gz": str(backup2),
    }
    files_to_delete = {
        f"backup_{BACKUP_DATE}.tar.gz.enc": str(output_dir / "backup_full.tar.gz.enc"),
        "backup.sh": str(output_dir / "backup.sh"),
        "cron.log": str(output_dir / "cron.log"),
        "todo.txt": str(output_dir / "todo.txt"),
    }

    for dst_name, src in {**files_visible, **files_to_delete}.items():
        shutil.copy(src, mnt / "backups" / dst_name)

    timestamp = f"{BACKUP_YEAR}{BACKUP_MONTH:02d}{BACKUP_DAY:02d}0200"
    for fn in os.listdir(mnt / "backups"):
        run(f"touch -t {timestamp} {mnt}/backups/{fn}")

    run(f"chmod 644 {mnt}/backups/*.enc {mnt}/backups/cron.log {mnt}/backups/todo.txt")
    run(f"chmod 755 {mnt}/backups/backup.sh")

    run("sync")

    for name in files_to_delete:
        os.remove(mnt / "backups" / name)

    run("sync")
    run(f"umount {mnt}")
    cleanup_loop_by_file(str(img_path))
    shutil.rmtree(mnt, ignore_errors=True)


# ============================================================
# Полный сценарий генерации
# ============================================================
def generate_lab(folder: str):
    folder = safe_folder_name(folder)
    output_dir = LABS_ROOT / folder

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=False)

    work_dir = Path(tempfile.mkdtemp(prefix=f"lab_{folder}_", dir="/tmp"))

    try:
        install_percona()
        backup1, backup2 = create_old_backups(work_dir)
        setup_keyring_and_target()
        create_webapp()
        create_encrypted_backup(output_dir, work_dir)
        write_text_files(output_dir)
        create_image(output_dir, work_dir, backup1, backup2)
        return sorted(os.listdir(output_dir))
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


# ============================================================
# HTTP API
# ============================================================
@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/generate")
def generate_route():
    payload = request.get_json(silent=True) or {}
    folder = str(payload.get("folder", "")).strip()

    if not folder or not FOLDER_RE.fullmatch(folder):
        return jsonify({
            "status": "error",
            "error": "folder должен быть простым именем без слэшей и спецсимволов"
        }), 400

    with generation_lock:
        try:
            files = generate_lab(folder)
            return jsonify({
                "status": "ok",
                "folder": folder,
                "output_dir": str((LABS_ROOT / folder).resolve()),
                "files": files,
            })
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            return jsonify({
                "status": "error",
                "error": str(exc),
            }), 500

@app.post("/delete")
def delete_route():
    data = request.get_json(silent=True) or {}

    folder = data.get("folder")

    if not folder:
        return jsonify({
            "status": "error",
            "error": "folder is required"
        }), 400

    target = os.path.abspath(os.path.join(LABS_ROOT, folder))

    # защита от ../../
    labs_root_abs = os.path.abspath(LABS_ROOT)

    if not target.startswith(labs_root_abs + "/"):
        return jsonify({
            "status": "error",
            "error": "invalid folder"
        }), 400

    if not os.path.exists(target):
        return jsonify({
            "status": "error",
            "error": "folder not found"
        }), 404

    try:
        shutil.rmtree(target)

        return jsonify({
            "status": "ok",
            "deleted": folder
        })

    except Exception as exc:
        return jsonify({
            "status": "error",
            "error": str(exc)
        }), 500
        
@app.get("/list")
def list_route():
    folders = []

    for name in os.listdir(LABS_ROOT):
        path = os.path.join(LABS_ROOT, name)

        if os.path.isdir(path):
            folders.append(name)

    return jsonify({
        "status": "ok",
        "folders": sorted(folders)
    })
# ============================================================
# Main
# ============================================================
if __name__ == "__main__":
    if os.geteuid() != 0:
        print("Запустите контейнер от root.")
        sys.exit(1)
    load_comp()
    LABS_ROOT.mkdir(parents=True, exist_ok=True)
    app.run(host="0.0.0.0", port=8080, threaded=False, use_reloader=False, debug=True)