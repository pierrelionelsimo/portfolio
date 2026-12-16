from django.conf import settings
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path, re_path
from django.views.static import serve
from rest_framework.routers import DefaultRouter

from core.views import (
    AdminLoginView,
    CertificationViewSet,
    ContactMessageCreateView,
    LogoutView,
    MeView,
    ProjectImageViewSet,
    ProjectViewSet,
    SkillViewSet,
    TechDetectView,
)

router = DefaultRouter()
router.register('skills', SkillViewSet, basename='skill')
router.register('projects', ProjectViewSet, basename='project')
router.register('project-images', ProjectImageViewSet, basename='project-image')
router.register('certifications', CertificationViewSet, basename='certification')


def health(request):
    """Pour les contrôles de santé de l'hébergeur (Render)."""
    return JsonResponse({'status': 'ok'})


urlpatterns = [
    path('', health),
    path('admin/', admin.site.urls),
    path('api/auth/login/', AdminLoginView.as_view(), name='api-login'),
    path('api/auth/me/', MeView.as_view(), name='api-me'),
    path('api/auth/logout/', LogoutView.as_view(), name='api-logout'),
    path('api/tech/detect/', TechDetectView.as_view(), name='api-tech-detect'),
    path('api/contact/', ContactMessageCreateView.as_view(), name='contact-create'),
    path('api/', include(router.urls)),
]

# Fichiers envoyés (captures, certificats) quand ils sont stockés sur le disque local.
# Avec Cloudinary (CLOUDINARY_URL défini), ils sont servis par Cloudinary : cette route est inutile.
if not settings.CLOUDINARY_URL:
    urlpatterns += [re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT})]
