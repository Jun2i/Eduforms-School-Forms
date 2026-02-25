from django.apps import AppConfig


class RequestformsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'RequestForms'

    def ready(self):
        import RequestForms.signals
