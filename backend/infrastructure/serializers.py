from rest_framework import serializers

from .models import CantineInscription, CantineMenu, EleveTransport, Maintenance, Transport


class MaintenanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Maintenance
        fields = "__all__"


class CantineMenuSerializer(serializers.ModelSerializer):
    class Meta:
        model = CantineMenu
        fields = "__all__"


class CantineInscriptionSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.__str__", read_only=True)

    class Meta:
        model = CantineInscription
        fields = "__all__"


class TransportSerializer(serializers.ModelSerializer):
    chauffeur_nom = serializers.CharField(source="chauffeur.__str__", read_only=True)
    places_disponibles = serializers.SerializerMethodField()

    class Meta:
        model = Transport
        fields = "__all__"

    def get_places_disponibles(self, obj):
        return obj.capacite - obj.eleves_inscrits.count()


class EleveTransportSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.__str__", read_only=True)
    ligne = serializers.CharField(source="transport.ligne", read_only=True)

    class Meta:
        model = EleveTransport
        fields = "__all__"
