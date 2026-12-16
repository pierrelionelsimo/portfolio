# Corrections & mises à jour à appliquer sur `portfolio-backend`

Ton backend Django (proposé par l'autre IA) fonctionne bien dans l'ensemble. Voici
les **modifications à copier** dans ton projet existant.

## 1. Logos officiels à la place des emojis

- Remplace ton `core/models.py` par **`models.py`** de ce dossier (seul changement :
  le `help_text` du champ `icon` documente maintenant les classes Devicon au lieu des emojis).
- Copie **`seed_devicon.py`** à la racine de ton projet Django (à côté de ton `seed.py`
  existant) et lance :
  ```bash
  python seed_devicon.py
  ```
  Ça met à jour uniquement le champ `icon` de tes 9 compétences existantes (par nom),
  sans toucher à tes projets.

Le frontend Angular charge la librairie **Devicon** via CDN (`src/index.html`) et
affiche directement les classes stockées en base — aucune image à héberger toi-même.

## 2. Corrections apportées (bugs potentiels dans la proposition initiale)

| Fichier | Problème | Correction |
|---|---|---|
| `core/views.py` | Pas de `permission_classes` explicite → si jamais `DEFAULT_PERMISSION_CLASSES` est restreint un jour dans `settings.py`, tes endpoints publics (skills, projects) se bloqueraient silencieusement en 401/403. | Ajout de `permission_classes = [AllowAny]` sur les 3 vues. |
| `core/views.py` | Le formulaire de contact n'avait aucune protection anti-spam. | Ajout de `AnonRateThrottle` (5 messages/heure/IP, configurable). |
| `core/admin.py` | N'importe qui avec accès admin pouvait créer un `ContactMessage` factice depuis l'admin. | `has_add_permission` désactivée : les messages ne peuvent venir que du formulaire public. |
| `config/settings.py` | `CORS_ALLOWED_ORIGINS` ne prévoyait pas l'URL de prod (Vercel). | Voir `settings_additions.py` — pense à décommenter et renseigner ton URL Vercel une fois déployé. |

Copie `core/admin.py` et `core/views.py` de ce dossier par-dessus les tiens, et
ajoute le contenu de `settings_additions.py` dans ton `config/settings.py`.

## 3. Fichiers de ce dossier

```
backend-updates/
  models.py               -> remplace core/models.py
  admin.py                -> remplace core/admin.py
  views.py                -> remplace core/views.py
  seed_devicon.py          -> à exécuter une fois (met à jour les icônes)
  settings_additions.py    -> extraits à coller dans config/settings.py
```

Rien d'autre ne change : tes `serializers.py` et `config/urls.py` restent identiques.
