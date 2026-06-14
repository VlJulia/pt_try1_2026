import os
import secrets
import socket
import string
import subprocess
import random
from datetime import datetime
from constants import TASK_SERVICES, CURRENT_ENV_PATH

safe_symbols = string.ascii_letters + string.digits + "-_."

class TaskManager:
    def __init__(self, env_path=CURRENT_ENV_PATH, project_name="pentest-b-f"):
        self.env_path = env_path
        self.project_name = project_name
        self.env = self.load_env()

    def load_env(self):
        env = {}
        if not os.path.exists(self.env_path):
            return env
        with open(self.env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    key, val = line.split('=', 1)
                    env[key] = val
        return env

    def is_port_free(self, port):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('0.0.0.0', port))
                return True
        except socket.error:
            return False

    def get_free_port(self, start_port=8020, end_port=8100, count=1):
        free_ports = []
        for port in range(start_port, end_port):
            if self.is_port_free(port):
                free_ports.append(port)
        if len(free_ports) >= count:
            return random.sample(free_ports, count)
        return None

    def redeploy(self, compose_file, iteration):
        if not os.path.exists(compose_file):
            print(f"compose file not found {compose_file}")
            return False
        print(f"redeploying")
        print(f"ITERATION {iteration}")
        subprocess.run(["docker-compose", "-f", compose_file, "-p", f"{self.project_name}-v{iteration}", "down"], capture_output=True)
        result = subprocess.run(["docker-compose", "-f", compose_file, "-p", f"{self.project_name}-v{iteration}", "up", "-d"], capture_output=True, text=True)
        # print(result)
        if result.returncode != 0:
            print(f"!!!!!!!!redeploy failed {result.stderr}")
            return False
        print(f"redeploy successful")
        return True

    def save_env(self):
        if not os.path.exists(self.env_path):
            return
        with open(self.env_path, 'r') as f:
            lines = f.readlines()
        new_lines = []
        for line in lines:
            if line.strip().startswith('#') or line.strip() == '':
                new_lines.append(line)
            else:
                key = line.strip().split('=')[0]
                if key in self.env:
                    new_lines.append(f"{key}={self.env[key]}\n")
                else:
                    new_lines.append(line)
        with open(self.env_path, 'w') as f:
            f.writelines(new_lines)

    def update_second_task(self):
        print("\nupdating SECOND task")
        task_data = TASK_SERVICES["second"]
        self.env = self.load_env()
        wrp_port_var = task_data["containers"]["second-pt-container"]["port"]
        eth_port_var = task_data["containers"]["etherpad-app"]["port"]
        ports = self.get_free_port(8020, 8100, count=2)

        # ports
        if ports:
            self.env[wrp_port_var] =  str(ports[0]) # баги нет
            self.env[eth_port_var] = str(ports[1])
            print(f"   {wrp_port_var}: {ports[0]}")
            print(f"   {eth_port_var}: {ports[1]}")
        
        # ans
        for ans in task_data["answer"]:
            name = ans["name"]
            if not name in self.env: continue;
            old_ans_env_name= f"{name}_OLD"
            old_ans_env = self.env[name]
            len_p = len(old_ans_env)
            r=""
            if "ogr" in ans and "int" in ans["ogr"]:
                tmp = 10**(len_p-1) 
                r =  str(random.randint(tmp, tmp*10-1))
            else:
                r = ''.join(secrets.choice(safe_symbols) for _ in range(len_p))    
            self.env[old_ans_env_name]=old_ans_env
            self.env[name]=r
            print(f"\n\n\n\n{old_ans_env_name}-{old_ans_env}\n{name}-{r} \n\n\n\n")

        # iter
        iteration_var = task_data.get("iteration")
        if iteration_var in self.env:
            old = int(self.env[iteration_var])
            self.env[iteration_var] = str(old + 1)
            print(f"   {iteration_var}: {old} → {old + 1}")


        self.save_env()
        self.redeploy(task_data["file"], old+1)
        # не актуально, если понадобиться, то надо переписать функцию nginx для таски 2 чтоб менять ip для задания 2
        return old + 1

    def update_light_task(self):
        print("\nupdating SECOND task")
        task_data = TASK_SERVICES["light"]
        self.env = self.load_env()
        port_1_var = task_data["containers"]["first-pt-container"]["port"]
        port_5_var = task_data["containers"]["fifth-pt-container"]["port"]
        ports = self.get_free_port(8100, 8200, count=2)
        if ports:
            self.env[port_1_var] = str(ports[0])
            self.env[port_5_var] = str(ports[1])
            print(f"   {port_1_var}: {ports[0]}")
            print(f"   {port_5_var}: {ports[1]}")


        for ans in task_data["answer"]:
            name = ans["name"]
            if not name in self.env: continue;
            old_ans_env_name= f"{name}_OLD"
            old_ans_env = self.env[name]
            len_p = len(old_ans_env)
            r=""
            if "ogr" in ans and "int" in ans["ogr"]:
                tmp = 10**(len_p-1) 
                r =  str(random.randint(tmp, tmp*10-1))
            else:
                r = ''.join(secrets.choice(safe_symbols) for _ in range(len_p))    
            self.env[old_ans_env_name]=old_ans_env
            self.env[name]=r
            print(f"\n\n\n\n{old_ans_env_name}-{old_ans_env}\n{name}-{r} \n\n\n\n")



        iteration_var = task_data.get("iteration")
        if iteration_var in self.env:
            old = int(self.env[iteration_var])
            self.env[iteration_var] = str(old + 1)
            print(f"   {iteration_var}: {old} → {old + 1}")
        self.save_env()
        #print("SDASDASDa")
        #r = subprocess.run(["docker", "exec", "file-generator-1", "python", "/tmp/script.py", "--count 5" ,"--iteration",  str(int(self.env[iteration_var])+1) ], capture_output=True)
        #print(f"SDASDASDa 2 {r}")
        self.redeploy(task_data["file"], old+1)
        for container in task_data["containers"]:
            self.update_nginx_backend(f"{container}-v{old}",f"{container}-v{old+1}", old, task="light")
        return  int(self.env[iteration_var])


    def kill_containers(self, target):
        for task, iteration in target:
            print(f"\nkilling iteration {iteration} - {task}")
            containers = TASK_SERVICES[task]["containers"]
            for name in containers:
                full_name = f"{name}-v{iteration}"
                print (f" KILLING {full_name}")
                check = subprocess.run(["docker", "inspect", full_name], capture_output=True)
                #print(f" CHECK1 {check} ")
                if check.returncode == 0:
                    с = subprocess.run(["docker", "stop", full_name], capture_output=True)
                    c = subprocess.run(["docker", "rm", "-v", full_name], capture_output=True)
                    #print(f" CHECK2 {c} ")
        return True
    
    def update_nginx_backend(self, old_container, new_container, old_iter, task):
        """
        заменяет имена контейнеров и проверяемую куку в nginx.conf по маркерам таски
        """
        print(f"\n[+] Updating nginx rules: {old_container} -> {new_container}")
        
        config_file = "/etc/nginx/nginx.conf"
        task_name=""
        if (task in TASK_SERVICES.keys): task_name = task
        else:
            print(f"Не удалось определить тэг задачи: {task}")
            return

        # формируем имена маркеров для sed строго капсом
        marker_current = f"CURRENT_{task_name.upper()}_MARKER"
        marker_cookie  = f"OLD_{task_name.upper()}_COOKIE_MARKER"
        marker_old     = f"OLD_{task_name.upper()}_PORT_MARKER"

        # меняем имя актуального контейнера (заменяет строку CURRENT_..._MARKER)
        sed_current = f"sed -i '/#{marker_current}/s/\"[^\"]*\"/\"{new_container}\"/' {config_file}"
        
        # меняем номер старой куки в блоке if (заменяет строку OLD_..._COOKIE_MARKER)
        sed_cookie = f"sed -i '/#{marker_cookie}/s/\"[^\"]*\"/\"{old_iter}\"/' {config_file}"
        
        # меняем имя старого контейнера (заменяет строку OLD_..._PORT_MARKER)
        sed_old = f"sed -i '/#{marker_old}/s/\"[^\"]*\"/\"{old_container}\"/' {config_file}"

        # отправляем команды в контейнер nginx
        for cmd in [sed_current, sed_cookie, sed_old]:
            subprocess.run([
                "docker", "exec", "nginx-container",
                "sh", "-c", cmd
            ], capture_output=True)
        
        # перезапускаем конфигурацию nginx
        subprocess.run(["docker", "exec", "nginx-container", "nginx", "-s", "reload"], capture_output=True)
        print(f"[+] Nginx reloaded. Routing for '{task_name}' successfully updated.")



# не актуально, использовать если будем менять ip для задания 2
    def update_nginx_second_task_port(self, task_path, new_port):
        """обновить порт для редиректа второго задания по указанному пути"""
        print(f"\nupdating {task_path} redirect port -> {new_port}")
        
        config_file = "/etc/nginx/nginx.conf"
        adr = self.env.get("HK_NET_ADDRESS")
        
        # заменяем порт в строчке return 302 для конкретного location
        subprocess.run([
            "docker", "exec", "nginx-container",
            "sh", "-c", f"sed -i '/location {task_path} {{/,/}}/ s|return 302 http://{adr}:[0-9]\+/;|return 302 http://{adr}:{new_port}/;|' {config_file}"
        ], capture_output=True)
        
        # Graceful reload
        subprocess.run(["docker", "exec", "nginx-container", "nginx", "-s", "reload"], capture_output=True)
        print(f"nginx reloaded now port {new_port} for {task_path}")