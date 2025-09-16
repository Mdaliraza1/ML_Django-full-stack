import configparser
import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Read settings from ini file
config = configparser.ConfigParser(interpolation=None)
config.read(BASE_DIR / 'settings.ini')

# Database configuration
DATABASES = {
    'default': {
        'ENGINE': config.get('database', 'ENGINE'),
        'NAME': config.get('database', 'NAME'),
        'USER': config.get('database', 'USER'),
        'PASSWORD': config.get('database', 'PASSWORD'),
        'HOST': config.get('database', 'HOST'),
        'PORT': config.get('database', 'PORT'),
    }
}

# Security settings
SECRET_KEY = config.get('security', 'SECRET_KEY')
DEBUG = config.getboolean('security', 'DEBUG')
ALLOWED_HOSTS = config.get('security', 'ALLOWED_HOSTS').split(',')

# Static files
STATIC_URL = config.get('static', 'STATIC_URL')
STATIC_ROOT = BASE_DIR / config.get('static', 'STATIC_ROOT')

# Media files
MEDIA_URL = config.get('media', 'MEDIA_URL')
MEDIA_ROOT = BASE_DIR / config.get('media', 'MEDIA_ROOT')

# Timezone settings
TIME_ZONE = config.get('timezone', 'TIME_ZONE')
LANGUAGE_CODE = config.get('timezone', 'LANGUAGE_CODE')
