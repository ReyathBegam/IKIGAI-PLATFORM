from django.contrib import admin
from django.urls import path, include
from assessments.views import home

admin.site.site_header = 'Ikigai Career Discovery Admin'
admin.site.site_title = 'Ikigai Admin Portal'
admin.site.index_title = 'Manage Questions, Careers & Assessments'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('', include('accounts.urls')),
    path('', include('assessments.urls')),
]