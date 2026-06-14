from django.contrib import messages as django_messages

from django.shortcuts import render, redirect
from django.urls import reverse
from django.conf import settings
from django.core.cache import cache
from .utils import log_hash_token
from .service.tasks_views import generate_tasks_tokens, get_tasks_uuids, generate_task_uuid
from .service.user_views import verificate_user_uuid, get_user_name, new_user_uuid, level_up_service, get_user_level, get_leaderboard
from django.http import HttpResponseRedirect, JsonResponse
import logging
import requests
import os
logger = logging.getLogger('login-container')
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from enter_pr_config.settings import SECRET_KEY as skey
TASK8_TIME_LIMIT = os.getenv('TASK8_TIME_LIMIT', 15) 

from datetime import datetime, timedelta

DEFAULT_ITERATIONS = {
    "light":os.environ.get("LIGHT_PT_ITERATION"),
    "second": os.environ.get("SECOND_PT_ITERATION"),
    "eight": os.environ.get("EIGHT_PT_ITERATION")
}


def index(request):
    if request.POST:
        logger.info("Login attempt received")
        token = request.POST.get("send_uuid")
        result = verificate_user_uuid(token)
        if result:
            if request.session.get("uuid") and request.session.get("uuid") == token:
                return redirect("account")
            tasks_data = get_tasks_uuids(token)
            if tasks_data:
                request.session["user_uuid"] = token
                request.session["uuid"] = tasks_data['tasks']
                request.session['name'] = tasks_data['username']
                request.session['user_level'] = tasks_data['user_lvl']
                logger.info(f"User logged in with token-hash: {log_hash_token(token)}")
                if tasks_data['user_lvl'] == 0:
                    return redirect("game")
                return redirect("account")
            else:
                logger.warning(f"Failed to retrieve tasks for token-hash: {log_hash_token(token)}")
        else:
            logger.warning(f"Invalid token attempt from IP={request.META.get('REMOTE_ADDR')}")

    return render(request, "index.html")


def account(request):
    user_uuid = request.session.get('user_uuid')
    if user_uuid is None:
        return render(request, "index.html")
    result = verificate_user_uuid(user_uuid)
    if result:
        start_time_8= request.session.get("button_start_time_8")
        start_time_9= request.session.get("button_start_time_9")
        context = {
            "tasks": request.session.get("uuid"),
            "name": request.session.get("name"),
            "user_level": request.session.get("user_level", 0),
            "task_time_limit_minutes": TASK8_TIME_LIMIT,
            "start_task_time_8": request.session.get("button_start_time_8"),
            "start_task_time_9": request.session.get("button_start_time_9"),
        }

        if start_time_8 is not None:
            start_time_8 = datetime.fromisoformat(start_time_8)
            if start_time_8 + timedelta(minutes=TASK8_TIME_LIMIT)< timezone.now():
                return redirect("delete_task_8")

        if start_time_9 is not None:
            start_time_9 = datetime.fromisoformat(start_time_9)
            if start_time_9 + timedelta(minutes=TASK8_TIME_LIMIT)< timezone.now():
                return redirect("delete_task_8")
            

        if request.session.pop('modal1', None) == True:
            context["modal1"]=True
        
        if request.session.pop('modal2', None) == True:
            context["modal2"]=True

        if request.session.pop('modal3', None) == True:
            context["modal3"]=True

        if request.session.pop('modal4', None) == True:
            context["modal4"]=True

        if request.session.pop('modal5', None) == True:
            context["modal5"]=True
        return render(request, "account.html", context)
        
    return redirect('index')


def register(request):
    context = {'is_registered': False}
    if request.POST:
        logger.info("Registration attempt received")
        username = request.POST.get("username")
        response_data = new_user_uuid(username)
        if response_data:
            user_uuid = response_data.get("token")
            generate_tasks_tokens(user_uuid)
            context = {"token": user_uuid,'is_registered': True}
            logger.info(f"New user registered with username: {username} and token-hash: {log_hash_token(user_uuid)}")
        else:
            logger.error(f"Failed to create new user with username: {username}")
    return render(request, "register.html", context)


