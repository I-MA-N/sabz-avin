from django.apps import AppConfig


class WebsiteConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'website'
    verbose_name = 'وب‌سایت سبزآوین'

    def ready(self):
        from . import signals  # noqa: F401
