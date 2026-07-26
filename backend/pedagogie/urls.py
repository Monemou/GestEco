from rest_framework.routers import DefaultRouter

from .views import (
    AbsenceEleveViewSet,
    BulletinViewSet,
    MatiereNiveauCoefficientViewSet,
    MatiereViewSet,
    NoteViewSet,
    PeriodeEvalViewSet,
)

router = DefaultRouter()
router.register("matieres", MatiereViewSet, basename="matiere")
router.register("matiere-coefficients", MatiereNiveauCoefficientViewSet, basename="matiere-coefficient")
router.register("periodes-eval", PeriodeEvalViewSet, basename="periode-eval")
router.register("notes", NoteViewSet, basename="note")
router.register("bulletins", BulletinViewSet, basename="bulletin")
router.register("absences-eleves", AbsenceEleveViewSet, basename="absence-eleve")

urlpatterns = router.urls
