from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('ai_engine.urls')),
    path('', include('hospitality.urls')),
    path('', include('iot_telemetry.urls')),
    path('', include('distribution.urls')),
    path('', include('main.urls')),
    path('', include('guest.urls')),
    path('', include('room.urls')),
    path('', include('operations.urls')),
    path('accounts/', include('accounts.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
