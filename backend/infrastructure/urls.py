from rest_framework.routers import DefaultRouter

from .views import CantineInscriptionViewSet, CantineMenuViewSet, EleveTransportViewSet, MaintenanceViewSet, TransportViewSet

router = DefaultRouter()
router.register("maintenance", MaintenanceViewSet, basename="maintenance")
router.register("cantine-menus", CantineMenuViewSet, basename="cantine-menu")
router.register("cantine-inscriptions", CantineInscriptionViewSet, basename="cantine-inscription")
router.register("transport", TransportViewSet, basename="transport")
router.register("eleve-transport", EleveTransportViewSet, basename="eleve-transport")

urlpatterns = router.urls
