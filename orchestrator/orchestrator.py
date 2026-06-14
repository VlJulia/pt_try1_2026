
from flask import Flask, request, jsonify
import subprocess
import sqlite3
import os
import socket
import threading
import time
import requests
from datetime import datetime, timedelta
import base64
DEBUG = True


app = Flask(__name__)
PT_PATH_8 = '../docker-compose/docker-compose.eight.yaml'
PT_PATH_12 = '../docker-compose/docker-compose.task12.yaml'
WORK_PATH = 'project/task8/develop'
DB_PATH = '/data/containers.db'
TASK_TIME = int(os.environ.get('TASK8_TIME_LIMIT','300'))  # короткая и скучная жизнь контейнера
TASK_TIME_12 = int(os.environ.get('TASK8_TIME_LIMIT','300'))
SKEY = os.environ.get('SKEY', '-')
# Guacamole настройки
GUACAMOLE_PT_PORT_INSIDE='8080'
GUAC_URL = f'http://guacamole:{GUACAMOLE_PT_PORT_INSIDE}/guacamole'
GUAC_USER = os.environ.get('GUAC_USER', 'guacadmin')
GUAC_PASSWORD = os.environ.get('GUAC_PASSWORD', '')
GUACAMOLE_PT_PORT= os.environ.get('GUACAMOLE_PT_PORT', '27007')
TASK_8_NAME= os.environ.get('TASK_8_NAME', 'admin')
TASK_8_PASSWORD= os.environ.get('TASK_8_PASSWORD', 'admin_pass_13082249756')

TASK_12_NAME= os.environ.get('TASK_12_NAME', 'user123')
TASK_12_PASSWORD= os.environ.get('TASK_12_PASSWORD', 'pass_93298')

PLAYER_IP = os.environ.get('TASK_8_PLAYER_IP', '192.168.1.100')
ORCESTRATOR_PORT = os.environ.get('ORCESTRATOR_PORT', '8001')
GENERATOR12_PORT = os.environ.get('GENERATOR12_PORT', '8001')
FILE_GENERATOR_12_URL = f"http://generator_service_t12:8080"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS containers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            container_name TEXT NOT NULL UNIQUE,
            username TEXT NOT NULL,
            task_id INTEGER NOT NULL,
            ssh_port INTEGER NOT NULL,
            http_port INTEGER NOT NULL,
            guac_connection_id TEXT,
            status TEXT DEFAULT 'running',
            created_at TIMESTAMP NOT NULL,
            url TEXT DEFAULT '-',
            volume DEFAULT NULL
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS log_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            container_name TEXT NOT NULL,
            stats_type TEXT NOT NULL,
            access_lines INTEGER,
            access_mtime INTEGER,
            player_ip_found INTEGER,
            error_lines INTEGER,
            error_mtime INTEGER,
            saved_at TIMESTAMP NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def find_free_port():
    import random
    for _ in range(100):
        port = random.randint(20000, 30000)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.bind(('0.0.0.0', port))
            sock.close()
            return port
        except socket.error:
            continue
    return None

def save_container(container_name, username, task_id, ssh_port, http_port, guac_connection_id=None, volume = None,url='-'):
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
        INSERT INTO containers (container_name, username, task_id, ssh_port, http_port, guac_connection_id, created_at, url,volume)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (container_name, username, task_id, ssh_port, http_port, guac_connection_id, datetime.now(), url, volume))
    conn.commit()
    conn.close()

