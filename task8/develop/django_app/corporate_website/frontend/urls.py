from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    path('chat/', views.chat, name="chat"),
    path('dashboard/', views.dashboard, name="dashboard"),
    path('documents/', views.documents, name="documents"),
    path('', views.login_view, name="login"),
    path('tasks/', views.tasks, name="tasks"),
]
