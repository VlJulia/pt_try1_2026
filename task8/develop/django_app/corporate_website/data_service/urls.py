from django.urls import path
from . import views

urlpatterns = [
    path('v1/get_documents/', views.GetDocuments.as_view(), name="get_documents"),
    path('v1/download_document/<int:id>/', views.DowloadDocument.as_view(), name="download_document"),
]
