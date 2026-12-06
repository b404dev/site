import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEBUG = False
INSTALLED_APPS = ["django.contrib.staticfiles", "portfolio"]
MIDDLEWARE = [
    "portfolio.middleware.SecurityHeadersMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": ["django.template.context_processors.request"]},
}]
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {}
LANGUAGE_CODE = "en-gb"
TIME_ZONE = "Europe/London"
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
CACHES = {"default": {
    "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
    "LOCATION": BASE_DIR / ".cache" / "docs",
    "TIMEOUT": 900,
    "OPTIONS": {"MAX_ENTRIES": 500},
}}
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"request_id": {"()": "portfolio.middleware.RequestIdFilter"}},
    "formatters": {"readable": {
        "format": "%(asctime)s %(levelname)-7s %(name)s request=%(request_id)s %(message)s",
        "datefmt": "%Y-%m-%d %H:%M:%S",
    }},
    "handlers": {"console": {
        "class": "logging.StreamHandler",
        "formatter": "readable",
        "filters": ["request_id"],
    }},
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {
        "portfolio": {"handlers": ["console"], "level": os.environ.get("LOG_LEVEL", "INFO"), "propagate": False},
        "django": {"handlers": ["console"], "level": "WARNING", "propagate": False},
        # The request middleware supplies a timed, correlated access log.
        "django.server": {"handlers": ["console"], "level": "WARNING", "propagate": False},
    },
}
