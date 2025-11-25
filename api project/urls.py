"""
URL configuration for schools_api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from api.views import GenerateAPITokenView, google_oauth_login, google_oauth_callback, google_oauth_success

urlpatterns = [
    path('', GenerateAPITokenView.as_view(), name='home'),
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    # Google OAuth routes at root level (for OAuth redirect URIs)
    path('auth/google/login/', google_oauth_login, name='google_oauth_login'),
    path('auth/google/callback/', google_oauth_callback, name='google_oauth_callback'),
    path('auth/complete/google-oauth2/', google_oauth_callback, name='google_oauth_complete'),
    path('auth/google/success/', google_oauth_success, name='google_oauth_success'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
