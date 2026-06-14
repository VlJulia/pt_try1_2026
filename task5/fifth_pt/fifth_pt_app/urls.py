from django.urls import path
from . import views

urlpatterns = [
    path('get_file/', views.get_file, name='get_file'),
    path('send_document/', views.send_document, name='send_document'),
    path('document_categories/', views.get_document_categories, name='document_categories'),
    path('', views.home, name='home'),
]
