from django.core.management.base import BaseCommand

from core.models import Project, Skill

SKILLS = [
    ('React js', 85), ('HTML/CSS', 90), ('TailwindCSS', 90), ('Python / Django', 70),
    ('PostgreSQL', 60), ('GitHub', 60), ('Docker', 40), ('TensorFlow', 35), ('Figma', 30),
]

PROJECTS = [
    {
        'title': 'CameDjoss AI',
        'status': 'production',
        'description_fr': 'Chatbot intelligent full-stack propulsé par LLaMA 3.3-70B via Groq API.',
        'description_en': 'Full-stack intelligent chatbot powered by LLaMA 3.3-70B via the Groq API.',
        'live_link': 'https://came-djoss-ai.vercel.app/',
        'code_link': 'https://github.com/pierrelionelsimo/CameDjoss-AI',
        'tags': ['React', 'Django REST', 'PostgreSQL', 'Groq API'],
        'order': 1,
    },
    {
        'title': 'CAMEBUY',
        'status': 'deployed',
        'description_fr': 'Plateforme e-commerce camerounaise avec gestion des produits et des commandes.',
        'description_en': 'Cameroonian e-commerce platform with product and order management.',
        'live_link': 'https://came-buy.vercel.app/',
        'code_link': 'https://github.com/pierrelionelsimo/CameBuy',
        'tags': ['React', 'Django REST', 'PostgreSQL'],
        'order': 2,
    },
    {
        'title': 'App Parrainage',
        'status': 'desktop',
        'description_fr': 'Application desktop de gestion de parrainage académique avec capture webcam.',
        'description_en': 'Desktop application for academic mentorship management with webcam capture.',
        'live_link': '',
        'code_link': 'https://github.com/pierrelionelsimo/Parrainage',
        'tags': ['Python', 'CustomTkinter', 'SQLite'],
        'order': 3,
    },
]


class Command(BaseCommand):
    help = "Ajoute (sans rien supprimer) les compétences et projets de départ. Peut être relancée sans risque."

    def handle(self, *args, **options):
        created = 0
        for position, (name, level) in enumerate(SKILLS, start=1):
            _, was_created = Skill.objects.get_or_create(
                name=name, defaults={'level': level, 'order': position}
            )  # le logo et la catégorie sont détectés automatiquement par Skill.save()
            created += was_created
        for data in PROJECTS:
            title = data['title']
            _, was_created = Project.objects.get_or_create(
                title=title, defaults={k: v for k, v in data.items() if k != 'title'}
            )
            created += was_created
        self.stdout.write(self.style.SUCCESS(f'Terminé : {created} élément(s) créé(s), les autres existaient déjà.'))
