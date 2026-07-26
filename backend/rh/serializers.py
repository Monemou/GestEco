from rest_framework import serializers

from core.drf_mixins import ModelCleanValidateMixin

from .models import CongeAbsence, Contrat, EnseignantMatiere, EvaluationPersonnel, Personnel, Poste


class PosteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Poste
        fields = "__all__"


class PersonnelSerializer(serializers.ModelSerializer):
    poste_intitule = serializers.CharField(source="poste.intitule", read_only=True)
    poste_type = serializers.CharField(source="poste.type", read_only=True)

    class Meta:
        model = Personnel
        fields = "__all__"


class PersonnelLightSerializer(serializers.ModelSerializer):
    """Version publique minimale (utilisée pour désigner un enseignant/organisateur ailleurs)."""

    class Meta:
        model = Personnel
        fields = ["id_personnel", "nom", "prenom", "poste"]


class ContratSerializer(ModelCleanValidateMixin, serializers.ModelSerializer):
    class Meta:
        model = Contrat
        fields = "__all__"


class CongeAbsenceSerializer(ModelCleanValidateMixin, serializers.ModelSerializer):
    class Meta:
        model = CongeAbsence
        fields = "__all__"


class EnseignantMatiereSerializer(serializers.ModelSerializer):
    matiere_libelle = serializers.CharField(source="matiere.libelle", read_only=True)

    class Meta:
        model = EnseignantMatiere
        fields = "__all__"


class EvaluationPersonnelSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvaluationPersonnel
        fields = "__all__"
