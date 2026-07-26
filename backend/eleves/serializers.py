from rest_framework import serializers

from core.drf_mixins import ModelCleanValidateMixin

from .models import Classe, Eleve, Inscription, ParentTuteur


class ClasseSerializer(serializers.ModelSerializer):
    niveau_libelle = serializers.CharField(source="niveau.libelle", read_only=True)
    filiere_code = serializers.CharField(source="filiere.code", read_only=True, default=None)
    effectif_actuel = serializers.SerializerMethodField()

    class Meta:
        model = Classe
        fields = "__all__"

    def get_effectif_actuel(self, obj):
        return obj.inscriptions.filter(statut=Inscription.Statut.VALIDEE).count()


class ParentTuteurSerializer(serializers.ModelSerializer):
    lien_parente_display = serializers.CharField(source="get_lien_parente_display", read_only=True)

    class Meta:
        model = ParentTuteur
        fields = "__all__"


class EleveSerializer(serializers.ModelSerializer):
    niveau_libelle = serializers.CharField(source="niveau.libelle", read_only=True)
    parents = ParentTuteurSerializer(many=True, read_only=True)

    class Meta:
        model = Eleve
        fields = "__all__"


class EleveLightSerializer(serializers.ModelSerializer):
    """Version allégée, utilisée en imbrication dans d'autres endpoints (paiements, notes...)."""

    class Meta:
        model = Eleve
        fields = ["id_eleve", "nom", "prenom", "matricule", "niveau"]


class InscriptionSerializer(ModelCleanValidateMixin, serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.__str__", read_only=True)
    classe_libelle = serializers.CharField(source="classe.libelle", read_only=True)

    class Meta:
        model = Inscription
        fields = "__all__"
