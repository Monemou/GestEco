from rest_framework.routers import DefaultRouter

from .views import AnneeScolaireViewSet, FiliereViewSet, JournalActiviteViewSet, NiveauViewSet, SalleViewSet, UserViewSet

router = DefaultRouter()
router.register("annees-scolaires", AnneeScolaireViewSet, basename="annee-scolaire")
router.register("niveaux", NiveauViewSet, basename="niveau")
router.register("filieres", FiliereViewSet, basename="filiere")
router.register("salles", SalleViewSet, basename="salle")
router.register("journal-activite", JournalActiviteViewSet, basename="journal-activite")
router.register("utilisateurs", UserViewSet, basename="utilisateur")

urlpatterns = router.urls
