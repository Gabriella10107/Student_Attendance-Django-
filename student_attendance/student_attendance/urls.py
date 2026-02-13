from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('', include('accounts.urls')),
    path('', include('home_panel.urls')),
    path("admin-panel/", include("admin_panel.urls", namespace="admin_panel")),
    path("teacher-panel/", include("teacher_panel.urls", namespace="teacher_panel")),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
