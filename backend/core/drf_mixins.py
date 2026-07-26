from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


class EnseignantEleveScopeValidationMixin:
    """
    Empêche un enseignant de créer/modifier un enregistrement (note, absence...)
    pour un élève qui n'est pas dans l'une de ses classes. La restriction en lecture
    (get_queryset des vues) ne suffit pas : sans ce mixin, un enseignant pourrait
    toujours ÉCRIRE une note pour n'importe quel élève via un ID connu à l'avance.
    Direction et personnel administratif ne sont pas concernés (accès complet).
    Le serializer doit exposer un champ `eleve` (FK) dans ses attrs validés.
    """

    def validate(self, attrs):
        attrs = super().validate(attrs)
        from core.permissions import eleves_scope_for_staff, is_any_staff_member

        request = self.context.get("request")
        if not request:
            return attrs
        user = request.user
        eleve = attrs.get("eleve", getattr(self.instance, "eleve", None))
        if is_any_staff_member(user) and eleve is not None:
            scope = eleves_scope_for_staff(user)
            if scope is not None and eleve.id_eleve not in scope:
                raise serializers.ValidationError(
                    {"eleve": "Cet élève n'appartient à aucune de vos classes."}
                )
        return attrs


class ModelCleanValidateMixin:
    """
    Django REST Framework n'appelle PAS Model.clean() automatiquement lors de la
    validation d'un serializer — seuls les validators déclarés au niveau des champs
    le sont. Beaucoup de règles métier de ce projet (conflits d'horaire, effectifs
    maximum, cohérence de dates...) sont définies dans clean() au niveau des modèles,
    en s'attendant à être appliquées partout (admin Django, ModelForm, API). Ce mixin
    comble cet écart : il exécute clean() sur l'instance avant sauvegarde, avec les
    valeurs déjà validées par le serializer, et convertit toute ValidationError
    Django en erreur DRF exploitable par le frontend.

    À ajouter en tête de la liste de bases d'un ModelSerializer :
        class MonSerializer(ModelCleanValidateMixin, serializers.ModelSerializer):
            ...
    """

    def validate(self, attrs):
        attrs = super().validate(attrs)
        instance = self.instance if self.instance else self.Meta.model()
        for field, value in attrs.items():
            setattr(instance, field, value)
        try:
            instance.clean()
        except DjangoValidationError as exc:
            if hasattr(exc, "message_dict"):
                raise serializers.ValidationError(exc.message_dict)
            raise serializers.ValidationError({"non_field_errors": exc.messages})
        return attrs
