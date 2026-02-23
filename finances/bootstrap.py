import os
import django


def bootstrap_environment(default="base"):
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"Finance_Manager.settings.{default}")
    django.setup()
