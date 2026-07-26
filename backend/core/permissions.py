"""
Système de rôles de l'application, dérivé des profils liés à l'utilisateur
(Personnel / Eleve / ParentTuteur) plutôt que d'un champ 'role' séparé —
un compte utilisateur EST un Personnel, un Eleve ou un ParentTuteur (ou aucun
des trois pour un compte technique / direction pure via is_staff).
"""
from rest_framework.permissions import SAFE_METHODS, BasePermission


def get_personnel(user):
    return getattr(user, "personnel", None)


def get_eleve_profile(user):
    return getattr(user, "eleve", None)


def get_parent_profiles(user):
    """
    Un compte parent peut être lié à PLUSIEURS fiches ParentTuteur (une par enfant
    scolarisé). Renvoie un queryset (vide si non authentifié ou sans profil parent).
    """
    from eleves.models import ParentTuteur  # import différé : évite l'import circulaire au chargement

    if not user or not getattr(user, "is_authenticated", False):
        return ParentTuteur.objects.none()
    return ParentTuteur.objects.filter(user=user)


def is_direction(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    personnel = get_personnel(user)
    return bool(personnel and personnel.poste.type == "direction")


def is_enseignant(user):
    personnel = get_personnel(user)
    return bool(personnel and personnel.poste.type == "enseignant")


def is_personnel_administratif(user):
    personnel = get_personnel(user)
    return bool(personnel and personnel.poste.type == "administratif")


def is_any_staff_member(user):
    """Direction, enseignant, ou personnel administratif : a une fiche Personnel."""
    return bool(get_personnel(user)) or is_direction(user)


def is_parent(user):
    return get_parent_profiles(user).exists()


def is_eleve(user):
    return bool(get_eleve_profile(user))


def eleves_of_user(user):
    """
    Retourne les IDs des élèves auxquels l'utilisateur a un accès légitime en lecture.
    Un élève voit sa propre fiche ; un parent voit TOUS les enfants liés à son compte
    (une famille peut avoir plusieurs enfants scolarisés, chacun avec sa propre fiche
    ParentTuteur partageant le même compte 'user').
    """
    if is_eleve(user):
        return [get_eleve_profile(user).id_eleve]
    parents = get_parent_profiles(user)
    if parents.exists():
        return list(parents.values_list("eleve_id", flat=True))
    return []


def is_full_staff(user):
    """
    Direction ou personnel administratif : accès complet aux données élèves.
    IMPORTANT : un enseignant N'EST PAS un "full staff" pour les données élèves —
    voir eleves_scope_enseignant(), qui le restreint à ses propres classes.
    """
    return is_direction(user) or is_personnel_administratif(user)


def classes_enseignees(user):
    """
    IDs des classes où ce membre du personnel intervient : soit comme enseignant
    principal, soit via au moins un créneau de son emploi du temps.
    """
    personnel = get_personnel(user)
    if not personnel:
        return []
    from eleves.models import Classe  # import différé : évite l'import circulaire au chargement
    from emploi_temps.models import Creneau

    ids_principal = list(Classe.objects.filter(enseignant_principal=personnel).values_list("id_classe", flat=True))
    ids_creneaux = list(Creneau.objects.filter(enseignant=personnel).values_list("edt__classe_id", flat=True))
    return list(set(ids_principal + ids_creneaux))


def eleves_scope_enseignant(user):
    """
    IDs des élèves inscrits (statut validée) dans une classe où cet enseignant
    intervient. Un enseignant ne doit voir/noter que les élèves de ses propres
    classes — celles où il donne cours, ou dont il est l'enseignant principal.
    """
    from eleves.models import Inscription  # import différé : évite l'import circulaire au chargement

    classe_ids = classes_enseignees(user)
    if not classe_ids:
        return []
    return list(
        Inscription.objects.filter(classe_id__in=classe_ids, statut=Inscription.Statut.VALIDEE)
        .values_list("eleve_id", flat=True)
        .distinct()
    )


def eleves_scope_for_staff(user):
    """
    Portée élèves adaptée au rôle du membre du personnel connecté :
    - Direction / administratif : None → signifie "aucune restriction" (accès complet).
    - Enseignant : restreint à ses classes (voir eleves_scope_enseignant).
    Les vues appelantes traitent `None` comme "pas de filtre à appliquer".
    """
    if is_full_staff(user):
        return None
    if is_enseignant(user):
        return eleves_scope_enseignant(user)
    return []


class IsDirectionOrReadOnly(BasePermission):
    """Lecture pour tout utilisateur authentifié ; écriture réservée à la direction/admin."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return is_direction(request.user)


class IsStaffOrReadOnly(BasePermission):
    """Lecture pour tout utilisateur authentifié ; écriture réservée au personnel (direction, RH, enseignant, admin)."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return is_any_staff_member(request.user)


class IsDirectionOrRH(BasePermission):
    """Réservé aux données RH sensibles (contrats, salaires, évaluations) : direction uniquement."""

    def has_permission(self, request, view):
        return is_direction(request.user)


class IsEnseignantOrDirection(BasePermission):
    """Saisie des notes/absences : enseignants et direction. Lecture élargie via get_queryset des vues."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return is_direction(request.user) or is_enseignant(request.user)


class IsDirectionOrCaissier(BasePermission):
    """Finances : direction et personnel administratif (caissiers/comptables) peuvent écrire."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return is_direction(request.user) or is_personnel_administratif(request.user)


class IsOwnPersonnelRecordOrStaff(BasePermission):
    """Un membre du personnel peut voir/modifier sa propre fiche ; la direction voit tout."""

    def has_object_permission(self, request, view, obj):
        if is_direction(request.user):
            return True
        personnel = get_personnel(request.user)
        return bool(personnel and obj.id_personnel == personnel.id_personnel) and request.method in SAFE_METHODS
