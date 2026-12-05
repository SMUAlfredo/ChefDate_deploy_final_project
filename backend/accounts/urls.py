from django.urls import path

from . import views

urlpatterns = [
    path('', views.session, name='account-session'),
    path('register/', views.register, name='account-register'),
    path('sign-in/', views.sign_in, name='account-sign-in'),
    path('sign-out/', views.sign_out, name='account-sign-out'),
]
# VA
