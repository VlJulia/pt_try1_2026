import uuid
from enter_pr_app.utils import validate_uuid
import requests
from .session import session
import logging
logger = logging.getLogger('login-container')


def new_user_uuid(username):
    token = uuid.uuid4()
    url = 'http://core-container:8000/new_token/'
    data = {'token':str(token), 'username':username}
    try:
        response = session.post(url,data=data,verify=True,timeout=(1.5, 5))
        if response.status_code == 201:
            return data
        return None
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None

def verificate_user_uuid(user_uuid):
    if  not validate_uuid(user_uuid):
        return None
    url = 'http://core-container:8000/verif_token/'
    data = {'token':user_uuid}
    try:
        response = session.post(url,data=data,verify=True,timeout=(1.5, 5))
        if (response.status_code == 202)or(response.status_code == 200):
            response_data = response.json()
            result = {'result':response_data.get('result')}
            return result
        return None
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None


def get_user_name(user_uuid):
    if  not validate_uuid(user_uuid):
        return None
    url = 'http://core-container:8000/get_user_name/'
    data = {'token':user_uuid}
    try:
        response = session.post(url,data=data,verify=True,timeout=(1.5, 5))
        if response.status_code == 200:
            response_data = response.json()
            result = {'result':response_data.get('user_name')}
            return result
        return None
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None
    

def level_up_service(answer, user_uuid):
    if  not validate_uuid(user_uuid):
        return None
    url = 'http://core-container:8000/level_up/'
    data = {'token':user_uuid,'answer':answer}
    try:
        response = session.post(url,data=data,verify=True,timeout=(1.5, 10))
        if response.status_code == 200:
            response_data = response.json()
            result = {'result':response_data.get('result')}
            return result
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None


def get_user_level(user_uuid):
    if not validate_uuid(user_uuid):
        return None
    url = 'http://core-container:8000/get_user_level/'
    data = {'token':user_uuid}
    try:
        response = session.post(url,data=data,verify=True,timeout=(1.5, 10))
        if response.status_code == 200:
            response_data = response.json()
            result = {'result': response_data.get('user_level')}
            return result
        return None
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None
    

def get_leaderboard(user_uuid):
    if user_uuid == None:
        user_uuid = 'anonim'
    url = 'http://core-container:8000/get_leaderboard/'
    data = {'token':user_uuid}
    try:
        response = session.get(url,data=data,verify=True,timeout=(1.5, 10))
        if response.status_code == 200:
            response_data = response.json()
            result = response_data.get('result')
            return result
        return None
    except requests.exceptions.Timeout:
        logger.error("Core container timeout! DB or service is overloaded.")
        return None 
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error: {e}")
        return None