from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/account/', include('accounts.urls')),
    path('api/bookings/', include('bookings.urls')),
    path('api/catalog/', include('catalog.urls')),
]
# VA
