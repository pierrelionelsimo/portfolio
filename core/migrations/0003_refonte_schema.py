"""
Étape 1/3 de la refonte — SCHÉMA : on AJOUTE (rien n'est supprimé ici).

- Skill        : + category ; icon devient automatique (peut être vide) ; level a une valeur par défaut.
- Project      : + status (remplace peu à peu l'ancien champ texte « badge »).
- ProjectImage : nouvelle table → plusieurs captures d'écran par projet.
- Certification: nouvelle table.
"""
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models

CATEGORY_CHOICES = [
    ('languages', 'Langages'),
    ('frontend', 'Frontend'),
    ('backend', 'Backend'),
    ('mobile', 'Mobile'),
    ('database', 'Bases de données'),
    ('data_ai', 'Data & IA'),
    ('devops', 'DevOps & Cloud'),
    ('design', 'Design'),
    ('tools', 'Outils'),
    ('other', 'Autres'),
]
PROJECT_STATUS = [
    ('production', 'En production'),
    ('deployed', 'Déployé'),
    ('in_progress', 'En cours'),
    ('completed', 'Terminé'),
    ('desktop', 'Application desktop'),
    ('mobile', 'Application mobile'),
]
CERT_STATUS = [('obtained', 'Obtenue'), ('in_progress', 'En cours')]


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_alter_contactmessage_options_alter_contactmessage_id_and_more'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='contactmessage',
            options={
                'ordering': ['-created_at'],
                'verbose_name': 'message de contact',
                'verbose_name_plural': 'messages de contact',
            },
        ),
        migrations.AlterModelOptions(
            name='project',
            options={'ordering': ['order', '-id'], 'verbose_name': 'projet', 'verbose_name_plural': 'projets'},
        ),
        migrations.AlterModelOptions(
            name='skill',
            options={
                'ordering': ['order', '-level'],
                'verbose_name': 'compétence',
                'verbose_name_plural': 'compétences',
            },
        ),
        migrations.AddField(
            model_name='skill',
            name='category',
            field=models.CharField(blank=True, choices=CATEGORY_CHOICES, default='', max_length=20),
        ),
        migrations.AlterField(
            model_name='skill',
            name='icon',
            field=models.CharField(blank=True, default='', max_length=300),
        ),
        migrations.AlterField(
            model_name='skill',
            name='level',
            field=models.IntegerField(
                default=70,
                validators=[
                    django.core.validators.MinValueValidator(0),
                    django.core.validators.MaxValueValidator(100),
                ],
            ),
        ),
        migrations.AddField(
            model_name='project',
            name='status',
            field=models.CharField(blank=True, choices=PROJECT_STATUS, default='', max_length=20),
        ),
        migrations.CreateModel(
            name='Certification',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('issuer', models.CharField(max_length=150)),
                ('status', models.CharField(choices=CERT_STATUS, default='obtained', max_length=20)),
                ('date_obtained', models.DateField(blank=True, null=True)),
                ('credential_id', models.CharField(blank=True, default='', max_length=120)),
                ('credential_url', models.URLField(blank=True, default='', max_length=500)),
                ('image', models.ImageField(blank=True, null=True, upload_to='certifications/')),
                ('order', models.IntegerField(default=0)),
            ],
            options={
                'verbose_name': 'certification',
                'verbose_name_plural': 'certifications',
                'ordering': ['order', '-date_obtained', '-id'],
            },
        ),
        migrations.CreateModel(
            name='ProjectImage',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='projects/')),
                ('caption', models.CharField(blank=True, default='', max_length=200)),
                ('order', models.PositiveIntegerField(default=0)),
                (
                    'project',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE, related_name='images', to='core.project'
                    ),
                ),
            ],
            options={
                'verbose_name': "capture d'écran",
                'verbose_name_plural': "captures d'écran",
                'ordering': ['order', 'id'],
            },
        ),
    ]
