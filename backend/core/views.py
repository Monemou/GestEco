from django.contrib.auth.models import User
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from .models import AnneeScolaire, Filiere, JournalActivite, Niveau, Salle
from .permissions import IsDirectionOrReadOnly, IsDirectionOrRH
from .serializers import (
    AnneeScolaireSerializer,
    FiliereSerializer,
    JournalActiviteSerializer,
    NiveauSerializer,
    SalleSerializer,
    UserSerializer,
)


class AnneeScolaireViewSet(ModelViewSet):
    queryset = AnneeScolaire.objects.all()
    serializer_class = AnneeScolaireSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["est_courante"]
    search_fields = ["libelle"]


class NiveauViewSet(ModelViewSet):
    queryset = Niveau.objects.all()
    serializer_class = NiveauSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["cycle"]
    search_fields = ["libelle"]


class FiliereViewSet(ModelViewSet):
    queryset = Filiere.objects.all()
    serializer_class = FiliereSerializer
    permission_classes = [IsDirectionOrReadOnly]
    search_fields = ["code", "libelle"]


class SalleViewSet(ModelViewSet):
    queryset = Salle.objects.all()
    serializer_class = SalleSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["type", "batiment", "est_active"]
    search_fields = ["nom"]


class JournalActiviteViewSet(ReadOnlyModelViewSet):
    """Journal d'activité — lecture seule, réservé à la direction. Alimenté
    automatiquement par les signaux (core/signals.py), jamais par écriture directe."""

    queryset = JournalActivite.objects.select_related("utilisateur")
    serializer_class = JournalActiviteSerializer
    permission_classes = [IsDirectionOrRH]
    filterset_fields = ["action", "modele", "utilisateur"]
    search_fields = ["objet_repr"]


class UserViewSet(ModelViewSet):
    """Gestion des comptes de connexion — création et attribution de privilège
    (via le lien vers un profil Personnel/Eleve/ParentTuteur). Réservé à la direction."""

    queryset = User.objects.select_related("personnel__poste", "eleve").prefetch_related("parent_tuteur_liens__eleve")
    serializer_class = UserSerializer
    permission_classes = [IsDirectionOrRH]
    search_fields = ["username", "email"]
    filterset_fields = ["is_active"]
