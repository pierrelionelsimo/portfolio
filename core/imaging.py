"""Optimisation des images envoyées depuis le site (captures d'écran, certificats)."""
import os
from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def optimize_image_field(field_file, max_side: int = 1600, quality: int = 82) -> None:
    """
    Si `field_file` vient d'être uploadé (pas encore enregistré), le redimensionne
    (1600 px maximum) et le convertit en WebP : une capture de 4 Mo devient ~150 Ko,
    donc des galeries qui s'ouvrent vite, même avec la connexion mobile.

    Les GIF animés et les fichiers atypiques sont laissés tels quels.
    """
    if not field_file or getattr(field_file, '_committed', True):
        return
    try:
        field_file.file.seek(0)
        img = Image.open(field_file.file)
        if getattr(img, 'is_animated', False):
            field_file.file.seek(0)
            return
        img = ImageOps.exif_transpose(img)
        img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGBA' if 'transparency' in img.info or img.mode in ('LA', 'PA') else 'RGB')
        buffer = BytesIO()
        img.save(buffer, format='WEBP', quality=quality, method=4)
    except Exception:  # fichier atypique : on garde l'original
        try:
            field_file.file.seek(0)
        except Exception:
            pass
        return
    stem = os.path.splitext(os.path.basename(field_file.name))[0] or 'image'
    field_file.save(f'{stem}.webp', ContentFile(buffer.getvalue()), save=False)
