from django.contrib import admin

from .models import AnneeScolaire, Filiere, JournalActivite, Niveau, Salle

admin.site.site_header = "École Privée — Administration"
admin.site.site_title = "École Privée"
admin.site.index_title = "Tableau de bord"


@admin.register(AnneeScolaire)
class AnneeScolaireAdmin(admin.ModelAdmin):
    list_display = ("libelle", "date_debut", "date_fin", "est_courante")
    list_filter = ("est_courante",)


@admin.register(Niveau)
class NiveauAdmin(admin.ModelAdmin):
    list_display = ("libelle", "cycle", "ordre")
    list_filter = ("cycle",)
    ordering = ("ordre",)


@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ("code", "libelle", "ordre")
    ordering = ("ordre",)


@admin.register(Salle)
class SalleAdmin(admin.ModelAdmin):
    list_display = ("nom", "type", "capacite", "batiment", "etage", "est_active")
    list_filter = ("type", "batiment", "est_active")
    search_fields = ("nom",)


@admin.register(JournalActivite)
class JournalActiviteAdmin(admin.ModelAdmin):
    list_display = ("horodatage", "utilisateur", "action", "modele", "objet_id", "objet_repr")
    list_filter = ("action", "modele")
    search_fields = ("objet_repr",)
    readonly_fields = [f.name for f in JournalActivite._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
