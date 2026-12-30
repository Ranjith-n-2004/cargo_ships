from django.urls import path
from .views import RefreshView, LoginView, LogoutView, ProfileView, PasswordView, RegisterView
urlpatterns=[path('refresh/',RefreshView.as_view()),path('login/',LoginView.as_view()),path('register/',RegisterView.as_view()),path('logout/',LogoutView.as_view()),path('profile/',ProfileView.as_view()),path('password/change/',PasswordView.as_view())]
