from django.contrib import admin
from django.urls import path
from django.urls import include

from . import front_view

urlpatterns = [
    path("", front_view.index, name="index"),
    path("register", front_view.register, name="register"),
    path("account/", front_view.account, name="account"),
    path("refresh_token/", front_view.refresh_token, name="refresh_token"),
    path("redirect_to_task", front_view.redirect_to_task, name="redirect_to_task"),
    path("user_lvl_up", front_view.level_up, name = "user_lvl_up"),
    path('leaderboard/', front_view.leaderboard, name='leaderboard'),
    path('create_task_8/', front_view.create_task_8, name='create_task_8'),
    path('delete_task_8/', front_view.delete_task_8, name='delete_task_8'),
    path('block2/', front_view.second, name='second_page'),
    path('update_itr_endpoint/', front_view.update_itr_endpoint, name='update_itr_endpoint'),
    path('create_task_9/', front_view.create_task_9, name='create_task_9'),
    path('delete_task_9/', front_view.delete_task_9, name='delete_task_9'),
    path('game/',front_view.game,name="game")
]
