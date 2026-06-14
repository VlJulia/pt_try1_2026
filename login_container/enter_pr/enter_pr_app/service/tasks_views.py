import uuid
from enter_pr_app.utils import validate_uuid
from .session import session
import logging
logger = logging.getLogger('login-container')
import requests


def generate_tasks_tokens(send_uuid):
    user_uuid = send_uuid
    if  not validate_uuid(user_uuid):
        return None
    uuids ={'token':user_uuid}
    for i in range(12):
        uuids[i]= uuid.uuid4()
    url = 'http://core-container:8000/new_tasks_tokens/'
    try:
        response = session.post(url,data=uuids,verify=True,timeout=(1.5, 10))
        if (response.status_code == 201):
            uuids.pop('token', None)
            return uuids
        return None
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None


def generate_task_uuid(task_token, task_id, user_token):
    new_uuid = str(uuid.uuid4())
    if  not validate_uuid(task_token):
        return None
    data = {
        "token":user_token,
        "task_token":task_token,
        "task_id":task_id,
        "new_uuid":new_uuid
    }
    url = 'http://core-container:8000/new_task_token/'
    try:
        response = session.post(url,data=data,verify=True,timeout=(1.5, 10))
        if (response.status_code == 201):
            return new_uuid 
        return None
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None


def get_tasks_uuids(user_uuid):
    if  not validate_uuid(user_uuid):
        return None
    data = {'token':user_uuid}
    url = 'http://core-container:8000/get_tasks_tokens/'
    try:
        response = session.post(url,data=data,verify=True,timeout=(1.5, 10))
        if (response.status_code == 200):
            response_data = response.json()
            logging.warning(f'{response_data}')
            answer = {
                'tasks':response_data.get('result'),
                'username':response_data.get('username'),
                'user_lvl':response_data.get('user_lvl')
            }
            return answer
        return None
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None










