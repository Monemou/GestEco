from rest_framework.routers import DefaultRouter

from .views import CommunicationViewSet, EvenementViewSet, ParticipationEvenementViewSet

router = DefaultRouter()
router.register("evenements", EvenementViewSet, basename="evenement")
router.register("participations", ParticipationEvenementViewSet, basename="participation")
router.register("communications", CommunicationViewSet, basename="communication")

urlpatterns = router.urls