def refresh_token(request):
    user_uuid = request.session.get("user_uuid")
    if not user_uuid:
        return redirect("index")
    
    tasks = request.session.get("uuid")
    if request.POST:
        try:
            id_task_raw = request.POST.get("id_task")
            if not id_task_raw:
                return JsonResponse({"error": "Missing id_task"}, status=400)
            task_id = int(id_task_raw)
        except (ValueError, TypeError):
            return JsonResponse({"error": "Invalid id_task"}, status=400)
        
        task_token = request.POST.get("task_token")
        task_data = generate_task_uuid(task_token, task_id, user_uuid)
        
        if task_data:
            task = next((t for t in tasks if t["id_task"] == task_id), None)
            if task:
                task["task_uuid"] = task_data
                logger.info(f"Task {task_id} token refreshed for user {log_hash_token(request.session.get('user_uuid'))}")
                request.session["uuid"] = tasks
                request.session.modified = True 
            return redirect("account")
        else:
            logger.error(f"Failed to refresh token for task {task_id} with token-hash: {log_hash_token(task_token)}")
    return redirect("index")


def redirect_to_task(request):
    user_uuid = request.session.get("user_uuid")
    if not user_uuid:
        return redirect("index")
    
    context = {}
    if request.method == "POST":
        try:
            task_id_raw = request.POST.get("id_task")
            if not task_id_raw:
                return redirect("account")
            task_id = int(task_id_raw)
        except (ValueError, TypeError):
            return redirect("account")
        
        tasks_list = request.session.get("uuid", [])
        current_task = next((item for item in tasks_list if item.get("id_task") == task_id), None)
        if not current_task:
            logger.error(f"Task with id {task_id} not found in session for user {log_hash_token(request.session.get('user_uuid'))}")
            return redirect("account")
        data = {
            "token": current_task.get("task_uuid"),
            "task_id": task_id,
            "user_uuid": request.session.get("user_uuid")
        }
        url = 'http://core-container:8000/verificate_url_uuid/'
        res = requests.post(url,data=data,verify=True,timeout=(1.5, 10))
        if res.status_code != 202:
            logger.error(f"Failed to verify task UUID for task {task_id} with response code {res.status_code}")
            return redirect("account")
        response_data = res.json()

        task_cookie=""
        if task_id == 0:
            task_cookie="light"
            response = HttpResponseRedirect("/block1/")
        elif task_id == 1:
            task_cookie="second"
            response = HttpResponseRedirect("/block2/")
        elif task_id == 2:
            task_cookie="light"
            response = HttpResponseRedirect("/block3/")
        elif task_id == 3:
            task_cookie="eight"
            guac_url = request.session.get("guac_url")
            return redirect(guac_url) if guac_url else redirect("account")
        else:
            return redirect("account")
        iteration_cookie=""
        try:
            iteration_cookie=cache.get(task_cookie)
            if iteration_cookie==None:iteration_cookie=DEFAULT_ITERATIONS.get(task_cookie)
        except:
            iteration_cookie=DEFAULT_ITERATIONS.get(task_cookie)
            

        response.set_cookie(
            key=task_cookie,
            value=iteration_cookie,
            httponly=True,
            samesite='Lax'
        )


        response.set_cookie(
            key="task_id",
            value=str(task_id),
            httponly=True,
            samesite='Lax'
        )
   
        response.set_cookie(
            key="access_token",
            value=response_data.get("access_token"), 
            httponly=True,
            samesite='Lax'
        )

        response.set_cookie(
            key="refresh_token",
            value=response_data.get("refresh_token"), 
            httponly=True,
            samesite='Lax'
        )
        return response

    context["tasks"] = request.session.get("uuid")
    return render(request, "account.html", context)



def level_up(request):
    user_uuid = request.session.get("user_uuid")
    if not user_uuid:
        return redirect("index")
    
    if request.method != "POST":
        from django.http import HttpResponseNotFound
        return HttpResponseNotFound()
    
    answer = request.POST.get("answer")
    logger.info(f"Attempting level up for user: {log_hash_token(user_uuid)}")
    level_up_service(answer, user_uuid)
    tasks_data = get_tasks_uuids(user_uuid)
    if tasks_data:
        request.session["uuid"] = tasks_data['tasks']
        logger.info(f"Tasks updated after level up for user: {log_hash_token(user_uuid)}")
    else:
        logger.warning(f"Failed to retrieve tasks after level up for user: {log_hash_token(user_uuid)}")
    user_level_data = get_user_level(user_uuid)

    # Добавлене 1 модального окна
    if request.session["user_level"] == 0 and user_level_data.get("result") == 1:
        request.session["modal1"]=True

    if request.session["user_level"] == 1 and user_level_data.get("result") == 2:
        request.session["modal2"]=True

    if request.session["user_level"] == 2 and user_level_data.get("result") == 3:
        request.session["modal3"]=True

    if request.session["user_level"] == 3 and user_level_data.get("result") == 4:
        request.session["modal4"]=True

    if request.session["user_level"] == 4 and user_level_data.get("result") == 5:
        request.session["modal5"]=True

    if user_level_data:
        request.session["user_level"] = user_level_data.get("result")
        logger.info(f"User level updated after level up for user: {log_hash_token(user_uuid)}")
    else:
        logger.warning(f"Failed to retrieve user level after level up for user: {log_hash_token(user_uuid)}")
    return redirect("account")


