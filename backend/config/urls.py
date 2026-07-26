from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),

    # Authentification JWT — utilisée par le frontend Vue.js et l'app Flutter
    path("api/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Endpoints métier — un préfixe par module, aligné sur le schéma SQL d'origine
    path("api/core/", include("core.urls")),
    path("api/eleves/", include("eleves.urls")),
    path("api/rh/", include("rh.urls")),
    path("api/finances/", include("finances.urls")),
    path("api/pedagogie/", include("pedagogie.urls")),
    path("api/emploi-temps/", include("emploi_temps.urls")),
    path("api/infrastructure/", include("infrastructure.urls")),
    path("api/evenements/", include("evenements.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
