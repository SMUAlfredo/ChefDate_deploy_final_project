from django.urls import path

from . import views
from .booking_status import booking_status

urlpatterns = [
    path('', views.profile, name='customer-profile'),
    path('profile/', views.update_profile, name='customer-profile-update'),
    path('bookings/', booking_status, name='customer-booking-status'),
    path('register/', views.register, name='customer-register'),
    path('login/', views.sign_in, name='customer-login'),
    path('logout/', views.sign_out, name='customer-logout'),
]