def second(request):
    user_uuid = request.session.get('user_uuid')
    if not user_uuid:
        return redirect('index')
    
    user_level = request.session.get('user_level', 0)
    if user_level < 1:
        return redirect('account')
    context = {
        "TASK1_ANSWER": os.getenv('TASK1_ANSWER', 'ошибочка вышла')
    }
    return render(request, "second.html", context)


def create_task_8(request):
    user_level = request.session.get('user_level', 1)
    if user_level < 2:
        return redirect('account')
    
    if request.method == 'POST':
        # Находим UUID для задания 8
        tasks = request.session.get("uuid", [])
        task_uuid = None
        for task in tasks:
            if task.get('id_task') == 3:
                task_uuid = task.get('task_uuid')
                break
        if not task_uuid:
            print("No UUID for task 8", flush=True)
            return redirect('account')
        orchestrator_url = os.environ.get('ORCHESTRATOR_URL', 'http://orchestrator:9999')
        headers = {
            "X-Rotator-Token": skey
        }   
        try:
            response = requests.post(
                f'{orchestrator_url}/create-task',
                json={'task_uuid': task_uuid, 'task_id': 8},
                timeout=30,
                headers=headers
            ) 
            print(f"GET REQUEST", flush=True)
            print(f"response={response}", flush=True)
            
            if response.status_code == 200:
                data = response.json()
                request.session["guac_url"] = data.get('guac_url')
                request.session["button_start_time_8"] = timezone.now().isoformat()
                return redirect(data.get('guac_url', reverse('account')))
            else:
                return redirect(reverse('account'))
                
        except requests.exceptions.RequestException as e:
            print(f"requests={e}", flush=True)
            return redirect(reverse('account'))

    return redirect(reverse('account'))


def leaderboard(request):
    context = {'players': []}
    leaderboard = cache.get("leaderboard")
    if leaderboard is  None:
        user_uuid = request.session.get("user_uuid")
        leaderboard = get_leaderboard(user_uuid)
        cache.set("leaderboard", leaderboard, timeout=300)    
    context['players']= leaderboard
    return render(request, "leaderboard.html", context=context)


def get_current_itr(task_name):
    """Безопасно читает итерацию из кэша памяти, либо берет дефолт v1"""
    cached_value = cache.get(f"itr_{task_name}")
    if cached_value is not None:
        return str(cached_value)
    return DEFAULT_ITERATIONS.get(task_name, "1")


@csrf_exempt
def update_itr_endpoint(request):
    if request.method == "POST":
        # Проверяем секретный токен ротатора
        incoming_token = request.headers.get("X-Rotator-Token")
        if not incoming_token or incoming_token != settings.SECRET_KEY:
            return JsonResponse({"status": "error", "message": f"Unauthorized {settings.SECRET_KEY}"}, status=401)
        
        task = request.POST.get("task")
        value = request.POST.get("value")
        print(cache)
        if task in DEFAULT_ITERATIONS and value:
            # Записываем в кэш, доступный всем процессам Gunicorn
            cache.set(f"{task}", str(value), timeout=None)
            print(cache)
            return JsonResponse({"status": "success", "task": task, "new_value": value})
            
    return JsonResponse({"status": "error", "message": "Invalid data"}, status=400)



