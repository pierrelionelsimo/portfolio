"""
Réglages Django du portfolio — UN SEUL fichier pour le local ET la production.

En local : rien à configurer (DEBUG actif, base SQLite, images sur le disque).
En production (Render…) : tout se règle avec des variables d'environnement
(voir .env.example et docs/DEPLOIEMENT.md). Aucun secret n'est écrit dans ce fichier.
"""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Lit un éventuel fichier .env (local) — ignoré si python-dotenv n'est pas installé.
try:
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / '.env')
except ImportError:
    pass


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in ('1', 'true', 'yes', 'on')


def env_list(name, default=''):
    return [v.strip() for v in os.environ.get(name, default).split(',') if v.strip()]


# --------------------------------------------------------------------------- Sécurité
DEBUG = env_bool('DJANGO_DEBUG', True)

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY') or ('dev-only-insecure-key-change-me' if DEBUG else '')
if not SECRET_KEY:
    raise ImproperlyConfigured('DJANGO_SECRET_KEY est obligatoire quand DJANGO_DEBUG est désactivé.')

ALLOWED_HOSTS = env_list('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,.onrender.com')

# --------------------------------------------------------------------------- Applications
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',  # ← absent avant : sans lui, le CSS de l'admin ne se charge pas
    'rest_framework',
    'rest_framework.authtoken',
    'corsheaders',
    'core',
]

MIDDLEWARE = ['django.middleware.security.SecurityMiddleware']
try:  # WhiteNoise sert les fichiers statiques de l'admin en production
    import whitenoise  # noqa: F401

    MIDDLEWARE.append('whitenoise.middleware.WhiteNoiseMiddleware')
    _STATIC_BACKEND = (
        'django.contrib.staticfiles.storage.StaticFilesStorage'
        if DEBUG
        else 'whitenoise.storage.CompressedManifestStaticFilesStorage'
    )
except ImportError:
    _STATIC_BACKEND = 'django.contrib.staticfiles.storage.StaticFilesStorage'

MIDDLEWARE += [
    'corsheaders.middleware.CorsMiddleware',  # avant CommonMiddleware
    'django.middleware.common.CommonMiddleware',  # (il était en double avant)
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# --------------------------------------------------------------------------- Base de données
# SQLite en local ; PostgreSQL dès que DATABASE_URL est défini (Render le fournit).
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    import dj_database_url

    DATABASES = {'default': dj_database_url.parse(DATABASE_URL, conn_max_age=600)}
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# --------------------------------------------------------------------------- Langue / heure
LANGUAGE_CODE = 'fr'
TIME_ZONE = 'Africa/Douala'
USE_I18N = True
USE_TZ = True

# --------------------------------------------------------------------------- Fichiers
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Cloudinary = stockage DURABLE des images en production (le disque Render gratuit est effacé).
CLOUDINARY_URL = os.environ.get('CLOUDINARY_URL', '')

STORAGES = {
    'default': {
        'BACKEND': (
            'core.storage.CloudinaryMediaStorage'
            if CLOUDINARY_URL
            else 'django.core.files.storage.FileSystemStorage'
        )
    },
    'staticfiles': {'BACKEND': _STATIC_BACKEND},
}

# --------------------------------------------------------------------------- API REST
TOKEN_TTL_DAYS = int(os.environ.get('TOKEN_TTL_DAYS', '14'))

REST_FRAMEWORK = {
    # Une SEULE définition (avant il y en avait deux : la 2e écrasait l'authentification par token).
    'DEFAULT_AUTHENTICATION_CLASSES': ['core.authentication.ExpiringTokenAuthentication'],
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.AllowAny'],
    # Plus de limite globale (avant : 5 requêtes/heure pour TOUS les visiteurs !).
    # Seuls le formulaire de contact et la connexion sont limités, chacun avec son propre quota.
    'DEFAULT_THROTTLE_CLASSES': [],
    'DEFAULT_THROTTLE_RATES': {
        'contact': '5/hour',
        'login': '10/hour',
    },
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer']
    + (['rest_framework.renderers.BrowsableAPIRenderer'] if DEBUG else []),
}

# --------------------------------------------------------------------------- CORS / CSRF
CORS_ALLOWED_ORIGINS = env_list(
    'CORS_ALLOWED_ORIGINS', 'http://localhost:4200,https://plsportfolio.vercel.app'
)
# Autorise aussi les déploiements « preview » de Vercel (plsportfolio-xxxx.vercel.app).
CORS_ALLOWED_ORIGIN_REGEXES = [r'^https://plsportfolio[a-z0-9-]*\.vercel\.app$']
CSRF_TRUSTED_ORIGINS = env_list(
    'CSRF_TRUSTED_ORIGINS', 'https://*.onrender.com,https://plsportfolio.vercel.app'
)

if not DEBUG:
    # Derrière le proxy de Render : sans ça, les URL d'images seraient en http:// (contenu mixte bloqué).
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
