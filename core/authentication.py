from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ExpiringTokenAuthentication(TokenAuthentication):
    """
    Token DRF classique, mais qui expire après TOKEN_TTL_DAYS jours (14 par défaut).
    Si ton téléphone ou ton PC est volé, la session ne reste pas ouverte indéfiniment.
    """

    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)
        ttl = timedelta(days=getattr(settings, 'TOKEN_TTL_DAYS', 14))
        if timezone.now() - token.created > ttl:
            token.delete()
            raise AuthenticationFailed('Session expirée, reconnecte-toi.')
        return user, token