def delete_task_8(request):
    user_level = request.session.get('user_level', 1)
    if user_level < 2:
        return redirect('account')
    
    orchestrator_url = os.environ.get('ORCHESTRATOR_URL', 'http://orchestrator:9999')


    tasks = request.session.get("uuid", [])
    task_uuid = None
    for task in tasks:
        if task.get('id_task') == 3:
            task_uuid = task.get('task_uuid')
            break

    headers = {
            'X-Rotator-Token': settings.SECRET_KEY,
            'Content-Type': 'application/json'
        }
        
    response = requests.delete(
        f'{orchestrator_url}/delete-task',
        json={'task_uuid': task_uuid, 'task_id': 8},
        headers=headers,
        timeout=30
    ) 
    if response.status_code == 200:
            result = response.json()
            is_completed = result.get('completed', False)
            mistakes = result.get('mistakes', [])
            
            if is_completed:
                logger.info("Task 8 completed successfully!")
                answer = os.getenv('TASK3_ANSWER_OLD', 'ошибочка вышла')
                user_uuid = request.session.get("user_uuid")
                level_up_service(answer, user_uuid)
                django_messages.success(request, f"Задание засчитано. Ошибки: {', '.join(mistakes)}")
            else:
                logger.info(f"Task 8 failed. Mistakes: {mistakes}")
                if not mistakes:
                    django_messages.error(request, f"Задание не засчитано.")
                else:
                    django_messages.error(request, f"Задание не засчитано. Ошибки: {', '.join(mistakes)}")
            
            if "button_start_time_8" in request.session:
                del request.session["button_start_time_8"]
                request.session.modified = True 

            request.method = "POST"
            answer_value = os.getenv("TASK3_ANSWER_OLD", "ошибочка вышла")
            request.POST = request.POST.copy()
            request.POST["answer"] = answer_value

            return level_up(request)
            
    elif response.status_code == 401:
        return render(request, 'error.html', {'message': 'Orchestrator unauthorized'})
    else:
        return render(request, 'error.html', {'message': 'Orchestrator error'})


   



        
def create_task_9(request):
    user_level = request.session.get('user_level', 1)
    if user_level < 2:
        return redirect('account')
    
    if request.method == 'POST':
        tasks = request.session.get("uuid", [])
        task_uuid = None
        for task in tasks:
            if task.get('id_task') == 4:
                task_uuid = task.get('task_uuid')
                break
        
        if not task_uuid:
            print("No UUID for task 9", flush=True)
            return redirect('account')
        
        orchestrator_url = os.environ.get('ORCHESTRATOR_URL', 'http://orchestrator:9999')
        headers = {
            "X-Rotator-Token": skey
        }
        
        try:
            response = requests.post(
                f'{orchestrator_url}/create-task',
                json={'task_uuid': task_uuid, 'task_id': 12,'task_time': '30'},
                timeout=30,
                headers=headers
            ) 
            print(f"GET REQUEST", flush=True)
            print(f"response={response}", flush=True)
            
            if response.status_code == 200:
                data = response.json()
                request.session["guac_url"] = data.get('guac_url')
                request.session["button_start_time_9"] = timezone.now().isoformat()
                return redirect(data.get('guac_url', reverse('account')))
            else:
                return redirect(reverse('account'))
                
        except requests.exceptions.RequestException as e:
            print(f"requests={e}", flush=True)
            return redirect(reverse('account'))

    return redirect(reverse('account'))


def delete_task_9(request):

    user_level = request.session.get('user_level', 1)
    if user_level < 2:
        return redirect('account')
    
    orchestrator_url = os.environ.get('ORCHESTRATOR_URL', 'http://orchestrator:9999')


    tasks = request.session.get("uuid", [])
    task_uuid = None
    for task in tasks:
        if task.get('id_task') == 4:
            task_uuid = task.get('task_uuid')
            break

    headers = {
            'X-Rotator-Token': settings.SECRET_KEY,
            'Content-Type': 'application/json'
        }
        
    response = requests.delete(
        f'{orchestrator_url}/delete-task',
        json={'task_uuid': task_uuid, 'task_id': 12},
        headers=headers,
        timeout=30
    ) 
    if response.status_code == 200:
            result = response.json()
            is_completed = result.get('completed', False)
            mistakes = result.get('mistakes', [])
            
            if is_completed:
                logger.info("Task 9 completed successfully!")
                django_messages.success(request, f"Задание засчитано. Ошибки: {', '.join(mistakes)}")
            else:
                logger.info(f"Task 9 failed. Mistakes: {mistakes}")
                if not mistakes:
                    django_messages.error(request, f"Задание не засчитано.")
                else:
                    django_messages.error(request, f"Задание не засчитано. Ошибки: {', '.join(mistakes)}")
            
            if "button_start_time_9" in request.session:
                del request.session["button_start_time_9"]

            request.session.modified = True 

            return redirect('account')
            
    elif response.status_code == 401:
        return render(request, 'error.html', {'message': 'Orchestrator unauthorized'})
    else:
        return render(request, 'error.html', {'message': 'Orchestrator error'})


def game(request):
    return render(request,"game.html")