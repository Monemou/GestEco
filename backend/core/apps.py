from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = 'core'
    verbose_name = "Configuration générale"

    def ready(self):
        from .signals import connecter_signaux

        connecter_signaux()
