# Backend du portfolio — Django REST (v2)

API qui alimente le site : compétences, projets (avec plusieurs captures d'écran),
certifications, formulaire de contact, et connexion administrateur.

## Ce qui change dans cette version

| Sujet | Avant | Maintenant |
|---|---|---|
| Ajout d'une compétence | nom + classe Devicon + niveau + ordre | **nom + niveau**. Le logo officiel et la catégorie sont détectés tout seuls |
| Captures d'écran | 1 image (et des chemins cassés `images/xxx.PNG`) | **autant que tu veux** par projet, optimisées en WebP automatiquement |
| Certifications | n'existaient pas | modèle + API + admin (statut « obtenue » / « en cours », image du certificat, lien de vérification) |
| Connexion admin | token ignoré (403 à chaque ajout) | token valide **14 jours**, supprimé côté serveur à la déconnexion |
| Quotas anti-spam | 5 requêtes/heure pour TOUS les visiteurs | seulement sur le contact (5/h) et la connexion (10/h) |
| Admin Django | CSS absent | CSS chargé, formulaires en français, aperçu des logos |

## Mettre à jour ton backend actuel SANS perdre tes données

> ⚠️ Ne migre pas avant d'avoir aussi le nouveau frontend : l'ancien frontend ne connaît pas
> les nouveaux champs (`status`, `images`…).

1. **Sauvegarde** : copie `db.sqlite3` en `db.sqlite3.bak` (et le dossier `media/` s'il existe).
2. **Copie** le contenu de ce dossier PAR-DESSUS ton `portfolio-backend` (ne supprime pas ton `db.sqlite3`).
3. **Supprime les fichiers obsolètes** : le dossier `deploy/` (remplacé par `render.yaml` + `docs/`)
   et `core/README_BACKEND_UPDATES.md`.
4. Dans ton environnement virtuel :
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py makemigrations --check --dry-run   # doit répondre : No changes detected
   python manage.py test                               # optionnel : 12 tests
   python manage.py runserver
   ```
5. Vérifie : http://127.0.0.1:8000/api/skills/ → tes 9 compétences, chacune avec `icon` et `category`.

La migration `0004` convertit tes données : chaque compétence reçoit son logo + sa catégorie
(d'après son nom), chaque ancien « badge » devient un statut.

**Si une erreur survient** : remets `db.sqlite3.bak` en place et envoie-moi le message complet.

**Repartir de zéro** (si tu préfères) : supprime `db.sqlite3`, puis
`python manage.py migrate`, `python manage.py createsuperuser`, `python manage.py seed_portfolio`.

## Gérer le contenu

- **Depuis le site** : clique sur le « . » du pied de page, connecte-toi, puis ajoute / modifie / supprime
  compétences, projets, certifications directement sur les pages.
- **Depuis Django** : http://127.0.0.1:8000/admin/ (mêmes données, formulaires simplifiés).

## API

| Route | Accès | Rôle |
|---|---|---|
| `GET /api/skills/` `/api/projects/` `/api/certifications/` | public | lecture |
| `POST/PATCH/DELETE` sur ces routes | admin | écriture |
| `POST /api/projects/<id>/images/` | admin | ajoute des captures (multipart, champ `images`) |
| `POST /api/projects/<id>/images/reorder/` | admin | `{ "ids": [3,1,2] }` — la première = couverture |
| `PATCH/DELETE /api/project-images/<id>/` | admin | légende / suppression d'une capture |
| `GET /api/tech/detect/?name=React` | public | logo + catégorie détectés |
| `POST /api/auth/login/` · `GET /api/auth/me/` · `POST /api/auth/logout/` | — | session admin |
| `POST /api/contact/` | public | formulaire de contact (5/heure/IP) |

## Sécurité — à lire

- `db.sqlite3` contient les mots de passe (hachés) de tes comptes admin : **ne le pousse jamais sur GitHub**
  (le `.gitignore` fourni l'exclut). Si tu l'avais déjà poussé : `git rm --cached db.sqlite3`, puis **change
  tes mots de passe admin** et la `SECRET_KEY`.
- La clé secrète n'est plus écrite dans `settings.py` : variable d'environnement `DJANGO_SECRET_KEY` en production.
- Le logo « . » du site n'est pas un secret : la sécurité repose sur le token, vérifié par le serveur à chaque écriture.

## Déploiement

Voir `docs/DEPLOIEMENT.md` (Render + Vercel + Cloudinary pour que tes images ne disparaissent pas).