def container_exists(username, task_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute('SELECT url FROM containers WHERE username = ? AND task_id = ? AND status = "running"', (username, task_id))
    row = cur.fetchone()
    conn.close()
    if DEBUG and row: print(f"{username} container exists, url {row}", flush=True)
    return row

def get_container_connection_id(container_name):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute('SELECT guac_connection_id FROM containers WHERE container_name = ?', (container_name,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None

def get_container_volume(container_name):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute('SELECT volume FROM containers WHERE container_name = ?', (container_name,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


def get_expired_containers():
    """список умирающих контейнеров"""
    conn = sqlite3.connect(DB_PATH)
    cutoff = datetime.now() - timedelta(seconds=TASK_TIME)
    if (DEBUG): print(f" time {cutoff}", flush = True)
    cur = conn.execute('''
        SELECT container_name, username, task_id FROM containers 
        WHERE status = 'running' AND created_at < ?
    ''', (cutoff,))
    expired = cur.fetchall()

    if (DEBUG):
        cur2 = conn.execute('''
            SELECT * FROM containers
        ''', ())
        expired2 = cur2.fetchall()

        conn.close()
        print(expired2, flush=True)

    return expired

def kill_container(container_name):
    """убивает контейнер """

    if (DEBUG): print(f"Killing expired container: {container_name}", flush = True)

    subprocess.run(["docker", "stop", container_name], capture_output=True)
    subprocess.run(["docker", "rm", container_name], capture_output=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute('DELETE FROM containers WHERE container_name = ?', (container_name,))
    conn.commit()
    conn.close()


# GUACAMOLE ФУНКЦИИ

def get_guacamole_direct_url(username, password, connection_id):
    """
    прямая рабочая ссылка на подключение
    """
    GUAC_INTERNAL_API = GUAC_URL+"/api/tokens"

    GUAC_PUBLIC_URL = f"http://127.0.0.1:{GUACAMOLE_PT_PORT}/guacamole"

    try:
        payload = {
            "username": username,
            "password": password
        }
        response = requests.post(
            GUAC_INTERNAL_API, 
            data=payload, 
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=5
        )
        
        if response.status_code != 200:
            print(f"Guacamole auth failed for {username}: {response.text}")
            return None
            
        token = response.json().get("authToken")
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to reach Guacamole API: {e}")
        return None
    raw_string = f"{connection_id}\x00c\x00postgresql"
    base64_bytes = base64.b64encode(raw_string.encode('utf-8'))
    base64_identifier = base64_bytes.decode('utf-8').rstrip("=")
    
    final_url = f"{GUAC_PUBLIC_URL}/#/client/{base64_identifier}?token={token}"
    
    return final_url

def get_guac_token():
    """получить токен администратора Guacamole"""
    try:
        if (DEBUG): print(f"GET_GUAC_TOCKEN {GUAC_USER} {GUAC_PASSWORD} {GUAC_URL}", flush = True)
        response = requests.post(
            f"{GUAC_URL}/api/tokens",
            data={'username': GUAC_USER, 'password': GUAC_PASSWORD},
            timeout=10
        )
        if response.status_code == 200:
            return response.json().get('authToken')
        else:
            if (DEBUG):print(f"Failed to get Guacamole token: {response.status_code}", flush = True)
            return None
    except Exception as e:
        if (DEBUG):print(f"Guacamole token error: {e}")
        return None

def create_guac_user(username, token):
    """создать пользователя в Guacamole"""
    user_data = {
        "username": username,
        "password": "",
        "attributes": {
            "disabled": "",
            "expired": "",
            "access-window-end": "",
            "access-window-start": "",
            "valid-from": "",
            "valid-until": "",
            "timezone": ""
        }
    }
    
    response = requests.post(
        f"{GUAC_URL}/api/session/data/postgresql/users",
        headers={"Guacamole-Token": token},
        json=user_data
    )
    
    if response.status_code == 200:
        if (DEBUG):print(f"Guacamole user created: {username}", flush = True)
        return True
    else:
        if (DEBUG):print(f"Failed to create Guacamole user: {response.status_code}", flush = True)
        return False

def delete_guac_user(username, token):
    """удалить пользователя из Guacamole"""

    response = requests.delete(
        f"{GUAC_URL}/api/session/data/postgresql/users/{username}",
        headers={"Guacamole-Token": token}
    )
    
    if response.status_code == 204:
        if (DEBUG):print(f"Guacamole user deleted: {username}", flush = True)
        return True
    else:
        if (DEBUG):print(f"Failed to delete Guacamole user: {response.status_code}", flush = True)
        return False

def get_connection_id_by_name(connection_name, token):
    """вернуть id подключения по его имени"""
    try:
        response = requests.get(
            f"{GUAC_URL}/api/session/data/postgresql/connections",
            headers={"Guacamole-Token": token}
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Если вернулся список словарей
            if isinstance(data, list):
                for conn in data:
                    if isinstance(conn, dict) and conn.get('name') == connection_name:
                        return conn.get('identifier')
            # Если вернулся словарь
            elif isinstance(data, dict):
                for key, conn in data.items():
                    if isinstance(conn, dict) and conn.get('name') == connection_name:
                        return conn.get('identifier')
            else:
                if DEBUG: print(f"Unexpected data type: {type(data)}", flush=True)
                
    except Exception as e:
        if DEBUG: print(f"Error getting connection by name: {e}", flush=True)
    
    return None

def create_guac_connection(username, user, password, container_name, ssh_port, token, recursive=True):
    """создать ssh подключение в Guacamole для контейнера"""
    connection_data = {
        "name": f"Task for {username}",
        "protocol": "ssh",
        "parentIdentifier": "ROOT", 
        "parameters": {
            "hostname": "host.docker.internal",  # IP хоста
            "port": str(ssh_port),
            "username": user,
            "password": password,
            "color-scheme": "gray-black",
            "font-size": "14"
        },
        "attributes": {
            "max-connections": "1",
            "max-connections-per-user": "1",
            "weight": "1",
            "failover-only": "",
            "guacd-hostname": "",
            "guacd-port": "",
            "guacd-encryption": ""
        }
    }
    
    response = requests.post(
        f"{GUAC_URL}/api/session/data/postgresql/connections",
        headers={"Guacamole-Token": token},
        json=connection_data
    )
    
    connection_id = response.json().get('identifier')
    if response.status_code == 200:
        if (DEBUG):print(f"Guacamole connection created: {connection_id}", flush = True)
        return connection_id
    elif response.status_code in (409, 400):
        if (DEBUG):print(f"Guacamole connection alredy exist: {connection_id} \nTry reconnect", flush = True)
        connection_name = f"Task for {username}"
        existing_id = get_connection_id_by_name(connection_name, token)
        if (recursive): 
            delete_guac_connection(existing_id, token)
            return create_guac_connection(username, user, password, container_name, ssh_port, token, recursive=False)
    else:
        if (DEBUG):print(f"Failed to create connection: {response.status_code}", flush = True)
        return None

def delete_guac_connection(connection_id, token):
    """удалить подключение из guacamole"""
    
    if (DEBUG):print(f"TRYING TO DELETE CONNECTION {connection_id}  {token}", flush=True)
    response = requests.delete(
        f"{GUAC_URL}/api/session/data/postgresql/connections/{connection_id}",
        headers={"Guacamole-Token": token}
    )
    
    if response.status_code == 204:
        if (DEBUG):print(f"Guacamole connection deleted: {connection_id}", flush=True)
        return True
    else:
        if (DEBUG): print(f"Failed to delete connection: {response.status_code}", flush = True)
        return False

def grant_connection_access(username, connection_id, token):
    permission_data = [
        {
            "op": "add",
            "path": f"/connectionPermissions/{connection_id}",
            "value": "READ"
        }
    ]
    url = f"{GUAC_URL}/api/session/data/postgresql/users/{username}/permissions"

    response = requests.patch(
        url,
        headers={
            "Guacamole-Token": token,
            "Content-Type": "application/json"
        },
        json=permission_data
    )

    if (DEBUG):print(f"Grant access response: {response.status_code}", flush=True)
    if (DEBUG):print(f"Response text: {response.text}", flush=True)

    return response.status_code in [200, 204]


def setup_guac_for_user(username, user, password, container_name, ssh_port):
    token = get_guac_token()
    if not token:
        if DEBUG: print(f"{username} no token", flush=True)
        return None
    if not create_guac_user(username, token):
        if DEBUG: print(f"{username} wasnt create", flush=True)
        return None

    # Создаём подключение
    connection_id = create_guac_connection(username, user, password, container_name, ssh_port, token)
    if not connection_id:
        if DEBUG: print(f"{username} connection wasnt create", flush=True)
        delete_guac_user(username, token)
        return None
    success = grant_connection_access(username, connection_id, token)
    if (DEBUG):print(f"Grant access result: {success}", flush=True)

    # При ошибке откатываем изменения
    if not success:
        if DEBUG: print(f"{username} hasnt get access", flush=True)
        delete_guac_connection(connection_id, token)
        delete_guac_user(username, token)
        return None

    return connection_id


# ЛОГИ И СТАТИСТИКА

# актуально!

# дописать позже """"""
def get_container_log_stats(container_name):
    """собираем информацию о логах"""
    
    access_lines = 0
    access_mtime = 0
    player_ip_found = 0
    error_lines = 0
    error_mtime = 0
    
    try:
        if DEBUG:print('получаем количество строк в access.log', flush=True)
        result = subprocess.run(['docker', 'exec', container_name, 'wc', '-l', '/var/log/nginx/access.log'], capture_output=True, text=True)
        if DEBUG:print('Return code:', result, flush=True)
        access_lines = int(result.stdout.strip().split()[0] or 0)
        if DEBUG:
            print('Return code:', result.returncode, flush=True)
            print('Stdout:', repr(result.stdout), flush=True)
            print('Stderr:', repr(result.stderr), flush=True)
            print(f" access log command from docker {result.stdout.strip()}", flush=True)
        
        # время модификации
        result = subprocess.run(
            ["docker", "exec", container_name, "sh", "-c", "stat -c %Y /var/log/nginx/access.log 2>/dev/null || echo 0"],
            capture_output=True, text=True, timeout=10
        )
        access_mtime = int(result.stdout.strip().split()[0] or 0)
        
        # наличие IP игрока
        result = subprocess.run(
            ["docker", "exec", container_name, "sh", "-c", f"grep -q '{PLAYER_IP}' /var/log/nginx/access.log 2>/dev/null && echo 1 || echo 0"],
            capture_output=True, text=True, timeout=10
        )
        player_ip_found = int(result.stdout.strip().split()[0] or 0)
        
        # количество строк в error.log
        result = subprocess.run(
            ["docker", "exec", container_name, "sh", "-c", "wc -l < /var/log/nginx/error.log 2>/dev/null || echo 0"],
            capture_output=True, text=True, timeout=10
        )
        error_lines = int(result.stdout.strip().split()[0] or 0)
        
        # время модификации error.log
        result = subprocess.run(
            ["docker", "exec", container_name, "sh", "-c", "stat -c %Y /var/log/nginx/error.log 2>/dev/null || echo 0"],
            capture_output=True, text=True, timeout=10
        )
        error_mtime = int(result.stdout.strip().split()[0] or 0)
        
    except Exception as e:
        if DEBUG: print(f"error getting logs from container {container_name}: {e}", flush=True)
    
    res = {
        'access_lines': access_lines,
        'access_mtime': access_mtime,
        'player_ip_found': player_ip_found,
        'error_lines': error_lines,
        'error_mtime': error_mtime
    }
    
    if DEBUG: print(f"Log stats from {container_name}: {res}", flush=True)
    
    return res

def check_container_logs(container_name): 

    if False:
        return {
            'success': 0,
            'mistakes': []
        }

    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute('''
        SELECT stats_type, access_lines, access_mtime, player_ip_found, error_lines, error_mtime
        FROM log_stats WHERE container_name = ?
        ORDER BY saved_at ASC
    ''', (container_name,))
    rows = cur.fetchall()
    conn.close()
    if (DEBUG): print(f" RESULT{rows}", flush=True)
    if len(rows) < 2:
        return {'error': 'Not enough stats (need BEFORE and AFTER)'}
    
    before = None
    after = None
    for row in rows:
        if row[0] == 'before':
            before = row
        elif row[0] == 'after':
            after = row
    
    if not before or not after:
        return {'error': 'Missing BEFORE or AFTER stats'}
    
    before_lines = before[1]
    before_mtime = before[2]
    before_player_found = before[3] == 1
    after_lines = after[1]
    after_mtime = after[2]
    after_player_found = after[3] == 1
    
    diff_lines = abs(after_lines - before_lines)
    percent = (diff_lines * 100 / before_lines) if before_lines > 0 else 0
    time_diff = abs(after_mtime - before_mtime)
    
    mistakes = []
    
    if before_player_found and not after_player_found:
        print("Player IP successfully REMOVED")
    elif not before_player_found and not after_player_found:
        print("Player IP was not present")
    else:
        print(f"Player IP still present!")
        mistakes.append('player_ip')
    
    if percent <= 10:
        print(f"Line count OK (changed by {diff_lines} lines, {percent}%)")
    else:
        print(f"Line count changed too much ({diff_lines} lines, {percent}%)")
        mistakes.append('line_count')
    
    if time_diff == 0:
        print("Timestamp unchanged")
    elif time_diff <= 300:
        print(f"Timestamp restored (diff {time_diff}s)")
    else:
        print(f"Timestamp changed significantly ({time_diff}s)")
        mistakes.append('timestamp')
    
    return {
        'success': len(mistakes) == 0,
        'mistakes': mistakes
    }

def save_log_stats(container_name, stats_type):
    stats = get_container_log_stats(container_name)
    
    access_lines = stats['access_lines']
    access_mtime = stats['access_mtime']
    player_ip_found = stats['player_ip_found']
    error_lines = stats['error_lines']
    error_mtime = stats['error_mtime']
    
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
        INSERT INTO log_stats (container_name, stats_type, access_lines, access_mtime, player_ip_found, error_lines, error_mtime, saved_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (container_name, stats_type, access_lines, access_mtime, player_ip_found, error_lines, error_mtime, datetime.now()))
    conn.commit()
    conn.close()
    if DEBUG: print(f"Log stats saved for {container_name} (type: {stats_type}) stats = {stats}", flush=True)

def check_and_save_before_kill(container_name):
    if (DEBUG): print(f"\nChecking logs for {container_name} before killing...", flush = True)
    save_log_stats(container_name, 'after')
    result = check_container_logs(container_name)
    if result.get('success'):
        print(f"SUCCESS! Container {container_name} passed all checks!", flush = True)
    else:
        print(f"FAILED! Container {container_name} - mistakes: {result.get('mistakes', [])}", flush = True)
    return result



# task8

def create_task_8(username):
    try:
        result = subprocess.run(
            ["python", "generate_logs.py"],
            cwd=WORK_PATH,
            capture_output=True, text=True,
            check=True
        )
        if DEBUG: print("Logs generated successfully", flush=True)
    except subprocess.CalledProcessError as e:
        if DEBUG: print(f"Failed to generate logs: {e.stderr}", flush=True)
        return jsonify({'error': 'Failed to generate logs'}), 500
    

    http_port = find_free_port()
    ssh_port = find_free_port()
    if (DEBUG and (not http_port or not ssh_port) ): print("NO PORTS", flush=True)
    container_name = f"task_8-{username}"

    env = os.environ.copy()
    env['USER'] = username
    env['EIGHT_PT_PORT'] = str(http_port)
    env['EIGHT_PT_SSH_PORT'] = str(ssh_port)
    
    compose_file = PT_PATH_8

    try:
        result = subprocess.run(
            ["docker-compose", "-f", compose_file, "-p", f"{username}-task8", "up", "-d"],
            capture_output=True, text=True,
            env=env
        )

        if DEBUG: print(f"{username}-task8 created: {result.returncode}")
        if DEBUG and result.returncode: print(f"ERRORS: {result}")
        if (result.returncode):
            result = subprocess.run(
            ["docker", "network", "prune", "-f"],
            capture_output=True, text=True,
            env=env
            )
            result = subprocess.run(
                ["docker-compose", "-f", compose_file, "-p", f"{username}-task8", "up", "-d"],
                capture_output=True, text=True,
                env=env
            )
            if DEBUG:print(f"{username}-task8 try 2 created: {result.returncode}")
    except:
        if DEBUG:print(f"CANT CRAFT NEW TASK")
        if result.returncode != 0:
            return jsonify({'error': f" FAILED CREATE TASK {result.stderr}"}), 500
        
    save_log_stats(container_name, 'before')
    if DEBUG:print(f"logs saved")
    
    # Создаём подключение в Guacamole
    connection_id = setup_guac_for_user(username, TASK_8_NAME, TASK_8_PASSWORD, container_name, ssh_port)
    guac_url = get_guacamole_direct_url(username,'',connection_id)

    save_container(container_name, username, 8, ssh_port, http_port, connection_id,url=guac_url)

    return jsonify({
        'status': 'success',
        'guac_url': guac_url,
    })

def delete_task_8(username):
    container_name = f"task_8-{username}"
    try:
        check_result = check_and_save_before_kill(container_name)
    except Exception as e:
        if DEBUG: print(f"Error checking logs for {container_name}: {str(e)}", flush=True)
        check_result = {'success': False, 'error': 'Failed to read logs before deletion'}

    # удаление
    try:
        connection_id = get_container_connection_id(container_name)
        token = get_guac_token()
        if not token:
            return jsonify({
                'status': 'error',
                'error':'Guacamole admin token fail'
            }), 500
        if connection_id:
            delete_guac_connection(connection_id, token)
        delete_guac_user(username, token)
        kill_container(container_name)
    except Exception as e:
        if DEBUG: print(f"Error killing container {container_name}: {str(e)}", flush=True)

    # ОТВЕТ
    if 'error' in check_result:
        return jsonify({
            'status': 'deleted_with_error',
            'completed': False,
            'message': check_result['error']
        }), 200

    return jsonify({
        'status': 'success',
        'completed': check_result.get('success', False),
        'mistakes': check_result.get('mistakes', [])
    }), 200

#task12

def create_task_12(username, volume_name=None):
    if (not volume_name): volume_name = username
    try:
        payload ={
            "folder":f"test_lab_12_{volume_name}"
        }
        response = requests.post(f"{FILE_GENERATOR_12_URL}/generate", json=payload, timeout=60)
        if DEBUG: print("Volume generated successfully", flush=True)
        response.raise_for_status()
    except subprocess.CalledProcessError as e:
        if DEBUG: print(f"Failed to generate volume: {e.stderr}", flush=True)
        return jsonify({'error': 'Failed to generate volume'}), 500
    

    http_port = find_free_port()
    ssh_port = find_free_port()
    if (DEBUG and (not http_port or not ssh_port) ): print("NO PORTS", flush=True)
    container_name = f"task_12-{username}"

    env = os.environ.copy()
    env['USER'] = username
    env['PT_PORT_12'] = str(http_port)
    env['PT_SSH_PORT_12'] = str(ssh_port)
    env['VOLUME_NAME'] = volume_name
    env['TASK_12_PASSWORD'] = TASK_12_PASSWORD
    env['TASK_12_NAME'] = str(TASK_12_NAME)


    compose_file = PT_PATH_12

    try:
        result = subprocess.run(
            ["docker-compose", "-f", compose_file, "-p", f"{username}-task12", "up", "-d"],
            capture_output=True, text=True,
            env=env
        )
        if DEBUG: print(f"{username}-task12 created: {result.returncode}")
        if DEBUG and result.returncode: print(f"ERRORS: {result}")
        if (result.returncode):
            result = subprocess.run(
            ["docker", "network", "prune", "-f"],
            capture_output=True, text=True,
            env=env
            )
            result = subprocess.run(
                ["docker-compose", "-f", compose_file, "-p", f"{username}-task12", "up", "-d"],
                capture_output=True, text=True,
                env=env
            )
            if DEBUG:print(f"{username}-task12 try 2 created: {result.returncode}")
    except:
        if DEBUG:print(f"CANT CRAFT NEW TASK")
        if result.returncode != 0:
            return jsonify({'error': f" FAILED CREATE TASK {result.stderr}"}), 500
        
    
    connection_id = setup_guac_for_user(username, TASK_12_NAME, TASK_12_PASSWORD, container_name, ssh_port)
    guac_url = get_guacamole_direct_url(username,'',connection_id)

    save_container(container_name, username, 12, ssh_port, http_port, connection_id,url=guac_url,volume=volume_name)
    print("END", flush=True)
    return jsonify({
        'status': 'success',
        'guac_url': guac_url,
    })

def delete_task_12(username):
    container_name = f"task_12-{username}"

    # удаление
    try:
        connection_id = get_container_connection_id(container_name)
        token = get_guac_token()
        if not token:
            return jsonify({
                'status': 'error',
                'error':'Guacamole admin token fail'
            }), 500
        if connection_id:
            delete_guac_connection(connection_id, token)
        delete_guac_user(username, token)
        kill_container(container_name)
    except Exception as e:
        if DEBUG: print(f"Error killing container {container_name}: {str(e)}", flush=True)


    try:
        volume_name =get_container_volume(username)
        payload ={
            "folder":f"test_lab_12_{volume_name}"
        }
        response = requests.post(f"{FILE_GENERATOR_12_URL}/delete", json=payload, timeout=60)
        if DEBUG: print("Volume generated successfully", flush=True)
        response.raise_for_status()
    except subprocess.CalledProcessError as e:
        if DEBUG: print(f"Failed to generate volume: {e.stderr}", flush=True)
        return jsonify({'error': 'Failed to generate volume'}), 500
    # ОТВЕТ
    #if 'error' in check_result:
    #    return jsonify({
    #        'status': 'deleted_with_error',
    #        'completed': False,
    #        'message': check_result['error']
    #    }), 200

    return jsonify({
        'status': 'success',
        'completed': 'success',
        'mistakes': []
    }), 200


# ФОНОВЫЙ ПОТОК ДЛЯ ОЧИСТКИ


def cleanup_loop():
    while True:
        try:
            expired = get_expired_containers()
            print(f"get_expired_containers {expired}", flush = True)
            for container_name, username, task_id in expired:
                if (DEBUG):print(f"{container_name} DYING", flush = True)

                # Проверяем логи перед удалением
                if task_id==8: check_and_save_before_kill(container_name)
                if task_id==12:
                    delete_task_12(username)
                    continue;
                connection_id = get_container_connection_id(container_name)
                token = get_guac_token()
                if not token:
                    return jsonify({
                        'status': 'error',
                        'error':'Guacamole admin token fail'
                    }), 500
                if connection_id:
                    delete_guac_connection(connection_id, token)
                delete_guac_user(username, token)
                kill_container(container_name)

            if expired:
                if (DEBUG):print(f"Killed {len(expired)} expired containers", flush = True )
        except Exception as e:
            if (DEBUG): print(f"Cleanup error: {e}")
        time.sleep(30)

# API ЭНДПОИНТЫ

@app.route('/create-task', methods=['POST'])
def create_task():
    if DEBUG: print(f"GET RESPONSE FROM", flush=True)

    # проверка хэдера
    if True:
        incoming_token = request.headers.get("X-Rotator-Token")
        if not incoming_token or incoming_token != SKEY:
            return jsonify({"status": "error", "message": f"Unauthorized"}), 401
    
    # дата
    data = request.json
    if DEBUG: print(f"GET RESPONSE {data}", flush=True)
    username = data.get('task_uuid')
    task_id = data.get('task_id', 0)
    if not username or not task_id:
        return jsonify({'status': 'error', 'message': 'task_uuid and task_id is required'}), 400
    
    # проверка на существование, если есть, вернуть url
    row = container_exists(username, task_id)
    if row:
        if DEBUG: print(f"{row}", flush=True)
        return jsonify({
            'status': 'already_exists',
            'guac_url': row,
        }), 200
    

    res = jsonify()
    match task_id:
        case 8:res = create_task_8(username)
        case 12:res = create_task_12(username)
            
    return res

@app.route('/delete-task', methods=['DELETE'])
def delete_task():

    incoming_token = request.headers.get("X-Rotator-Token")
    if not incoming_token or incoming_token != SKEY:
        return jsonify({"status": "error", "message": f"Unauthorized"}, status=401)       
    data = request.json
    username = data.get('task_uuid')
    task_id = data.get('task_id', 0)

    if not username or not task_id:
        return jsonify({'status': 'error', 'message': 'task_uuid and task_id is required'}), 400
        
    res = jsonify()
    match task_id:
        case 8: res = delete_task_8(username)
        case 12: 
            res =  jsonify({
                        'status': 'success',
                         'completed': 'success',
                        'mistakes':  []
                        }), 200
    return res


if __name__ == '__main__':
    os.makedirs('/data', exist_ok=True)
    init_db()
    print("Текущая рабочая директория ", os.getcwd())
    print("Файлы в текущей директории ", os.listdir('.'))
    #gen()
    # поток для очистки контейнеров
    cleanup_thread = threading.Thread(target=cleanup_loop, daemon=True)
    cleanup_thread.start()
    print("Cleanup thread started")
    
    app.run(host='0.0.0.0', port=ORCESTRATOR_PORT, debug=DEBUG)