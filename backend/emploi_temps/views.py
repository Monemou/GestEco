from rest_framework.viewsets import ModelViewSet

from core.permissions import IsEnseignantOrDirection

from .models import Creneau, EmploiTemps, Remplacement, VacationSalle
from .serializers import CreneauSerializer, EmploiTempsSerializer, RemplacementSerializer, VacationSalleSerializer


class EmploiTempsViewSet(ModelViewSet):
    """Lecture ouverte à tous les authentifiés (élèves/parents consultent l'EDT de leur classe)."""

    queryset = EmploiTemps.objects.select_related("classe", "annee").prefetch_related("creneaux")
    serializer_class = EmploiTempsSerializer
    permission_classes = [IsEnseignantOrDirection]
    filterset_fields = ["classe", "annee", "est_actif"]


class CreneauViewSet(ModelViewSet):
    queryset = Creneau.objects.select_related("edt", "matiere", "enseignant", "salle")
    serializer_class = CreneauSerializer
    permission_classes = [IsEnseignantOrDirection]
    filterset_fields = ["edt", "matiere", "enseignant", "salle", "jour"]


class RemplacementViewSet(ModelViewSet):
    queryset = Remplacement.objects.select_related("creneau", "remplacant")
    serializer_class = RemplacementSerializer
    permission_classes = [IsEnseignantOrDirection]
    filterset_fields = ["creneau", "remplacant", "est_confirme"]


class VacationSalleViewSet(ModelViewSet):
    queryset = VacationSalle.objects.select_related("salle", "evenement")
    serializer_class = VacationSalleSerializer
    permission_classes = [IsEnseignantOrDirection]
    filterset_fields = ["salle", "evenement"]
