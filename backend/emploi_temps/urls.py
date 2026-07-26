from rest_framework.routers import DefaultRouter

from .views import CreneauViewSet, EmploiTempsViewSet, RemplacementViewSet, VacationSalleViewSet

router = DefaultRouter()
router.register("emplois-temps", EmploiTempsViewSet, basename="emploi-temps")
router.register("creneaux", CreneauViewSet, basename="creneau")
router.register("remplacements", RemplacementViewSet, basename="remplacement")
router.register("vacations-salle", VacationSalleViewSet, basename="vacation-salle")

urlpatterns = router.urls
