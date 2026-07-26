from rest_framework_simplejwt.authentication import JWTAuthentication as BaseJWTAuthentication

from .middleware import set_current_user


class JWTAuthentication(BaseJWTAuthentication):
    """
    Étend l'authentification JWT standard pour mémoriser l'utilisateur courant
    dans un thread-local, exploité par le journal d'activité (core/signals.py)
    afin de savoir QUI a déclenché une création/modification/suppression — les
    signaux Django (post_save/post_delete) n'ont pas accès à la requête HTTP,
    ce thread-local est le pont entre les deux.
    """

    def authenticate(self, request):
        result = super().authenticate(request)
        if result is not None:
            user, _token = result
            set_current_user(user)
        return result
