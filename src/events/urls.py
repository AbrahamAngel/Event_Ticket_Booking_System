from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView

from . import views

urlpatterns = [
    path('auth/register', views.register_view, name='register'),
    path('auth/login', TokenObtainPairView.as_view(), name='login'),
]