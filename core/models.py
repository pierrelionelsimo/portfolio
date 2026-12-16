from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .imaging import optimize_image_field
from .tech_catalog import CATEGORY_CHOICES, detect


class Skill(models.Model):
    """
    Une compétence. Seuls `name` et `level` comptent : le logo (`icon`) et la
    catégorie sont trouvés AUTOMATIQUEMENT à partir du nom (voir tech_catalog.py).
    """

    name = models.CharField(max_length=100)
    level = models.IntegerField(
        default=70, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, blank=True, default='')
    icon = models.CharField(max_length=300, blank=True, default='')  # automatique
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', '-level']
        verbose_name = 'compétence'
        verbose_name_plural = 'compétences'

    def __str__(self):
        return f'{self.name} ({self.level}%)'

    def save(self, *args, **kwargs):
        if not self.icon or not self.category:
            found = detect(self.name)
            if not self.icon:
                self.icon = found['icon']
            if not self.category:
                self.category = found['category']
        super().save(*args, **kwargs)


class Project(models.Model):
    STATUS_CHOICES = [
        ('production', 'En production'),
        ('deployed', 'Déployé'),
        ('in_progress', 'En cours'),
        ('completed', 'Terminé'),
        ('desktop', 'Application desktop'),
        ('mobile', 'Application mobile'),
    ]

    title = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, blank=True, default='')
    description_fr = models.TextField()
    description_en = models.TextField(blank=True, default='')
    live_link = models.URLField(blank=True, default='')
    code_link = models.URLField(blank=True, default='')
    tags = models.JSONField(default=list, help_text="Ex: ['React', 'Django REST', 'PostgreSQL']")
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', '-id']
        verbose_name = 'projet'
        verbose_name_plural = 'projets'

    def __str__(self):
        return self.title


class ProjectImage(models.Model):
    """Une capture d'écran d'un projet (un projet peut en avoir autant que tu veux)."""

    project = models.ForeignKey(Project, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='projects/')
    caption = models.CharField(max_length=200, blank=True, default='')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'capture d\'écran'
        verbose_name_plural = 'captures d\'écran'

    def __str__(self):
        return f'{self.project.title} — capture {self.order + 1}'

    def save(self, *args, **kwargs):
        optimize_image_field(self.image)
        super().save(*args, **kwargs)


class Certification(models.Model):
    STATUS_CHOICES = [
        ('obtained', 'Obtenue'),
        ('in_progress', 'En cours'),
    ]

    title = models.CharField(max_length=200)
    issuer = models.CharField(max_length=150)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='obtained')
    date_obtained = models.DateField(null=True, blank=True)
    credential_id = models.CharField(max_length=120, blank=True, default='')
    credential_url = models.URLField(max_length=500, blank=True, default='')
    image = models.ImageField(upload_to='certifications/', blank=True, null=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', '-date_obtained', '-id']
        verbose_name = 'certification'
        verbose_name_plural = 'certifications'

    def __str__(self):
        return f'{self.title} — {self.issuer}'

    def save(self, *args, **kwargs):
        optimize_image_field(self.image)
        super().save(*args, **kwargs)


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'message de contact'
        verbose_name_plural = 'messages de contact'

    def __str__(self):
        return f'Message de {self.name} ({self.email})'


@receiver(post_delete, sender=ProjectImage)
@receiver(post_delete, sender=Certification)
def delete_image_file(sender, instance, **kwargs):
    """Supprime aussi le fichier du stockage quand la ligne est supprimée."""
    if instance.image:
        instance.image.delete(save=False)
