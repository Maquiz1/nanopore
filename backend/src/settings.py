from pathlib import Path
import environ
import os
import ast
from django.contrib.messages import constants as messages

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent

# Initialize environ
env = environ.Env()
env.read_env(BASE_DIR / ".env")

# Security
SECRET_KEY = env("SECRET_KEY")
DEBUG = env.bool("DEBUG", default=False)
ALLOWED_HOSTS = ast.literal_eval(env("ALLOWED_HOSTS", default="[]"))
# ALLOWED_HOSTS=['*']

# Database settings based on DEBUG
# if DEBUG:
#     DATABASES = {
#         'default': {
#             'ENGINE': 'django.db.backends.sqlite3',
#             'NAME': BASE_DIR / 'db.sqlite3',
#         }
#     }
# else:
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        # 'ENGINE': 'django.db.backends.mysql',
        "NAME": env("DB_NAME"),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        "HOST": env("DB_HOST"),
        "PORT": env("DB_PORT"),
    }
}

# Installed apps
INSTALLED_APPS = [
    "rest_framework",
    "common.apps.CommonConfig",
    "options.apps.OptionsConfig",
    "demographic.apps.DemographicConfig",
    # 'status.apps.StatusConfig',
    # 'reasons.apps.ReasonsConfig',
    "nanopore.apps.NanoporeConfig",
    "household.apps.HouseholdConfig",
    "documents.apps.DocumentsConfig",
    "reports.apps.ReportsConfig",
    "clinical.apps.ClinicalConfig",
    "dashboard.apps.DashboardConfig",
    "locations.apps.LocationsConfig",
    # "mentorship.apps.MentorshipConfig",
    "users.apps.UsersConfig",
    "notifications",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "django_celery_beat",
    "simple_history",
]

# Middleware
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # 'users.middleware.AutoLogoutMiddleware',  # ✅ Auto logout
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    'simple_history.middleware.HistoryRequestMiddleware',
    'nanopore.study_lock.StudyLockMiddleware',  # study lock and form switches (nanopore/study_lock.py)
]

# URLs and templates
ROOT_URLCONF = "src.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "reports.context_processors.form_missing.forms_context.forms_report_total",
                "reports.context_processors.form_queries.screening_context.screening_report_total",
                "reports.context_processors.form_queries.enrollment_context.enrollment_report_total",
                "reports.context_processors.form_queries.clinic_laboratory_context.clinic_report_total",
                "reports.context_processors.form_queries.diagnosis_context.diagnosis_report_total",
                "reports.context_processors.form_queries.zonal_laboratory_context.zonal_report_total",
                "reports.context_processors.form_queries.edcs_tblis_laboratory_context_processor.edcs_tblis_report_total",
                # "reports.context_processors.form_queries.regimen_context.regimen_report_total",
                "reports.context_processors.form_queries.regimen_context_processor.regimen_report_total",
                "reports.context_processors.specific_queries_total.specific_queries_total",
                "reports.context_processors.tblis_follow_up_context.tblis_follow_up_total",
                "reports.context_processors.substudy_queries_context.substudy_queries",
                "reports.context_processors.date_issues_context.date_issues",
                'reports.context_processors.total_context.global_total_issues',
                'nanopore.context_processors.system_controls',
                'utils.context_processors.access',
                'notifications.context_processors.emails',
            ],
        },
    },
]

WSGI_APPLICATION = "src.wsgi.application"

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static and media files
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "uploads"

# Private files: exports and uploaded source files contain participant data, so they
# live OUTSIDE MEDIA_ROOT (which the web server publishes at /media/). They are only
# reachable through the download views, which check login and roles. Never point the
# web server at this folder.
PRIVATE_ROOT = Path(env("PRIVATE_ROOT", default=str(BASE_DIR / "private")))
# Change history: reasons for change can be longer than 100 characters
SIMPLE_HISTORY_HISTORY_CHANGE_REASON_USE_TEXT_FIELD = True

# Issued data dictionary versions (reports/data_dictionary.py), kept out of git
DATA_DICTIONARY_DIR = Path(env("DATA_DICTIONARY_DIR", default=str(BASE_DIR.parent / "data_dictionary")))
PRIVATE_EXPORTS_DIR = PRIVATE_ROOT / "exports"
PRIVATE_IMPORTS_DIR = PRIVATE_ROOT / "imports"

# Default primary key
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# # Auth redirect settings
# LOGIN_URL = '/users/login/'
# LOGIN_REDIRECT_URL = '/dashboard/'
# LOGOUT_REDIRECT_URL = '/users/login/'

# ✅ Session Settings
SESSION_EXPIRE_AT_BROWSER_CLOSE = True  # Log out user when browser closes
SESSION_COOKIE_AGE = 1800  # Session timeout (in seconds) → 30 minutes
SESSION_SAVE_EVERY_REQUEST = True  # Extend session on each user activity
SESSION_ENGINE = "django.contrib.sessions.backends.db"  # Store sessions in DB (default)

