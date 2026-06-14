import os
import sqlite3
import subprocess
import time
import threading
from datetime import datetime
from task_manager import TaskManager
from constants import TASK_SERVICES, DB_PATH
import urllib.request
import urllib.parse

class Rotator:
    def __init__(self):
        self.task_manager = TaskManager()
        self.db_lock = threading.Lock()
        self.init_db()
        self.load_initial_state()
        self.print_table()
        self.secret_key = self.task_manager.env.get("SECRET_KEY_LOGIN")

    def init_db(self):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS containers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    iteration INTEGER NOT NULL,
                    port INTEGER,
                    status TEXT NOT NULL,
                    created_at TIMESTAMP,
                    task TEXT NOT NULL
                )
            """)
            conn.commit()
            conn.close()
        print("database created")

    def load_initial_state(self):
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            conn.execute("DELETE FROM containers")
            conn.commit()
            conn.close()

        env = self.task_manager.env
        result = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"], capture_output=True, text=True)
        existing = {n for n in result.stdout.strip().split('\n') if n}

        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            for task, task_data in TASK_SERVICES.items():
                for base_name, config in task_data["containers"].items():
                    pattern = f"{base_name}-v"
                    for name in existing:
                        if name.startswith(pattern):
                            try:
                                iteration = int(name.split("-v")[-1])
                            except:
                                iteration = 1
                            port_var = config.get("port")
                            port = int(env.get(port_var, 0)) if port_var else 0
                            conn.execute("""
                                INSERT INTO containers (name, iteration, port, status, created_at, task)
                                VALUES (?, ?, ?, ?, ?, ?)
                            """, (name, iteration, port, "active", datetime.now(), task))
            conn.commit()
            conn.close()
        print("initial state loaded")

    def print_table(self):
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            cur = conn.execute("SELECT name, iteration, status, created_at FROM containers ORDER BY iteration")
            rows = cur.fetchall()
            conn.close()
        print("\n" + "-" * 80)
        for row in rows:
            print(f"   {row[0]} | iter:{row[1]} | {row[2]} | created:{str(row[3])[:19]}")
        print("-" * 80 + "\n")

    def add_new_generation(self, task, iteration, containers_data):
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            now = datetime.now()
            for name, config in containers_data.items():
                full_name = f"{name}-v{iteration}"
                port_var = config.get("port")
                # port = int(env.get(port_var, 0)) if port_var else 0
                conn.execute("""
                    INSERT INTO containers (name, iteration, port, status, created_at, task)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (full_name, iteration, 0, "active", now, task))
            conn.commit()
            conn.close()
        self.print_table()

    def mark_as_draining(self, tasks):
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            for task, iteration in tasks:
                conn.execute("""
                    UPDATE containers SET status = 'draining' 
                    WHERE task = ? AND iteration = ? AND status = 'active'
                """, (task, iteration))
            conn.commit()
            conn.close()
        for task, iteration in tasks:
            print(f"{task} iteration {iteration} -> draining")

    def delete_terminated(self, tasks):
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            for task, iteration in tasks:
                conn.execute("DELETE FROM containers WHERE task = ? AND iteration = ?", (task, iteration))
            conn.commit()
            conn.close()
        for task, iteration in tasks:
            print(f"{task} iteration {iteration} killed")

    def check_active(self):
        # 1 работа с активными контейнерами
        active_containers=[]
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            cur = conn.execute("""
                SELECT name, task, iteration, created_at FROM containers 
                WHERE status = 'active'
            """)
            active_containers = cur.fetchall()  # (name, task, iteration, created_at)
            conn.close()

        now = datetime.now()
        to_drain = set()
        for name, task, iteration, created_at_str in active_containers:
            created_at = datetime.fromisoformat(created_at_str)
            age = (now - created_at).total_seconds()
            active_time = TASK_SERVICES[task]["active_time"]
            if age >= active_time:
                to_drain.add((task, iteration))
            print(f"{name} age = {age:.0f}s, active_time = {active_time}")

        # делаем draining кого надо
        self.mark_as_draining(list(to_drain))

        # всем новопомеченным drained делаем новое поколение
        for task, iteration in to_drain:
            print(f"\ncreating new generation for {task}")
            if task == "second":
                new_iter = self.task_manager.update_second_task()
                self.add_new_generation(task, new_iter, TASK_SERVICES[task]["containers"])
                self.notify_django("second", new_iter)
            if task == "light":
                new_iter = self.task_manager.update_light_task()
                self.add_new_generation(task, new_iter, TASK_SERVICES[task]["containers"])
                self.notify_django("light", new_iter)
            
        return len(to_drain)>0

    def check_draining(self):
        # 2 работа с draining контейнерами
        draining=[]
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            cur = conn.execute("""
                SELECT name, task, iteration, created_at FROM containers 
                WHERE status = 'draining'
            """)
            draining = cur.fetchall()
            conn.close()

        now = datetime.now()
        target=set()
        for name, task, iteration, created_at_str in draining:
            created_at = datetime.fromisoformat(created_at_str)
            age = (now - created_at).total_seconds()
            life_time = TASK_SERVICES[task]["life_time"]
            if age >= life_time:
                target.add((task, iteration))
            print(f"{task} v{iteration} age = {age}, lifeime = {life_time}")

        self.delete_terminated(target)
        self.task_manager.kill_containers(target)
        return len(target)>0

    def process_all_tasks(self):
        if self.check_active(): self.print_table()
        if self.check_draining(): self.print_table()

    def delete_terminated_by_name(self, name):
        with self.db_lock:
            conn = sqlite3.connect(DB_PATH, timeout=30)
            conn.execute("DELETE FROM containers WHERE name = ?", (name,))
            conn.commit()
            conn.close()
        print(f"{name} deleted")

    def notify_django(self, task, iteration):
        """Отправляет уведомление в login-container о новой итерации задания"""

        login_port = self.task_manager.env.get("LOGIN_PT_PORT", "8000")
        url = f"http://localhost:{login_port}/update_itr_endpoint/"

        # Готовим данные формы
        data = urllib.parse.urlencode({"task": task, "value": str(iteration)}).encode("utf-8")
        headers = {
            "X-Rotator-Token": self.secret_key,
            "Content-Type": "application/x-www-form-urlencoded"
        }
        print(1)
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        print(2)
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                if response.status == 200:
                    print(f"[+] Django успешно уведомлен: {task} теперь v{iteration}")
                else:
                    print(f"[-] Django вернул код {response.status} при обновлении {task}")
        except Exception as e:
            print(f"[-] Не удалось уведомить Django для {task}: {e}  {self.secret_key}\n\n\n")

    def run(self):
        print("START")
        print("=" * 50)

        while True:
            try:
                self.process_all_tasks()
            except Exception as e:
                print(f"error: {e}")
            time.sleep(60)




if __name__ == "__main__":
    s = Rotator()
    s.run()