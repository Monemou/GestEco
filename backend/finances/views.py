from rest_framework.viewsets import ModelViewSet

from core.permissions import IsDirectionOrCaissier, IsDirectionOrReadOnly, eleves_of_user, is_any_staff_member

from .models import Budget, Depense, FraisScolarite, Paiement, RemiseBourse
from .serializers import BudgetSerializer, DepenseSerializer, FraisScolariteSerializer, PaiementSerializer, RemiseBourseSerializer


class FraisScolariteViewSet(ModelViewSet):
    queryset = FraisScolarite.objects.select_related("niveau", "annee")
    serializer_class = FraisScolariteSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["niveau", "annee", "type_frais"]


class PaiementViewSet(ModelViewSet):
    """
    - Direction / caissier : accès complet (le caissier est déduit automatiquement à la création).
    - Parent / élève : lecture seule de leurs propres paiements (suivi du compte scolarité).
    """

    serializer_class = PaiementSerializer
    permission_classes = [IsDirectionOrCaissier]
    filterset_fields = ["eleve", "frais", "mode_paiement", "statut"]
    search_fields = ["numero_recu"]

    def get_queryset(self):
        user = self.request.user
        qs = Paiement.objects.select_related("eleve", "frais", "caissier")
        if is_any_staff_member(user):
            return qs
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user))


class RemiseBourseViewSet(ModelViewSet):
    serializer_class = RemiseBourseSerializer
    permission_classes = [IsDirectionOrCaissier]
    filterset_fields = ["eleve", "annee", "type", "est_active"]

    def get_queryset(self):
        user = self.request.user
        qs = RemiseBourse.objects.select_related("eleve", "annee")
        if is_any_staff_member(user):
            return qs
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user))


class DepenseViewSet(ModelViewSet):
    """Dépenses de l'établissement — réservées au personnel (pas de visibilité parents/élèves)."""

    queryset = Depense.objects.select_related("responsable", "annee")
    serializer_class = DepenseSerializer
    permission_classes = [IsDirectionOrCaissier]
    filterset_fields = ["categorie", "statut", "annee"]


class BudgetViewSet(ModelViewSet):
    queryset = Budget.objects.select_related("annee")
    serializer_class = BudgetSerializer
    permission_classes = [IsDirectionOrCaissier]
    filterset_fields = ["annee", "categorie"]
