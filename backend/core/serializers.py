from django.contrib.auth.models import User
from rest_framework import serializers

from .models import AnneeScolaire, Filiere, JournalActivite, Niveau, Salle


class UserSerializer(serializers.ModelSerializer):
    """
    Gestion des comptes de connexion (réservée à la direction — voir
    IsDirectionOrRH). Le mot de passe est écriture seule ; le "rôle" n'est pas un
    champ de ce modèle mais déduit du profil (Personnel/Eleve/ParentTuteur) qui
    lui est éventuellement lié — voir `profil_lie`.
    """

    password = serializers.CharField(write_only=True, required=False, allow_blank=True, min_length=8)
    profil_lie = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "is_active", "is_superuser", "date_joined", "last_login", "password", "profil_lie"]
        read_only_fields = ["date_joined", "last_login", "is_superuser"]

    def get_profil_lie(self, obj):
        personnel = getattr(obj, "personnel", None)
        if personnel:
            return {"type": "personnel", "id": personnel.id_personnel, "libelle": f"{personnel.nom} {personnel.prenom} — {personnel.poste.intitule}"}
        eleve = getattr(obj, "eleve", None)
        if eleve:
            return {"type": "eleve", "id": eleve.id_eleve, "libelle": f"{eleve.nom} {eleve.prenom} (élève)"}
        liens = list(obj.parent_tuteur_liens.select_related("eleve").all())
        if liens:
            enfants = ", ".join(sorted({f"{p.eleve.nom} {p.eleve.prenom}" for p in liens}))
            return {"type": "parent", "id": None, "libelle": f"Parent de : {enfants}"}
        return None

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class AnneeScolaireSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnneeScolaire
        fields = "__all__"


class NiveauSerializer(serializers.ModelSerializer):
    cycle_display = serializers.CharField(source="get_cycle_display", read_only=True)

    class Meta:
        model = Niveau
        fields = "__all__"


class FiliereSerializer(serializers.ModelSerializer):
    class Meta:
        model = Filiere
        fields = "__all__"


class JournalActiviteSerializer(serializers.ModelSerializer):
    utilisateur_username = serializers.CharField(source="utilisateur.username", read_only=True, default=None)

    class Meta:
        model = JournalActivite
        fields = "__all__"


class SalleSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source="get_type_display", read_only=True)

    class Meta:
        model = Salle
        fields = "__all__"
