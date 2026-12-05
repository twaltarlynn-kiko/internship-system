from django.apps import AppConfig
from django.db.models.signals import post_migrate


def create_default_roles(sender, **kwargs):
    """Create the Student / Lecturer / Admin groups after every migrate.

    This automates Part 5 Step 5.1 (Group.objects.get_or_create(...)) so the
    roles always exist; running the shell commands manually is still fine.
    """
    from django.contrib.auth.models import Group

    from .models import ROLE_NAMES

    for name in ROLE_NAMES:
        Group.objects.get_or_create(name=name)


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"

    def ready(self):
        post_migrate.connect(create_default_roles, sender=self)
