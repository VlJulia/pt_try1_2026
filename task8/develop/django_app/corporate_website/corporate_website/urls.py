from django.urls import path, include


urlpatterns = [
    path('', include('frontend.urls')),
    path('api/data_service/', include('data_service.urls'))
]
