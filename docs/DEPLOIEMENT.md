# Déploiement — Render (backend) + Vercel (frontend) + Cloudinary (images)

## Pourquoi Cloudinary ?
Sur l'offre gratuite de Render, **le disque est effacé à chaque redémarrage ou déploiement**.
Les captures d'écran et certificats que tu envoies depuis le site disparaîtraient. Cloudinary (gratuit, sans
carte bancaire) les garde. Sans `CLOUDINARY_URL`, le backend stocke sur le disque : parfait en local, pas en production.

## 1. GitHub
```bash
cd portfolio-backend
git init && git add . && git commit -m "Backend portfolio v2"
```
Avant de pousser, vérifie que `db.sqlite3`, `.env` et `media/` n'apparaissent pas dans `git status` (le `.gitignore` les exclut).
Déjà poussés par le passé ? `git rm --cached db.sqlite3` puis change tes mots de passe admin.

## 2. Cloudinary
1. Crée un compte sur cloudinary.com.
2. Dashboard → *API Environment variable* → copie la valeur `cloudinary://…`. Garde-la pour l'étape 3.

## 3. Render
1. New + → **Blueprint** → choisis ton dépôt : Render lit `render.yaml` (service web + base PostgreSQL).
2. Renseigne les variables marquées « sync: false » :
   - `CLOUDINARY_URL` : la valeur de l'étape 2
   - `ADMIN_USERNAME` / `ADMIN_PASSWORD` : ton compte admin (créé automatiquement au démarrage, car l'offre
     gratuite n'a pas de terminal pour `createsuperuser`)
   - `CORS_ALLOWED_ORIGINS` : l'URL exacte de ton site Vercel (ex. `https://plsportfolio.vercel.app`)
3. Déploie. Test : `https://<ton-service>.onrender.com/api/projects/` doit répondre `[]`.
4. Données de départ (facultatif) : ajoute-les depuis le site une fois connecté, ou temporairement
   `python manage.py seed_portfolio &&` devant `gunicorn` dans `startCommand`, déploie une fois, puis retire-le.

## 4. Frontend (Vercel)
1. Dans `src/environments/environment.prod.ts`, mets l'URL Render : `https://<ton-service>.onrender.com/api`.
2. Pousse le frontend sur GitHub, importe-le dans Vercel (le `vercel.json` fourni gère le routage des pages).

## À savoir sur les offres gratuites
- Render gratuit **s'endort** après un moment sans visite : la première requête peut prendre 30 à 60 secondes
  (le site affiche un état de chargement avec un bouton « Réessayer »).
- Vérifie la politique actuelle de la base PostgreSQL gratuite de Render (durée de vie, sauvegardes) : si elle
  expire, passe à une offre payante ou exporte régulièrement tes données.
- Ce que je n'ai pas pu tester ici (pas d'accès réseau dans mon environnement) : le déploiement réel et l'envoi vers Cloudinary.
  Le code est écrit pour, mais fais un essai d'upload après le premier déploiement.
