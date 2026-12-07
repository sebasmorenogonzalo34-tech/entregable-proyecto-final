"""
Configuración del proyecto Xportbike.
Sigue la estructura de las presentaciones: app 'Xportbike' dentro del proyecto,
carpeta Templates, carpeta Public (Css, Img, Js) y MEDIA_ROOT para las imágenes.
NO se usa el módulo administrativo de Django (django.contrib.admin).
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-cambiar-esta-clave-en-produccion-xportbike'
DEBUG = True
ALLOWED_HOSTS = []

# Application definition (sin django.contrib.admin)
INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'Xportbike',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'Xportbike.urls'

# Le indicamos dónde están los templates
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'Xportbike' / 'Templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'Xportbike.context.empresa',
            ],
        },
    },
]

WSGI_APPLICATION = 'Xportbike.wsgi.application'

# Base de datos MySQL / MariaDB (cambiar USER y PASSWORD según su servidor: Laragon, XAMPP, WAMP)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'xportbike',
        'USER': 'root',
        'PASSWORD': '',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 6}},
]

LANGUAGE_CODE = 'es-co'
TIME_ZONE = 'America/Bogota'
USE_I18N = True
USE_TZ = True

# Archivos estáticos (css, js, img)
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'Xportbike' / 'Public']

# Donde se guardan las imágenes que suben los usuarios (productos y servicios)
MEDIA_ROOT = BASE_DIR / 'Xportbike' / 'Public' / 'Img'
MEDIA_URL = '/media/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Login
LOGIN_URL = '/User/login'

# Mensajes (se muestran con SweetAlert)
from django.contrib.messages import constants as messages_constants  # noqa: E402
MESSAGE_TAGS = {
    messages_constants.DEBUG: 'info',
    messages_constants.INFO: 'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR: 'error',
}

# True  -> las librerías (Bootstrap, jQuery, SweetAlert2, jsPDF, Font Awesome) se cargan desde CDN.
# False -> se cargan desde Xportbike/Public (ejecute: python descargar_librerias.py una sola vez).
USAR_CDN = True
