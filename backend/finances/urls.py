from rest_framework.routers import DefaultRouter

from .views import BudgetViewSet, DepenseViewSet, FraisScolariteViewSet, PaiementViewSet, RemiseBourseViewSet

router = DefaultRouter()
router.register("frais-scolarite", FraisScolariteViewSet, basename="frais-scolarite")
router.register("paiements", PaiementViewSet, basename="paiement")
router.register("remises-bourses", RemiseBourseViewSet, basename="remise-bourse")
router.register("depenses", DepenseViewSet, basename="depense")
router.register("budgets", BudgetViewSet, basename="budget")

urlpatterns = router.urls
