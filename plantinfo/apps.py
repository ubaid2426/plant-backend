from django.apps import AppConfig


class PlantinfoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'plantinfo'
    def ready(self):
        # import signals
        from . import signals  # noqa   
