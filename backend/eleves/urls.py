from rest_framework.routers import DefaultRouter

from .views import ClasseViewSet, EleveViewSet, InscriptionViewSet, ParentTuteurViewSet

router = DefaultRouter()
router.register("classes", ClasseViewSet, basename="classe")
router.register("eleves", EleveViewSet, basename="eleve")
router.register("parents-tuteurs", ParentTuteurViewSet, basename="parent-tuteur")
router.register("inscriptions", InscriptionViewSet, basename="inscription")

urlpatterns = router.urls
