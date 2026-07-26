from django.contrib import admin

from .models import Creneau, EmploiTemps, Remplacement, VacationSalle


class CreneauInline(admin.TabularInline):
    model = Creneau
    extra = 0


@admin.register(EmploiTemps)
class EmploiTempsAdmin(admin.ModelAdmin):
    list_display = ("classe", "annee", "version", "est_actif", "date_validation")
    list_filter = ("annee", "est_actif")
    inlines = [CreneauInline]


@admin.register(Creneau)
class CreneauAdmin(admin.ModelAdmin):
    list_display = ("edt", "jour", "heure_debut", "heure_fin", "matiere", "enseignant", "salle")
    list_filter = ("jour", "type_creneau")


@admin.register(Remplacement)
class RemplacementAdmin(admin.ModelAdmin):
    list_display = ("creneau", "remplacant", "date_remplacement", "est_confirme")
    list_filter = ("est_confirme",)


@admin.register(VacationSalle)
class VacationSalleAdmin(admin.ModelAdmin):
    list_display = ("salle", "motif", "date_debut", "date_fin", "evenement")
