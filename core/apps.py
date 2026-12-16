from django.apps import AppConfig


class CoreConfig(AppConfig):
    # Reste à AutoField : c'est le type déjà présent dans ta base (migration 0002),
    # quelle que soit la version de Django installée (5.2 ou 6.0).
    default_auto_field = 'django.db.models.AutoField'
    name = 'core'
    verbose_name = 'Portfolio'
