from django.contrib import admin
from django.urls import include, path

from bookings.payout_views import chef_payouts

urlpatterns = [
    path('admin/chef-payouts/', admin.site.admin_view(chef_payouts), name='chef-payouts'),
    path('admin/', admin.site.urls),
    path('api/account/', include('accounts.urls')),
    path('api/bookings/', include('bookings.urls')),
    path('api/catalog/', include('catalog.urls')),
]
# VA
