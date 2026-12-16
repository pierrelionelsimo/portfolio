"""
Étape 2/3 de la refonte — DONNÉES : on convertit ce qui existe déjà dans ta base.

- Chaque compétence reçoit son logo + sa catégorie, détectés à partir de son NOM.
- Chaque projet : l'ancien « badge » texte devient un statut ; l'éventuelle image
  téléversée devient la première capture d'écran du projet.
"""
from django.db import migrations

BADGE_TO_STATUS = {
    'en production': 'production',
    'production': 'production',
    'déployé': 'deployed',
    'deploye': 'deployed',
    'deployed': 'deployed',
    'desktop': 'desktop',
    'mobile': 'mobile',
    'en cours': 'in_progress',
    'terminé': 'completed',
    'termine': 'completed',
}


def forwards(apps, schema_editor):
    from core.tech_catalog import detect

    Skill = apps.get_model('core', 'Skill')
    Project = apps.get_model('core', 'Project')
    ProjectImage = apps.get_model('core', 'ProjectImage')

    for skill in Skill.objects.all():
        found = detect(skill.name)
        skill.icon = found['icon']
        skill.category = found['category']
        skill.save(update_fields=['icon', 'category'])

    for project in Project.objects.all():
        project.status = BADGE_TO_STATUS.get((project.badge or '').strip().lower(), '')
        project.save(update_fields=['status'])
        if project.image:
            ProjectImage.objects.create(project=project, image=project.image.name, order=0)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_refonte_schema'),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
