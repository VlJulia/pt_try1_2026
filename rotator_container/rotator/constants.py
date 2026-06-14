import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "containers.db")
DEF_PATH = "./docker-compose/"
CURRENT_ENV_PATH = DEF_PATH + ".env"

TASK_SERVICES = {
    "second": {
        "containers": {
            "second-pt-container": {"port": "SECOND_PT_WRP_PORT", "location":"/task2/2/"},
            "second-bd-mysql": {"port": ""},
            "etherpad-db": {"port": ""},
            "etherpad-app": {"port": "SECOND_PT_ETH_PORT","location":"/task2/1/"},
        },
        "active_time": 60*1,
        "life_time": 60*2,
        "file": DEF_PATH + "docker-compose.second.yaml",
        "iteration": "SECOND_PT_ITERATION",
        "answer": [{"name":"TASK2_SECRET_CODE", "ogr":["int"]},
                    {"name":"TASK2_ANSWER"}],
    },
    "auth": {
        "containers": {
            "core-container": {"port": ""},
            "login-container": {"port": "LOGIN_PT_PORT"},
            "core-redis": {"port": ""},
            "core-worker": {"port": ""},
            "core-beat": {"port": ""},
            "core-db": {"port": ""},
        },
        "active_time": 28800,
        "life_time": 57600,
        "file": DEF_PATH + "docker-compose.auth.yaml",
        "iteration": "",
    },
    "light": {
        "containers": {
            "file-generator": {"port": ""},
            "first-pt-container": {"port": "FIRST_PT_PORT"},
            "fifth-pt-container": {"port": "FIFTH_PT_PORT"}
        },
        "active_time": 60*1,
        "life_time": 60*2,
        "file": DEF_PATH + "docker-compose.light_tasks.yaml",
        "iteration": "LIGHT_PT_ITERATION",
        "answer": [{"name":"ZIP_PASSWORD"}],
    },
    "nginx": {
        "containers": {
            "nginx-container": {"port": ""},
            "promtail": {"port": ""},
            "nginx-exporter": {"port": ""},
            "prometheus": {"port": ""},
            "loki": {"port": ""},
            "grafana": {"port": ""}
        },
        "active_time": 28800,
        "life_time": 57600,
        "file": DEF_PATH + "docker-compose.nginx.yaml",
        "iteration": "",
    },
    "eight": {
        "containers": {
            "task_8": {"port": "", "location":""},
        },
        "active_time": 60*10,
        "life_time": 60*15,
        "file": DEF_PATH + "docker-compose.eight.yaml",
        "iteration": "",
        "answer": [],
    },
}

