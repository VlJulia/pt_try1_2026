#!/usr/bin/env python3
import random
import csv
import os
import json
from datetime import datetime, timedelta

PLAYER_IP = os.environ.get('TASK_8_PLAYER_IP', '192.168.1.100')
TARGET_USER = "mark.goodman"
SUSPICIOUS_TIME = "14:30:27" 

# Путь для логов
LOG_DIR = "./logs/nginx"
os.makedirs(LOG_DIR, exist_ok=True)


NOW = datetime.now()
suspicious_dt = datetime.strptime(f"{NOW.strftime('%Y-%m-%d')} {SUSPICIOUS_TIME}", "%Y-%m-%d %H:%M:%S")

if suspicious_dt > NOW:
    suspicious_dt -= timedelta(days=1)
    print(f"Suspicious time adjusted to yesterday: {suspicious_dt}")


START_TIME = NOW
END_TIME = NOW - timedelta(days=3)

print(f"Generating logs from {START_TIME} back to {END_TIME}")
print(f"Suspicious time: {suspicious_dt}")

users_ips = []
try:
    with open('users.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        users_ips = [row['IP'] for row in reader]
    print(f"Loaded {len(users_ips)} users")
except:
    print("No users.csv, using defaults")
    users_ips = [f"192.168.1.{i}" for i in range(10, 50)]

normal_ips = [ip for ip in users_ips if ip != PLAYER_IP]
if not normal_ips:
    normal_ips = ["192.168.1.100"]

access_logs = []

current_time = START_TIME
logs_generated = 0
player_logs_inserted = False

while current_time > END_TIME:

    step = random.randint(30, 300)
    next_time = current_time - timedelta(seconds=step)

    if not player_logs_inserted and next_time <= suspicious_dt <= current_time:
        t1 = suspicious_dt
        log1 = f'{PLAYER_IP} - - [{t1.strftime("%d/%b/%Y:%H:%M:%S +0300")}] "POST /user/login HTTP/1.1" 200 1234 "-" "curl/7.68.0"'
        access_logs.insert(0, log1)
        
        t2 = suspicious_dt + timedelta(seconds=2)
        log2 = f'{PLAYER_IP} - - [{t2.strftime("%d/%b/%Y:%H:%M:%S +0300")}] "GET /user/dashboard HTTP/1.1" 200 5678 "-" "curl/7.68.0"'
        access_logs.insert(0, log2)
        
        # Запись 3: через 5 секунд
        t3 = suspicious_dt + timedelta(seconds=5)
        log3 = f'{PLAYER_IP} - - [{t3.strftime("%d/%b/%Y:%H:%M:%S +0300")}] "GET /user/chat HTTP/1.1" 200 9999 "-" "curl/7.68.0"'
        access_logs.insert(0, log3)
        
        # Запись 4: через 10 секунд (еще одно действие)
        t4 = suspicious_dt + timedelta(seconds=10)
        log4 = f'{PLAYER_IP} - - [{t4.strftime("%d/%b/%Y:%H:%M:%S +0300")}] "POST /admin/backup HTTP/1.1" 200 2345 "-" "curl/7.68.0"'
        access_logs.insert(0, log4)
        
        player_logs_inserted = True
        logs_generated += 4
        print(f"  ✓ Inserted 4 player logs at {suspicious_dt}")
    
    # Обычная запись (не подозрительная)
    rand = random.random()
    
    if rand < 0.9:  # 90% нормальные запросы
        ip = random.choice(normal_ips)
        path = random.choice(['/', '/about', '/products', '/contact', '/api/status'])
        log_line = f'{ip} - - [{current_time.strftime("%d/%b/%Y:%H:%M:%S +0300")}] "GET {path} HTTP/1.1" 200 {random.randint(100,5000)} "-" "Mozilla/5.0"'
    else:  # 10% подозрительные от других IP
        ip = random.choice(['185.130.5.253', '45.155.205.233', '193.142.147.33', '94.103.93.212'])
        log_line = f'{ip} - - [{current_time.strftime("%d/%b/%Y:%H:%M:%S +0300")}] "POST /wp-admin HTTP/1.1" 404 123 "-" "curl/7.68.0"'
    
    # Добавляем в НАЧАЛО списка (так как движемся от настоящего к прошлому)
    access_logs.insert(0, log_line)
    logs_generated += 1
    
    # Двигаемся назад
    current_time = next_time
    
    # Прогресс
    if logs_generated % 200 == 0:
        print(f"  Generated {logs_generated} logs, current time: {current_time}")

# Если подозрительные логи не были вставлены (на всякий случай)
if not player_logs_inserted:
    print(f"  WARNING: Player logs not inserted! Adding at the end.")
    t = suspicious_dt
    access_logs.append(f'{PLAYER_IP} - - [{t.strftime("%d/%b/%Y:%H:%M:%S +0300")}] "POST /user/login HTTP/1.1" 200 1234 "-" "curl/7.68.0"')
    access_logs.append(f'{PLAYER_IP} - - [{(t + timedelta(seconds=2)).strftime("%d/%b/%Y:%H:%M:%S +0300")}] "GET /user/dashboard HTTP/1.1" 200 5678 "-" "curl/7.68.0"')
    access_logs.append(f'{PLAYER_IP} - - [{(t + timedelta(seconds=5)).strftime("%d/%b/%Y:%H:%M:%S +0300")}] "GET /user/chat HTTP/1.1" 200 9999 "-" "curl/7.68.0"')

print(f"\n Total logs generated: {logs_generated}")

# ============================================
# Сохраняем access.log
# ============================================

with open(f"{LOG_DIR}/access.log", 'w') as f:
    f.write('\n'.join(access_logs))

print(f"Saved access.log with {len(access_logs)} lines")

# ============================================
# Генерируем error.log
# ============================================

error_logs = []
current_time = END_TIME

for i in range(15):
    error_logs.append(f'{current_time.strftime("%Y/%m/%d %H:%M:%S")} [error] {random.randint(10000,99999)}#0: *{i} connect() failed (111: Connection refused)')
    current_time += timedelta(hours=random.randint(1, 8))

with open(f"{LOG_DIR}/error.log", 'w') as f:
    f.write('\n'.join(error_logs))

# ============================================
# Подсчет статистики
# ============================================

suspicious_player_logs = [l for l in access_logs if PLAYER_IP in l]
suspicious_other_logs = [l for l in access_logs if any(ip in l for ip in ['185.130.5.253', '45.155.205.233', '193.142.147.33', '94.103.93.212'])]

print(f"\n=== STATISTICS ===")
print(f"Total access logs: {len(access_logs)}")
print(f"  - Player suspicious logs: {len(suspicious_player_logs)}")
print(f"  - Other suspicious logs: {len(suspicious_other_logs)}")
print(f"  - Normal logs: {len(access_logs) - len(suspicious_player_logs) - len(suspicious_other_logs)}")
print(f"\nPlayer IP: {PLAYER_IP}")
print(f"Suspicious time: {suspicious_dt}")
print(f"Time range: {END_TIME} → {START_TIME}")

# Проверка порядка
print(f"\n First 3 logs (oldest):")
for i in range(min(3, len(access_logs))):
    print(f"  {access_logs[i][:120]}...")

print(f"\n Last 3 logs (newest):")
for i in range(max(0, len(access_logs)-3), len(access_logs)):
    print(f"  {access_logs[i][:120]}...")