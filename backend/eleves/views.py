from rest_framework.viewsets import ModelViewSet

from core.permissions import (
    IsDirectionOrReadOnly,
    IsStaffOrReadOnly,
    eleves_of_user,
    eleves_scope_for_staff,
    is_any_staff_member,
    is_direction,
    is_full_staff,
)

from .models import Classe, Eleve, Inscription, ParentTuteur
from .serializers import ClasseSerializer, EleveSerializer, InscriptionSerializer, ParentTuteurSerializer


class ClasseViewSet(ModelViewSet):
    queryset = Classe.objects.select_related("niveau", "filiere", "salle", "enseignant_principal")
    serializer_class = ClasseSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["niveau", "filiere", "salle", "enseignant_principal"]
    search_fields = ["libelle"]


class EleveViewSet(ModelViewSet):
    """
    - Direction / personnel administratif : accès complet.
    - Enseignant : restreint aux élèves de ses propres classes (voir
      eleves_scope_for_staff — cours donnés ou classe dont il est principal).
    - Parent / élève : lecture limitée à leur(s) propre(s) fiche(s).
    """

    serializer_class = EleveSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["niveau", "statut", "sexe"]
    search_fields = ["nom", "prenom", "matricule"]

    def get_queryset(self):
        user = self.request.user
        qs = Eleve.objects.select_related("niveau").prefetch_related("parents")
        if is_any_staff_member(user):
            scope = eleves_scope_for_staff(user)
            return qs if scope is None else qs.filter(id_eleve__in=scope)
        return qs.filter(id_eleve__in=eleves_of_user(user))


class ParentTuteurViewSet(ModelViewSet):
    serializer_class = ParentTuteurSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["eleve", "lien_parente"]
    search_fields = ["nom", "prenom"]

    def get_queryset(self):
        user = self.request.user
        qs = ParentTuteur.objects.select_related("eleve")
        if is_any_staff_member(user):
            scope = eleves_scope_for_staff(user)
            return qs if scope is None else qs.filter(eleve__id_eleve__in=scope)
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user))


class InscriptionViewSet(ModelViewSet):
    serializer_class = InscriptionSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["classe", "annee_scolaire", "statut", "type_inscription"]

    def get_queryset(self):
        user = self.request.user
        qs = Inscription.objects.select_related("eleve", "classe", "annee_scolaire")
        if is_any_staff_member(user):
            scope = eleves_scope_for_staff(user)
            return qs if scope is None else qs.filter(eleve__id_eleve__in=scope)
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user))
