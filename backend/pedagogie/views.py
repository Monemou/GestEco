from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from core.permissions import (
    IsDirectionOrReadOnly,
    IsEnseignantOrDirection,
    eleves_of_user,
    eleves_scope_for_staff,
    is_any_staff_member,
    is_direction,
)

from .models import AbsenceEleve, Bulletin, Matiere, MatiereNiveauCoefficient, Note, PeriodeEval
from .serializers import (
    AbsenceEleveSerializer,
    BulletinSerializer,
    MatiereNiveauCoefficientSerializer,
    MatiereSerializer,
    NoteSerializer,
    PeriodeEvalSerializer,
)
from .services import calculer_bulletin
from .services import calculer_bulletin


class MatiereViewSet(ModelViewSet):
    queryset = Matiere.objects.select_related("discipline_parente").prefetch_related("coefficients", "disciplines")
    serializer_class = MatiereSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["est_active", "discipline_parente"]
    search_fields = ["libelle", "code"]


class MatiereNiveauCoefficientViewSet(ModelViewSet):
    """Coefficients d'une matière par niveau (et filière au lycée) — étape 2 du wizard Matières."""

    queryset = MatiereNiveauCoefficient.objects.select_related("matiere", "niveau", "filiere")
    serializer_class = MatiereNiveauCoefficientSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["matiere", "niveau", "filiere"]


class PeriodeEvalViewSet(ModelViewSet):
    queryset = PeriodeEval.objects.select_related("annee")
    serializer_class = PeriodeEvalSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["annee", "type", "est_close"]


class NoteViewSet(ModelViewSet):
    """
    - Direction / administratif : accès complet.
    - Enseignant : ne peut créer/modifier/consulter que les notes des élèves de ses
      propres classes (validation dans NoteSerializer — voir eleves_scope_enseignant).
    - Parent / élève : lecture des notes de leur(s) enfant(s) uniquement.
    """

    serializer_class = NoteSerializer
    permission_classes = [IsEnseignantOrDirection]
    filterset_fields = ["eleve", "matiere", "periode", "type_eval", "enseignant"]

    def get_queryset(self):
        user = self.request.user
        qs = Note.objects.select_related("eleve", "matiere", "periode", "enseignant")
        if is_any_staff_member(user):
            scope = eleves_scope_for_staff(user)
            return qs if scope is None else qs.filter(eleve__id_eleve__in=scope)
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user))


class BulletinViewSet(ModelViewSet):
    """
    Les parents/élèves ne voient que les bulletins publiés (est_publie=True) de leurs
    enfants. Un enseignant est restreint à ses propres classes, comme pour les notes.
    """

    serializer_class = BulletinSerializer
    permission_classes = [IsDirectionOrReadOnly]
    filterset_fields = ["eleve", "periode", "decision", "est_publie"]

    def get_queryset(self):
        user = self.request.user
        qs = Bulletin.objects.select_related("eleve", "periode")
        if is_any_staff_member(user):
            scope = eleves_scope_for_staff(user)
            return qs if scope is None else qs.filter(eleve__id_eleve__in=scope)
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user), est_publie=True)

    @action(detail=False, methods=["get"])
    def calculer(self, request):
        """
        GET /api/pedagogie/bulletins/calculer/?eleve=<id>&periode=<id>
        Calcule à la volée moyenne pondérée, rang et appréciation suggérée — utilisé
        par le formulaire pour pré-remplir ces champs dès que l'élève et la période
        sont sélectionnés, sans créer d'enregistrement.
        """
        eleve_id = request.query_params.get("eleve")
        periode_id = request.query_params.get("periode")
        if not eleve_id or not periode_id:
            return Response({"erreur": "Paramètres 'eleve' et 'periode' requis."}, status=400)

        from eleves.models import Eleve

        try:
            eleve = Eleve.objects.get(pk=eleve_id)
            periode = PeriodeEval.objects.select_related("annee").get(pk=periode_id)
        except (Eleve.DoesNotExist, PeriodeEval.DoesNotExist):
            return Response({"erreur": "Élève ou période introuvable."}, status=404)

        user = request.user
        if is_any_staff_member(user):
            scope = eleves_scope_for_staff(user)
            if scope is not None and eleve.id_eleve not in scope:
                return Response({"erreur": "Cet élève n'appartient à aucune de vos classes."}, status=403)
        elif eleve.id_eleve not in eleves_of_user(user):
            return Response({"erreur": "Accès non autorisé à cet élève."}, status=403)

        return Response(calculer_bulletin(eleve, periode))

    @action(detail=False, methods=["get"])
    def calculer(self, request):
        """
        GET /api/pedagogie/bulletins/calculer/?eleve=<id>&periode=<id>
        Calcule à la volée moyenne pondérée, rang et appréciation suggérée —
        utilisé par le formulaire de création de bulletin pour pré-remplir ces
        champs automatiquement dès que l'élève et la période sont choisis.
        """
        eleve_id = request.query_params.get("eleve")
        periode_id = request.query_params.get("periode")
        if not eleve_id or not periode_id:
            return Response({"erreur": "Paramètres 'eleve' et 'periode' requis."}, status=400)

        from eleves.models import Eleve

        try:
            eleve = Eleve.objects.get(pk=eleve_id)
            periode = PeriodeEval.objects.select_related("annee").get(pk=periode_id)
        except (Eleve.DoesNotExist, PeriodeEval.DoesNotExist):
            return Response({"erreur": "Élève ou période introuvable."}, status=404)

        user = request.user
        if is_any_staff_member(user):
            scope = eleves_scope_for_staff(user)
            if scope is not None and eleve.id_eleve not in scope:
                return Response({"erreur": "Cet élève n'appartient à aucune de vos classes."}, status=403)
        elif eleve.id_eleve not in eleves_of_user(user):
            return Response({"erreur": "Accès non autorisé à cet élève."}, status=403)

        return Response(calculer_bulletin(eleve, periode))


class AbsenceEleveViewSet(ModelViewSet):
    serializer_class = AbsenceEleveSerializer
    permission_classes = [IsEnseignantOrDirection]
    filterset_fields = ["eleve", "type", "date_absence", "matiere"]

    def get_queryset(self):
        user = self.request.user
        qs = AbsenceEleve.objects.select_related("eleve", "matiere")
        if is_any_staff_member(user):
            scope = eleves_scope_for_staff(user)
            return qs if scope is None else qs.filter(eleve__id_eleve__in=scope)
        return qs.filter(eleve__id_eleve__in=eleves_of_user(user))
