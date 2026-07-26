from django.apps import apps
from django.db.models.signals import post_delete, post_save

from .middleware import get_current_user

# Apps métier suivies par le journal — on exclut volontairement les apps
# techniques (auth, sessions, contenttypes, admin, blacklist JWT...) dont les
# écritures internes (rotation de tokens, sessions) noieraient le journal sans
# valeur ajoutée pour "qui a fait quoi" du point de vue métier.
APPS_SUIVIES = {
    "core", "eleves", "rh", "finances", "pedagogie",
    "emploi_temps", "infrastructure", "evenements",
}

# Le journal ne se surveille pas lui-même (éviterait une récursion / du bruit).
MODELES_EXCLUS = {"JournalActivite"}


def _model_est_suivi(sender):
    app_label = sender._meta.app_label
    if app_label == "auth" and sender.__name__ == "User":
        # Cas particulier : la gestion des comptes est sensible et mérite d'être
        # tracée, contrairement au reste du module auth (tokens JWT, permissions...).
        return True
    return app_label in APPS_SUIVIES and sender.__name__ not in MODELES_EXCLUS


def _enregistrer(action, sender, instance):
    # Import différé : évite tout risque d'import circulaire au chargement des apps.
    from .models import JournalActivite

    utilisateur = get_current_user()
    JournalActivite.objects.create(
        utilisateur=utilisateur if (utilisateur and utilisateur.is_authenticated) else None,
        action=action,
        modele=f"{sender._meta.app_label}.{sender.__name__}",
        objet_id=str(instance.pk),
        objet_repr=str(instance)[:255],
    )


def on_post_save(sender, instance, created, **kwargs):
    if not _model_est_suivi(sender):
        return
    _enregistrer("création" if created else "modification", sender, instance)


def on_post_delete(sender, instance, **kwargs):
    if not _model_est_suivi(sender):
        return
    _enregistrer("suppression", sender, instance)


def connecter_signaux():
    """Connecte post_save/post_delete sur tous les modèles des apps métier suivies.
    Appelé une fois depuis AppConfig.ready() — voir core/apps.py."""
    for model in apps.get_models():
        if _model_est_suivi(model):
            post_save.connect(on_post_save, sender=model, dispatch_uid=f"journal_save_{model.__name__}")
            post_delete.connect(on_post_delete, sender=model, dispatch_uid=f"journal_delete_{model.__name__}")
