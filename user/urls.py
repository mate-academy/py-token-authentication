from django.urls import path, include
from rest_framework import routers

from user.views import LoginUserView, MeUserView, RegisterUserView


urlpatterns = [
    path("register/", RegisterUserView.as_view(), name="create"),
    path("login/", LoginUserView.as_view(), name="login"),
    path("me/", MeUserView.as_view(), name="manage")
]

app_name = "user"
