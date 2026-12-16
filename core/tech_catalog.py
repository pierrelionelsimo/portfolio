"""
Détection automatique du logo (et de la catégorie) d'une compétence à partir de son NOM.

Pourquoi ce module existe
-------------------------
Avant, il fallait saisir à la main une « classe Devicon » pour chaque compétence.
Maintenant tu tapes seulement « React », « Docker », « HTML/CSS »… et `detect()`
retrouve le logo officiel (bibliothèque Devicon) + la catégorie tout seul.

Format du champ `Skill.icon` (rempli automatiquement, tu n'y touches jamais)
---------------------------------------------------------------------------
    logo1,logo2        → plusieurs logos pour une même compétence (ex: HTML/CSS)
    slug:variante      → ex: "react:original"  (fichier devicon react-original.svg)
    a|b                → alternatives : on essaie « a », puis « b » si « a » n'existe pas
    …!light            → logo sombre à afficher en blanc sur fond noir (ex: GitHub)

Le frontend (composant <app-tech-logo>) lit ce format et charge le SVG depuis le CDN Devicon.
Si un nom n'est pas dans le catalogue, on tente quand même un « slug deviné » (le nom
sans espaces ni symboles) : Devicon suit cette convention pour environ 600 logos.
"""
import re

DEVICON_VERSION = 'v2.16.0'
DEVICON_BASE = f'https://cdn.jsdelivr.net/gh/devicons/devicon@{DEVICON_VERSION}/icons'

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

# Nom affiché ; catégorie ; logo(s) ; alias (séparés par des virgules)
# Les alias sont comparés après normalisation (minuscules, sans espaces ni symboles).
_TABLE = """
JavaScript ; languages ; javascript:original ; js, ecmascript, es6
TypeScript ; languages ; typescript:original ; ts
Python ; languages ; python:original ; py, python3
Java ; languages ; java:original ; jdk, openjdk
C ; languages ; c:original ; langagec, clang
C++ ; languages ; cplusplus:original ; cpp
C# ; languages ; csharp:original ; cs
Go ; languages ; go:original ; golang
Rust ; languages ; rust:original!light ;
PHP ; languages ; php:original ;
Dart ; languages ; dart:original ;
Kotlin ; languages ; kotlin:original ;
Swift ; languages ; swift:original ;
Ruby ; languages ; ruby:original ;
R ; languages ; r:original ; rlang, langager
Bash ; languages ; bash:original!light ; shell, sh, zsh
PowerShell ; languages ; powershell:original ;
HTML5 ; frontend ; html5:original ; html
CSS3 ; frontend ; css3:original ; css
React ; frontend ; react:original ; reactjs, reactjsx
Angular ; frontend ; angular:plain|angularjs:plain|angularjs:original ; angularjs, angular2, angularcli
Vue.js ; frontend ; vuejs:original ; vue, vue3
Svelte ; frontend ; svelte:original ; sveltekit
Next.js ; frontend ; nextjs:original!light ; next
Nuxt.js ; frontend ; nuxtjs:original ; nuxt
Tailwind CSS ; frontend ; tailwindcss:original ; tailwind
Bootstrap ; frontend ; bootstrap:original ; bootstrap5
Sass ; frontend ; sass:original ; scss
jQuery ; frontend ; jquery:original ;
Material UI ; frontend ; materialui:original ; mui
Redux ; frontend ; redux:original ; reduxtoolkit
Vite ; frontend ; vitejs:original ; vite
Webpack ; frontend ; webpack:original ;
Django ; backend ; django:plain!light ; djangorestframework, drf, djangorest, restframework
Flask ; backend ; flask:original!light ;
FastAPI ; backend ; fastapi:original ;
Node.js ; backend ; nodejs:original ; node
Express ; backend ; express:original!light ; expressjs
NestJS ; backend ; nestjs:original ; nest
Spring ; backend ; spring:original ; springboot
Laravel ; backend ; laravel:original ;
Symfony ; backend ; symfony:original!light ;
.NET ; backend ; dotnetcore:original ; dotnet, dotnetcore, aspnet, aspnetcore, aspdotnet
Ruby on Rails ; backend ; rails:original ; rails, ror
GraphQL ; backend ; graphql:plain ; apollo
PostgreSQL ; database ; postgresql:original ; postgres, psql, postgis
MySQL ; database ; mysql:original ;
SQLite ; database ; sqlite:original ;
MongoDB ; database ; mongodb:original ; mongo
Redis ; database ; redis:original ;
Firebase ; database ; firebase:plain ; firestore
Supabase ; database ; supabase:original ;
MariaDB ; database ; mariadb:original ;
SQL Server ; database ; microsoftsqlserver:plain ; mssql, sqlserver
Oracle ; database ; oracle:original ;
Flutter ; mobile ; flutter:original ;
Android ; mobile ; android:original ; androidsdk
Android Studio ; mobile ; androidstudio:original ;
React Native ; mobile ; react:original ; reactnative
TensorFlow ; data_ai ; tensorflow:original ; tf
PyTorch ; data_ai ; pytorch:original ; torch
Keras ; data_ai ; keras:original ;
Scikit-learn ; data_ai ; scikitlearn:original ; sklearn
Pandas ; data_ai ; pandas:original!light ;
NumPy ; data_ai ; numpy:original ;
Matplotlib ; data_ai ; matplotlib:original ;
OpenCV ; data_ai ; opencv:original ;
Jupyter ; data_ai ; jupyter:original ; jupyternotebook, notebook
Docker ; devops ; docker:original ; dockercompose
Kubernetes ; devops ; kubernetes:original ; k8s
Git ; devops ; git:original ;
GitHub ; devops ; github:original!light ;
GitLab ; devops ; gitlab:original ;
Bitbucket ; devops ; bitbucket:original ;
GitHub Actions ; devops ; githubactions:original ; actions
Linux ; devops ; linux:original!light ;
Ubuntu ; devops ; ubuntu:original ;
Nginx ; devops ; nginx:original ;
Vercel ; devops ; vercel:original!light ;
Netlify ; devops ; netlify:original ;
Heroku ; devops ; heroku:original ;
AWS ; devops ; amazonwebservices:original|amazonwebservices:plain-wordmark ; amazon, amazonwebservices
Google Cloud ; devops ; googlecloud:original ; gcp
Azure ; devops ; azure:original ; microsoftazure
DigitalOcean ; devops ; digitalocean:original ;
Cloudflare ; devops ; cloudflare:original ;
Terraform ; devops ; terraform:original ;
Ansible ; devops ; ansible:original ;
Figma ; design ; figma:original ;
Photoshop ; design ; photoshop:original ; adobephotoshop
Illustrator ; design ; illustrator:original ; adobeillustrator
Adobe XD ; design ; xd:original ; xd
Blender ; design ; blender:original ;
VS Code ; tools ; vscode:original ; visualstudiocode
Postman ; tools ; postman:original ;
Jira ; tools ; jira:original ;
Slack ; tools ; slack:original ;
Trello ; tools ; trello:original ;
Notion ; tools ; notion:original!light ;
npm ; tools ; npm:original-wordmark ; npmjs
Yarn ; tools ; yarn:original ;
PyCharm ; tools ; pycharm:original!light ;
IntelliJ IDEA ; tools ; intellij:original!light ; intellijidea, idea
Markdown ; tools ; markdown:original!light ; md
Selenium ; tools ; selenium:original ;
Jest ; tools ; jest:original ;
Pytest ; tools ; pytest:original ;
"""


