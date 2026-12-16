"""
Étape 3/3 de la refonte — NETTOYAGE : on retire les anciens champs devenus inutiles.

(`badge` → remplacé par `status` ; `image` et `image_url_fallback` → remplacés par les
captures d'écran multiples. Les fichiers déjà téléversés restent sur le disque.)
"""
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0004_refonte_donnees'),
    ]

    operations = [
        migrations.RemoveField(model_name='project', name='badge'),
        migrations.RemoveField(model_name='project', name='image'),
        migrations.RemoveField(model_name='project', name='image_url_fallback'),
    ]
