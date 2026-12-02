from django.conf import settings
from django.contrib import admin
from django.urls import include, path

admin.site.login_template = 'bookings/staff_login.html'
admin.site.site_url = settings.CHEFDATE_FRONTEND_ORIGIN or '/'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/account/', include('accounts.urls')),
    path('api/bookings/', include('bookings.urls')),
    path('api/catalog/', include('catalog.urls')),
]
# VA
