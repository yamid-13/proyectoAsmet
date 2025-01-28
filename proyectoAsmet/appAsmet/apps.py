from django.apps import AppConfig

class AppasmetConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'appAsmet'

    def ready(self):
        import appAsmet.admin.admin

class TeachersConfig(AppConfig):
    name = 'appAsmet.teachers'