def normalize(text: str) -> str:
    """'React js' → 'reactjs' ; 'C++' → 'cplusplus' ; 'C#' → 'csharp' ; '.NET' → 'dotnet'."""
    s = (text or '').lower().strip()
    s = s.replace('c++', 'cplusplus').replace('c#', 'csharp').replace('.net', 'dotnet')
    return re.sub(r'[^a-z0-9]', '', s)


def _build_index() -> dict:
    index = {}
    for line in _TABLE.strip().splitlines():
        name, category, icon, aliases = [part.strip() for part in line.split(';')]
        entry = {'name': name, 'category': category, 'icon': icon}
        keys = {normalize(name)} | {normalize(a) for a in aliases.split(',') if a.strip()}
        for key in keys:
            if key:
                index.setdefault(key, entry)
    return index


_INDEX = _build_index()

_SPLIT_RE = re.compile(r'\s*(?:/|,|;|&|\+|\bet\b|\band\b)\s*', re.IGNORECASE)
# Suffixes qu'on retire quand le nom complet est inconnu : « expressjs » → « express ».
_NOISE_SUFFIXES = ('framework', 'api', 'rest', 'lang', 'language', 'library', 'js', 'jsx')


def _lookup(token: str):
    key = normalize(token)
    if not key:
        return None
    if key in _INDEX:
        return _INDEX[key]
    for suffix in _NOISE_SUFFIXES:
        if key.endswith(suffix) and len(key) > len(suffix) + 1 and key[: -len(suffix)] in _INDEX:
            return _INDEX[key[: -len(suffix)]]
    return None


def detect(name: str) -> dict:
    """
    Retourne {found, name, icon, category} pour un nom de compétence saisi librement.

    - Nom connu                 → logo + catégorie du catalogue.
    - « HTML/CSS », « A & B »   → on cherche chaque morceau ; les logos sont concaténés.
    - Nom inconnu               → found=False, `icon` = slug deviné (le front essaie, sinon initiales).
    """
    name = (name or '').strip()
    hit = _lookup(name)
    if hit:
        return {'found': True, 'name': hit['name'], 'icon': hit['icon'], 'category': hit['category']}

    parts = [p for p in _SPLIT_RE.split(name) if p]
    if len(parts) > 1:
        hits, seen = [], set()
        for part in parts:
            h = _lookup(part)
            if h and h['icon'] not in seen:
                seen.add(h['icon'])
                hits.append(h)
        if hits:
            # Un framework l'emporte sur un langage : « Python / Django » → backend.
            categories = [h['category'] for h in hits]
            category = next((c for c in categories if c != 'languages'), categories[0])
            return {
                'found': True,
                'name': name,
                'icon': ','.join(h['icon'] for h in hits[:3]),
                'category': category,
            }

    return {'found': False, 'name': name, 'icon': normalize(name), 'category': 'other'}


def primary_logo_url(icon: str) -> str:
    """URL du premier logo (aperçu dans l'admin Django)."""
    first = (icon or '').split(',')[0].split('!')[0].split('|')[0].strip()
    if not first:
        return ''
    slug, _, variant = first.partition(':')
    return f'{DEVICON_BASE}/{slug}/{slug}-{variant or "original"}.svg'
