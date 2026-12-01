from django.urls import path

from .views import cuisine_photo, list_add_ons, list_catalog

urlpatterns = [
    path('', list_catalog, name='catalog-list'),
    path('add-ons/', list_add_ons, name='catalog-add-ons'),
    path('photos/<slug:slug>/', cuisine_photo, name='cuisine-photo'),
]
# VA
