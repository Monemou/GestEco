from rest_framework import serializers

from .models import Budget, Depense, FraisScolarite, Paiement, RemiseBourse


class FraisScolariteSerializer(serializers.ModelSerializer):
    niveau_libelle = serializers.CharField(source="niveau.libelle", read_only=True)

    class Meta:
        model = FraisScolarite
        fields = "__all__"


class PaiementSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.__str__", read_only=True)
    frais_type = serializers.CharField(source="frais.type_frais", read_only=True)

    class Meta:
        model = Paiement
        fields = "__all__"
        read_only_fields = ["caissier", "numero_recu"]

    def create(self, validated_data):
        request = self.context["request"]
        personnel = getattr(request.user, "personnel", None)
        if personnel:
            validated_data["caissier"] = personnel
        return super().create(validated_data)


class RemiseBourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = RemiseBourse
        fields = "__all__"


class DepenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Depense
        fields = "__all__"


class BudgetSerializer(serializers.ModelSerializer):
    solde = serializers.SerializerMethodField()

    class Meta:
        model = Budget
        fields = "__all__"

    def get_solde(self, obj):
        return obj.montant_realise - obj.montant_prevu
