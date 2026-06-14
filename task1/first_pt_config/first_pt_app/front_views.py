import logging

from django.shortcuts import render,redirect
import requests
from django.shortcuts import render, redirect
import requests
from django.http import FileResponse
import os
from dotenv import load_dotenv
from django.conf import settings
import os
from first_pt_app.utils import image_cypher
import random
from django.views.decorators.http import require_http_methods

load_dotenv()
logger = logging.getLogger('first-pt-container')
correct_ans=os.getenv('FIRST_ANSWER')


if not correct_ans:
    logger.critical("FIRST_ANSWER is not set in environment")

img_num = random.randint(1,5)



def task1(request):
    tutorial_steps = [
        "Добро пожаловать в задание 1!",
        "В этом задании вам нужно проанализировать предоставленный файл.",
        "Скачайте файл, изучите его содержимое и введите ответ в поле ниже.",
        "После завершения нажмите кнопку 'Отправить' для проверки решения.",
    ]
    context = {
        "task_title": "Задание 1: Анализ данных",
        "tutorial_steps": tutorial_steps,
        "file_name": "example_data.csv",
        "file_size": "15.2 KB",
    }
    return render(request, "task1.html", context)


def download_task_file(request):
    dir = os.path.join(settings.BASE_DIR,f'first_pt_app/static/images/img{str(img_num)}.png')
    dir_out = "/tmp/img_r5.png"
    try:
        image_cypher.generate_cropped(dir, dir_out, correct_ans)
        logger.info(f"Image generated from {dir} -> {dir_out}")
    except Exception as e:
        logger.error(f"Image generation failed: {e}")

    file_path = dir_out

    if not os.path.exists(file_path):
        logger.info(f"File {file_path} does not exist, creating a placeholder file.")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w") as f:
            f.write(
                """id,name,value,date
1,Project Alpha,1500,2024-01-15
2,Project Beta,2300,2024-01-16
3,Project Gamma,1800,2024-01-17
4,Project Delta,2100,2024-01-18
5,Project Epsilon,1900,2024-01-19"""
            )
    logger.info(f"Download png-file: IP={request.META.get('REMOTE_ADDR')}")
    return FileResponse(
        open(file_path, "rb"), as_attachment=True, filename="example_data.png"
    )

def download_zip_file(request):
    file_path = os.path.join(f'/app/dynamic_files/browser_activity.zip')
    logger.info(f"Download zip-file: IP={request.META.get('REMOTE_ADDR')}")
    return FileResponse(
        open(file_path, "rb"), as_attachment=True, filename="browser_activity.zip"
    )