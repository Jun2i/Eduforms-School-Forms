from django.apps import AppConfig


class RequestformsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'RequestForms'
<<<<<<< HEAD

    def ready(self):
        import RequestForms.signals
=======
>>>>>>> c06ad27a4672f35e19d491b909dbda4bac1618ed
