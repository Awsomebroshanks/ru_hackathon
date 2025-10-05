# settings.py (only important excerpts)
INSTALLED_APPS = [
    # default django apps...
    "django.contrib.staticfiles",
    "rest_framework",
    "channels",
    "api",
]

ASGI_APPLICATION = "robo_delivery.asgi.application"

# Use in-memory channel layer for local dev (single-process)
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer"
    }
}

# CORS for local frontend during hackathon (if frontend served separately)
# pip install django-cors-headers if you want; below is optional:
# INSTALLED_APPS += ["corsheaders"]
# MIDDLEWARE = ["corsheaders.middleware.CorsMiddleware", ...]
# CORS_ALLOW_ALL_ORIGINS = True