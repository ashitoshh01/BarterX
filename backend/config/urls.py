"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import os
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
]

# Serve local media uploads when Cloudinary is not configured (e.g. dev or Railway Volume)
if settings.DEBUG or not getattr(settings, 'USE_CLOUDINARY', False):
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]

# Serve built React SPA when deployed as a unified single-service container
_frontend_index = getattr(settings, 'FRONTEND_BUILD_DIR', None)
if _frontend_index and (_frontend_index / 'index.html').exists():
    def serve_spa(request, *args, **kwargs):
        index_path = _frontend_index / 'index.html'
        response = FileResponse(open(index_path, 'rb'), content_type='text/html; charset=utf-8')
        response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        return response

    urlpatterns += [
        re_path(r'^(?!api/|admin/|media/|static/|ws/).*$', serve_spa),
    ]
