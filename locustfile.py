from locust import HttpUser, task, between
import uuid
import hashlib
import time
import random

import requests



class LoadingTests(HttpUser):
    host = "http://nginx-container:80"
    wait_time = between(1, 2)

    def on_start(self):
        self.user_uuid = None
        self.tasks_tokens = []
        self.core_client = requests.Session() 
        token = uuid.uuid4()
        token_str = str(token)
        timestamp = str(int(time.time() * 1000000))[-5:]
        username = f"u_{hashlib.sha256(token_str.encode()).hexdigest()[:5]}_{timestamp}"

        try:
            response = self.core_client.post(
                "http://core-container:8000/new_token/",
                data={"token": token_str, "username": username},
            )
            if response.status_code == 201:
                self.user_uuid = token
            self.tasks_tokens = {str(i): str(uuid.uuid4()) for i in range(12)}
            payload = self.tasks_tokens.copy()
            payload["token"] = token_str
            
            response = self.core_client.post(
                "http://core-container:8000/new_tasks_tokens/",
                data=payload,
            )

        except Exception as e:
            print(f"Ошибка инициализации в on_start: {e}")

    

    @task
    def create_user(self):
        response = self.client.get('/register', name="GET: register page")
        csrftoken = None
        for cookie in self.client.cookies:
            if cookie.name == 'csrftoken':
                csrftoken = cookie.value
                break
        token = uuid.uuid4()
        token_str = str(token)
        timestamp = str(int(time.time() * 1000000))[-5:]
        username = f"u_{hashlib.sha256(token_str.encode()).hexdigest()[:5]}_{timestamp}"
        self.client.post(
            '/register',
            data={'username': username},
            name="Post: Register",
            headers={
                'X-CSRFToken': csrftoken
            }
        )

    @task
    def login(self):
        self.client.get('/',name="Get: main page")
        csrftoken = None
        for cookie in self.client.cookies:
            if cookie.name == 'csrftoken':
                csrftoken = cookie.value
                break
        self.client.post(
            '/',
            data={'send_uuid': str(self.user_uuid)},
            headers={'X-CSRFToken': csrftoken},
            name="Post: Login"
        )


    @task
    def get_leaderboard(self):
        self.client.get('/leaderboard/',name="Get: Leaderboard page")
    

    @task
    def refresh_tokens(self):
        session_exists = any(cookie.name == 'sessionid' for cookie in self.client.cookies)
        if not session_exists:
            return  

        with self.client.get('/account/', name="Get: Account page", catch_response=True) as response:
            if response.status_code != 200:
                return

        csrftoken = None
        for cookie in self.client.cookies:
            if cookie.name == 'csrftoken':
                csrftoken = cookie.value
                break

        if not self.tasks_tokens:
            return
            
        available_keys = list(self.tasks_tokens.keys())
        chosen_key = random.choice(available_keys)
        chosen_token = self.tasks_tokens[chosen_key]

        self.client.post(
            '/refresh_token/',
            data={
                "id_task": int(chosen_key),
                "task_token": str(chosen_token),
            },
            name="Post: Refresh token",
            headers={
                'X-CSRFToken': csrftoken,
            }
        )
        response = self.core_client.post(
            'http://core-container:8000/get_tasks_tokens/',
            data={"token": self.user_uuid}, 
        )
        if response.status_code == 200:
            data = response.json()
            self.tasks_tokens = {
                str(task['id_task']): task['task_uuid']
                for task in data.get('result', [])
                if 'id_task' in task and 'task_uuid' in task
            }



    
