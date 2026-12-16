from django import forms
from django.contrib import admin
from django.utils.html import format_html

from .models import Certification, ContactMessage, Project, ProjectImage, Skill
from .tech_catalog import primary_logo_url

admin.site.site_header = 'Portfolio — administration'
admin.site.site_title = 'Portfolio'
admin.site.index_title = 'Gérer le contenu du portfolio'


# --------------------------------------------------------------------------- Compétences
class SkillAdminForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ('name', 'level', 'category')
        labels = {
            'name': 'Nom',
            'level': 'Niveau (0 à 100)',
            'category': 'Catégorie',
        }
        help_texts = {
            'name': 'Ex : React, Docker, HTML/CSS. Le logo officiel est trouvé automatiquement.',
            'category': 'Laisse vide : elle est détectée automatiquement.',
        }


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    form = SkillAdminForm
    list_display = ('logo', 'name', 'category', 'level')
    list_display_links = ('logo', 'name')
    list_editable = ('level',)
    list_filter = ('category',)
    search_fields = ('name',)
    ordering = ('category', '-level')
    actions = ['redetect']

    @admin.display(description='Logo')
    def logo(self, obj):
        url = primary_logo_url(obj.icon)
        if not url:
            return '—'
        return format_html(
            '<img src="{}" alt="" style="height:28px;width:28px;object-fit:contain;'
            'background:#8883;border-radius:6px;padding:2px">', url
        )

    @admin.action(description='Re-détecter le logo et la catégorie depuis le nom')
    def redetect(self, request, queryset):
        for skill in queryset:
            skill.icon = ''
            skill.category = ''
            skill.save()
        self.message_user(request, f'{queryset.count()} compétence(s) mise(s) à jour.')

    def save_model(self, request, obj, form, change):
        # Nom changé → le logo doit suivre.
        if change and 'name' in form.changed_data:
            obj.icon = ''
            if 'category' not in form.changed_data:
                obj.category = ''
        super().save_model(request, obj, form, change)


# --------------------------------------------------------------------------- Projets
class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1
    fields = ('preview', 'image', 'caption', 'order')
    readonly_fields = ('preview',)
    verbose_name = 'capture d\'écran'
    verbose_name_plural = 'Captures d\'écran (la première est la couverture)'

    @admin.display(description='Aperçu')
    def preview(self, obj):
        if obj and obj.pk and obj.image:
            return format_html('<img src="{}" alt="" style="height:56px;border-radius:6px">', obj.image.url)
        return '—'


class ProjectAdminForm(forms.ModelForm):
    tags_text = forms.CharField(
        label='Technologies',
        required=False,
        help_text='Séparées par des virgules. Ex : React, Django REST, PostgreSQL',
    )

    class Meta:
        model = Project
        fields = ('title', 'status', 'description_fr', 'description_en', 'tags_text', 'live_link', 'code_link', 'order')
        labels = {
            'title': 'Titre',
            'status': 'Statut',
            'description_fr': 'Description (français)',
            'description_en': 'Description (anglais, optionnel)',
            'live_link': 'Lien du site en ligne',
            'code_link': 'Lien du code source',
            'order': 'Ordre (0 = en premier)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['tags_text'].initial = ', '.join(self.instance.tags or [])

    def clean(self):
        cleaned = super().clean()
        raw = cleaned.get('tags_text') or ''
        tags = []
        for part in raw.split(','):
            part = part.strip()
            if part and part not in tags:
                tags.append(part)
        self.instance.tags = tags
        return cleaned


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    form = ProjectAdminForm
    inlines = [ProjectImageInline]
    list_display = ('title', 'status', 'nb_images', 'order')
    list_editable = ('order',)
    search_fields = ('title',)

    @admin.display(description='Captures')
    def nb_images(self, obj):
        return obj.images.count()


# --------------------------------------------------------------------------- Certifications
class CertificationAdminForm(forms.ModelForm):
    class Meta:
        model = Certification
        fields = ('title', 'issuer', 'status', 'date_obtained', 'credential_id', 'credential_url', 'image', 'order')
        labels = {
            'title': 'Intitulé',
            'issuer': 'Organisme (Coursera, Udemy, Google…)',
            'status': 'Statut',
            'date_obtained': 'Date d\'obtention',
            'credential_id': 'Identifiant du certificat (optionnel)',
            'credential_url': 'Lien de vérification (optionnel)',
            'image': 'Image du certificat (optionnel)',
            'order': 'Ordre (0 = en premier)',
        }


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    form = CertificationAdminForm
    list_display = ('title', 'issuer', 'status', 'date_obtained')
    list_filter = ('status', 'issuer')
    search_fields = ('title', 'issuer')


# --------------------------------------------------------------------------- Messages reçus
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    readonly_fields = ('name', 'email', 'message', 'created_at')
    ordering = ('-created_at',)

    def has_add_permission(self, request):
        # Les messages viennent uniquement du formulaire de contact du site.
        return False
