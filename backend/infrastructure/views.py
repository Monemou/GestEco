from rest_framework.viewsets import ModelViewSet

from core.permissions import IsDirectionOrReadOnly, IsStaffOrReadOnly, eleves_of_user, is_any_staff_member

from .models import CantineInscription, CantineMenu, EleveTransport, Maintenance, Transport
from .serializers import (
    CantineInscriptionSerializer,
    CantineMenuSerializer,
    EleveTransportSerializer,
    MaintenanceSerializer,
    TransportSerializer,
)


class MaintenanceViewSet(ModelViewSet):
    """Réservé au personnel (aucune visibilité parents/élèves)."""

    queryset = Maintenance.objects.select_related("salle", "responsable")
    serializer_class = MaintenanceSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["type", "statut", "salle"]


class CantineMenuViewSet(ModelViewSet):
    """Les menus sont publics (lecture) pour informer les familles."""

    queryset = CantineMenu.objects.all()
    serializer_class = CantineMenuSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["date_menu", "type_repas"]


class CantineInscriptionViewSet(ModelViewSet):
    serializer_class = CantineInscriptionSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["annee", "regime", "est_active"]

    def get_queryset(self):
        user = self.request.user
        qs = CantineInscription.objects.select_related("eleve", "annee")
        if is_any_staff_member(user):
            return qs
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user))


class TransportViewSet(ModelViewSet):
    """Les lignes sont publiques (lecture) pour que les familles choisissent une ligne."""

    queryset = Transport.objects.select_related("chauffeur")
    serializer_class = TransportSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["est_actif", "chauffeur"]


class EleveTransportViewSet(ModelViewSet):
    serializer_class = EleveTransportSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["transport", "annee"]

    def get_queryset(self):
        user = self.request.user
        qs = EleveTransport.objects.select_related("eleve", "transport", "annee")
        if is_any_staff_member(user):
            return qs
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user))
