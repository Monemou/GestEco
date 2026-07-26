from rest_framework import serializers

from core.drf_mixins import ModelCleanValidateMixin

from .models import Creneau, EmploiTemps, Remplacement, VacationSalle


class CreneauSerializer(ModelCleanValidateMixin, serializers.ModelSerializer):
    matiere_libelle = serializers.CharField(source="matiere.libelle", read_only=True)
    enseignant_nom = serializers.CharField(source="enseignant.__str__", read_only=True)
    salle_nom = serializers.CharField(source="salle.nom", read_only=True)

    class Meta:
        model = Creneau
        fields = "__all__"


class EmploiTempsSerializer(serializers.ModelSerializer):
    classe_libelle = serializers.CharField(source="classe.libelle", read_only=True)
    creneaux = CreneauSerializer(many=True, read_only=True)

    class Meta:
        model = EmploiTemps
        fields = "__all__"


class RemplacementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Remplacement
        fields = "__all__"


class VacationSalleSerializer(serializers.ModelSerializer):
    class Meta:
        model = VacationSalle
        fields = "__all__"
