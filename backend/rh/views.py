from rest_framework.viewsets import ModelViewSet

from core.permissions import IsDirectionOrReadOnly, IsDirectionOrRH, get_personnel, is_direction

from .models import CongeAbsence, Contrat, EnseignantMatiere, EvaluationPersonnel, Personnel, Poste
from .serializers import (
    CongeAbsenceSerializer,
    ContratSerializer,
    EnseignantMatiereSerializer,
    EvaluationPersonnelSerializer,
    PersonnelSerializer,
    PosteSerializer,
)


class PosteViewSet(ModelViewSet):
    queryset = Poste.objects.all()
    serializer_class = PosteSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["type"]
    search_fields = ["intitule"]


class PersonnelViewSet(ModelViewSet):
    """Chaque membre du personnel peut lire sa propre fiche ; la direction gère tout."""

    serializer_class = PersonnelSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["poste", "statut", "sexe"]
    search_fields = ["nom", "prenom", "matricule_rh", "email"]

    def get_queryset(self):
        user = self.request.user
        qs = Personnel.objects.select_related("poste")
        if is_direction(user):
            return qs
        personnel = get_personnel(user)
        return qs.filter(id_personnel=personnel.id_personnel) if personnel else qs.none()


class ContratViewSet(ModelViewSet):
    """Données salariales — strictement réservées à la direction."""

    queryset = Contrat.objects.select_related("personnel")
    serializer_class = ContratSerializer
    permission_classes = [IsDirectionOrRH]
    filterset_fields = ["personnel", "type_contrat", "est_actif"]


class CongeAbsenceViewSet(ModelViewSet):
    serializer_class = CongeAbsenceSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["personnel", "type", "statut"]

    def get_queryset(self):
        user = self.request.user
        qs = CongeAbsence.objects.select_related("personnel", "approbateur")
        if is_direction(user):
            return qs
        personnel = get_personnel(user)
        return qs.filter(personnel=personnel) if personnel else qs.none()


class EnseignantMatiereViewSet(ModelViewSet):
    queryset = EnseignantMatiere.objects.select_related("personnel", "matiere", "niveau")
    serializer_class = EnseignantMatiereSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["personnel", "matiere", "niveau"]


class EvaluationPersonnelViewSet(ModelViewSet):
    """Évaluations RH — réservées à la direction (y compris en lecture, données sensibles)."""

    queryset = EvaluationPersonnel.objects.select_related("personnel", "evaluateur")
    serializer_class = EvaluationPersonnelSerializer
    permission_classes = [IsDirectionOrRH]
    filterset_fields = ["personnel", "annee"]
