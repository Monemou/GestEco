import threading

_thread_locals = threading.local()


def get_current_user():
    return getattr(_thread_locals, "user", None)


def set_current_user(user):
    _thread_locals.user = user


class CurrentUserCleanupMiddleware:
    """
    Réinitialise l'utilisateur courant (thread-local) après chaque requête, pour
    éviter toute fuite d'identité entre requêtes sur un worker de serveur réutilisé
    (gunicorn/uwsgi en mode sync). L'utilisateur est renseigné plus tôt, au moment
    de l'authentification JWT — voir core/authentication.py — et non ici : avec
    l'auth JWT (sans session), `request.user` n'est pas encore résolu à ce stade
    du cycle middleware Django (l'authentification DRF se fait plus tard, dans la
    vue elle-même).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            response = self.get_response(request)
        finally:
            set_current_user(None)
        return response
