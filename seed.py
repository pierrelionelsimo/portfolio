"""
Ancien script d'injection — remplacé par une commande Django (plus sûre : elle ne supprime plus rien).

    python manage.py seed_portfolio
"""
import os
import sys

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    from django.core.management import execute_from_command_line

    execute_from_command_line([sys.argv[0], 'seed_portfolio'])
