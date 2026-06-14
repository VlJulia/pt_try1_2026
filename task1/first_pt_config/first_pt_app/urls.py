from django.urls import path
from . import front_views


urlpatterns = [
   path("block1/", front_views.task1, name="task1"),
   path("block1/download/", front_views.download_task_file, name="download_task_file"),
   path("block1/download_zip/", front_views.download_zip_file, name="download_zip_file"),
]
