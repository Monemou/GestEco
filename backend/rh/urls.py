from rest_framework.routers import DefaultRouter

from .views import (
    CongeAbsenceViewSet,
    ContratViewSet,
    EnseignantMatiereViewSet,
    EvaluationPersonnelViewSet,
    PersonnelViewSet,
    PosteViewSet,
)

router = DefaultRouter()
router.register("postes", PosteViewSet, basename="poste")
router.register("personnel", PersonnelViewSet, basename="personnel")
router.register("contrats", ContratViewSet, basename="contrat")
router.register("conges-absences", CongeAbsenceViewSet, basename="conge-absence")
router.register("enseignant-matiere", EnseignantMatiereViewSet, basename="enseignant-matiere")
router.register("evaluations-personnel", EvaluationPersonnelViewSet, basename="evaluation-personnel")

urlpatterns = router.urls
