from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = 'accounts'

    def ready(self):
        from django.db.models.signals import post_migrate

        from .roles import configure_roles

        post_migrate.connect(configure_roles, sender=self, dispatch_uid="accounts.configure_roles")