# ✅ Authentication Redirects
LOGIN_URL = "users:login"  # Redirect here if not logged in
LOGIN_REDIRECT_URL = "dashboard:dashboard"  # Go here after successful login
LOGOUT_REDIRECT_URL = "users:login"  # Redirect here after logout
# A refused form (old page, ended session): back to login or the page, not a 403 (users/views/csrf/csrf_failure.py)
CSRF_FAILURE_VIEW = "users.views.csrf.csrf_failure.csrf_failure"
SESSION_ENGINE = "django.contrib.sessions.backends.db"


# Log in with username or email
AUTHENTICATION_BACKENDS = ["users.backends.UsernameOrEmailBackend"]

# Activation and password-reset links stay valid for 7 days
PASSWORD_RESET_TIMEOUT = 7 * 24 * 60 * 60

# Address used in email links when no Site URL is set under Administration > Site URLs
SITE_URL = env("SITE_URL", default="http://127.0.0.1:8000")

# Email settings
# EMAILS_ENABLED=true in .env turns on all emails (account links, password resets, weekly emails).
# While it is off nothing is sent, no SMTP settings are needed, and accounts get temporary passwords.
EMAILS_ENABLED = env.bool("EMAILS_ENABLED", default=False)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="DREAM Nanopore <no-reply@localhost>")
if not EMAILS_ENABLED:
    EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"
elif DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.filebased.EmailBackend"
    EMAIL_FILE_PATH = BASE_DIR / "sent_emails"
else:
    EMAIL_BACKEND = env("EMAIL_BACKEND")
    EMAIL_HOST = env("EMAIL_HOST")
    EMAIL_PORT = env.int("EMAIL_PORT")
    EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS")
    EMAIL_HOST_USER = env("EMAIL_HOST_USER")
    EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
    DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL")

# Logging
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "loggers": {
        "logbook.models": {
            "handlers": ["console"],
            "level": "WARNING",
        },
    },
}

# Message tags for Bootstrap compatibility
MESSAGE_TAGS = {
    messages.DEBUG: "secondary",
    messages.INFO: "info",
    messages.SUCCESS: "success",
    messages.WARNING: "warning",
    messages.ERROR: "danger",
}

# External API keys
AT_USERNAME = env("AT_USERNAME")
AT_API_KEY = env("AT_API_KEY")


# Allow up to 10,000 form fields
DATA_UPLOAD_MAX_NUMBER_FIELDS = 10000


# # Or set a fixed duration (seconds)
# SESSION_COOKIE_AGE = 10  # 10 seconds
# SESSION_SAVE_EVERY_REQUEST = True  # Extend session on activity

# # ✅ Sessions expire when the browser closes
# SESSION_EXPIRE_AT_BROWSER_CLOSE = True

# # ✅ Or expire after 1 hour (3600 seconds)
# SESSION_COOKIE_AGE = 10

# # ✅ Refresh expiry time with every request (active users stay logged in)
# SESSION_SAVE_EVERY_REQUEST = True

# # ✅ Recommended security flags
# SESSION_COOKIE_SECURE = False  # Set True in production (HTTPS only)
# SESSION_COOKIE_HTTPONLY = True
# SESSION_ENGINE = "django.contrib.sessions.backends.db"


# # ✅ Sessions
# SESSION_EXPIRE_AT_BROWSER_CLOSE = True     # logout when browser closes
# SESSION_COOKIE_AGE = 10                    # session timeout (10 seconds)
# SESSION_SAVE_EVERY_REQUEST = True          # extend session on activity
# SESSION_ENGINE = "django.contrib.sessions.backends.db"

# # ✅ Authentication redirects
# LOGIN_URL = 'users:login'
# LOGIN_REDIRECT_URL = 'dashboard:dashboard'   # where to go after login
# LOGOUT_REDIRECT_URL = 'users:login'          # where to go after logout


INSTALLED_APPS += ["django_celery_results"]

# ─────────────────────────────────────────────────────────────────────
# Cache — uses the same Redis instance already running for Celery.
# Context processors cache per-user for 5 minutes (300s).
# Use DB 1 to keep cache separate from Celery (DB 0).
# ─────────────────────────────────────────────────────────────────────
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://localhost:6379/1",
        "KEY_PREFIX": "dq",
        "TIMEOUT": 300,  # 5 minutes default TTL
    }
}

# Redis broker
CELERY_BROKER_URL = "redis://localhost:6379/2"
CELERY_RESULT_BACKEND = "redis://localhost:6379/2"

CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"

# CELERY_RESULT_BACKEND = "django-db"

# Timezone
CELERY_TIMEZONE = "Africa/Dar_es_Salaam"
CELERY_ENABLE_UTC = True


CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

from celery.schedules import crontab

# Celery Beat
CELERY_BEAT_SCHEDULE = {
    # One snapshot of every query count per site (replaces the per-form snapshots)
    # 00:05 Tanzania time: the count of the day that has just ended (dated that day)
    "daily_query_snapshot": {
        "task": "reports.tasks.create_query_snapshot",
        "schedule": crontab(hour=0, minute=5),
    },
    # The Sunday emails are not here: they live in Django admin > Periodic Tasks so their
    # time can be changed there (notifications/schedules.py).
    "daily_zonal_laboratory_sync": {
        "task": "nanopore.tasks_tblis_raw.sync_zonal_laboratory_daily",
        "schedule": crontab(hour=0, minute=0),
    },
}

