from rest_framework import serializers

from .models import Communication, Evenement, ParticipationEvenement


class EvenementSerializer(serializers.ModelSerializer):
    organisateur_nom = serializers.CharField(source="organisateur.__str__", read_only=True)
    places_restantes = serializers.SerializerMethodField()

    class Meta:
        model = Evenement
        fields = "__all__"

    def get_places_restantes(self, obj):
        if obj.capacite_max is None:
            return None
        return obj.capacite_max - obj.participations.filter(
            statut_participation__in=["inscrit", "présent"]
        ).count()


class ParticipationEvenementSerializer(serializers.ModelSerializer):
    evenement_titre = serializers.CharField(source="evenement.titre", read_only=True)

    class Meta:
        model = ParticipationEvenement
        fields = "__all__"


class CommunicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Communication
        fields = "__all__"
        read_only_fields = ["expediteur"]

    def create(self, validated_data):
        request = self.context["request"]
        personnel = getattr(request.user, "personnel", None)
        if personnel:
            validated_data["expediteur"] = personnel
        return super().create(validated_data)
