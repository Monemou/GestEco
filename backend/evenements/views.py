from rest_framework.viewsets import ModelViewSet

from core.permissions import IsDirectionOrReadOnly, IsStaffOrReadOnly

from .models import Communication, Evenement, ParticipationEvenement
from .serializers import CommunicationSerializer, EvenementSerializer, ParticipationEvenementSerializer


class EvenementViewSet(ModelViewSet):
    """Lecture ouverte à tous les authentifiés ; création/édition réservée au personnel."""

    queryset = Evenement.objects.select_related("organisateur", "salle").prefetch_related("participations")
    serializer_class = EvenementSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["type", "statut", "public_cible"]
    search_fields = ["titre"]


class ParticipationEvenementViewSet(ModelViewSet):
    queryset = ParticipationEvenement.objects.select_related("evenement")
    serializer_class = ParticipationEvenementSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["evenement", "type_participant", "statut_participation"]


class CommunicationViewSet(ModelViewSet):
    """L'expéditeur est déduit automatiquement du compte connecté à la création."""

    queryset = Communication.objects.select_related("expediteur", "classe", "niveau", "evenement")
    serializer_class = CommunicationSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["canal", "statut", "destinataires"]
    search_fields = ["titre"]
