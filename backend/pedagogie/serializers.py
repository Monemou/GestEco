from rest_framework import serializers

from core.drf_mixins import EnseignantEleveScopeValidationMixin, ModelCleanValidateMixin

from .models import AbsenceEleve, Bulletin, Matiere, MatiereNiveauCoefficient, Note, PeriodeEval


class MatiereNiveauCoefficientSerializer(serializers.ModelSerializer):
    niveau_libelle = serializers.CharField(source="niveau.libelle", read_only=True)
    filiere_code = serializers.CharField(source="filiere.code", read_only=True, default=None)
    matiere_libelle = serializers.CharField(source="matiere.libelle", read_only=True)

    class Meta:
        model = MatiereNiveauCoefficient
        fields = "__all__"

    def validate(self, attrs):
        # DRF n'appelle pas Model.clean() automatiquement : on réplique ici la
        # vérification d'unicité pour le cas "sans filière" (non couvert par la
        # contrainte DB, qui ne s'applique que si filiere est renseignée).
        matiere = attrs.get("matiere", getattr(self.instance, "matiere", None))
        niveau = attrs.get("niveau", getattr(self.instance, "niveau", None))
        filiere = attrs.get("filiere", getattr(self.instance, "filiere", None))
        if filiere is None:
            qs = MatiereNiveauCoefficient.objects.filter(matiere=matiere, niveau=niveau, filiere__isnull=True)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    "Un coefficient existe déjà pour cette matière et ce niveau (sans filière)."
                )
        return attrs


class MatiereSerializer(ModelCleanValidateMixin, serializers.ModelSerializer):
    discipline_parente_libelle = serializers.CharField(source="discipline_parente.libelle", read_only=True, default=None)
    coefficients = MatiereNiveauCoefficientSerializer(many=True, read_only=True)
    disciplines = serializers.SerializerMethodField()

    class Meta:
        model = Matiere
        fields = "__all__"

    def get_disciplines(self, obj):
        return [{"id_matiere": d.id_matiere, "libelle": d.libelle, "code": d.code} for d in obj.disciplines.all()]


class PeriodeEvalSerializer(ModelCleanValidateMixin, serializers.ModelSerializer):
    annee_libelle = serializers.CharField(source="annee.libelle", read_only=True)

    class Meta:
        model = PeriodeEval
        fields = "__all__"


class NoteSerializer(EnseignantEleveScopeValidationMixin, serializers.ModelSerializer):
    matiere_libelle = serializers.CharField(source="matiere.libelle", read_only=True)
    eleve_nom = serializers.CharField(source="eleve.__str__", read_only=True)

    class Meta:
        model = Note
        fields = "__all__"
        read_only_fields = ["enseignant"]

    def create(self, validated_data):
        request = self.context["request"]
        personnel = getattr(request.user, "personnel", None)
        if not personnel:
            raise serializers.ValidationError(
                {"enseignant": "Votre compte n'est lié à aucune fiche Personnel — impossible d'enregistrer une note."}
            )
        validated_data["enseignant"] = personnel
        return super().create(validated_data)


class BulletinSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.__str__", read_only=True)

    class Meta:
        model = Bulletin
        fields = "__all__"


class AbsenceEleveSerializer(EnseignantEleveScopeValidationMixin, serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.__str__", read_only=True)

    class Meta:
        model = AbsenceEleve
        fields = "__all__"
