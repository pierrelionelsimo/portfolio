"""
Stockage des images sur Cloudinary (optionnel, activé seulement si CLOUDINARY_URL est défini).

Pourquoi : sur l'hébergement gratuit (Render), le disque est EFFACÉ à chaque redémarrage
ou déploiement. Sans stockage externe, les captures d'écran et certificats que tu envoies
depuis le site disparaîtraient. Cloudinary a une offre gratuite suffisante pour un portfolio.

Mise en place : voir docs/DEPLOIEMENT.md. Ce fichier n'est importé que si CLOUDINARY_URL existe.
"""
import base64
import mimetypes
import os
import uuid

from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible
from django.utils.text import slugify


@deconstructible
class CloudinaryMediaStorage(Storage):
    """Stockage média minimal : upload, URL publique, suppression."""

    def _save(self, name, content):
        import cloudinary.uploader  # import tardif : le SDK n'est requis qu'en production

        folder, _, filename = name.replace('\\', '/').rpartition('/')
        stem, ext = os.path.splitext(filename)
        public_id = f'{slugify(stem)[:40] or "image"}-{uuid.uuid4().hex[:8]}'

        content.seek(0)
        mime = mimetypes.guess_type(filename)[0] or 'image/webp'
        data_uri = f'data:{mime};base64,' + base64.b64encode(content.read()).decode('ascii')

        result = cloudinary.uploader.upload(
            data_uri,
            public_id=public_id,
            folder=folder or None,
            resource_type='image',
            overwrite=False,
        )
        # On stocke « dossier/identifiant.format » : suffisant pour reconstruire l'URL.
        return f"{result['public_id']}.{result.get('format') or ext.lstrip('.') or 'webp'}"

    def url(self, name):
        from cloudinary.utils import cloudinary_url

        public_id, _, fmt = name.rpartition('.')
        return cloudinary_url(public_id, format=fmt, secure=True)[0]

    def delete(self, name):
        import cloudinary.uploader

        try:
            cloudinary.uploader.destroy(name.rpartition('.')[0], resource_type='image')
        except Exception:  # un fichier déjà supprimé ne doit pas bloquer la suppression en base
            pass

    def exists(self, name):
        return False  # les identifiants sont rendus uniques dans _save()
