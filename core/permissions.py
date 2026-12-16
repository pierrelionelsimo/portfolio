from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsStaffOrReadOnly(BasePermission):
    """
    Lecture (GET/HEAD/OPTIONS) : ouverte à tous — c'est le site public.
    Écriture (POST/PUT/PATCH/DELETE) : réservée à un compte administrateur (is_staff),
    c'est-à-dire toi, connecté via le « . » du pied de page.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return bool(user and user.is_authenticated and user.is_staff)
