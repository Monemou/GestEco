from django.contrib import admin

from .models import Classe, Eleve, Inscription, ParentTuteur


class ParentTuteurInline(admin.TabularInline):
    model = ParentTuteur
    extra = 0


@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ("matricule", "nom", "prenom", "niveau", "statut")
    list_filter = ("statut", "niveau", "sexe")
    search_fields = ("nom", "prenom", "matricule")
    inlines = [ParentTuteurInline]


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ("libelle", "niveau", "filiere", "salle", "enseignant_principal", "effectif_max")
    list_filter = ("niveau", "filiere")
    search_fields = ("libelle",)


@admin.register(ParentTuteur)
class ParentTuteurAdmin(admin.ModelAdmin):
    list_display = ("nom", "prenom", "lien_parente", "eleve", "telephone", "est_contact_urgence")
    search_fields = ("nom", "prenom", "eleve__nom")


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ("eleve", "annee_scolaire", "classe", "statut", "type_inscription", "date_inscription")
    list_filter = ("statut", "type_inscription", "annee_scolaire", "classe")
    search_fields = ("eleve__nom", "eleve__prenom")
