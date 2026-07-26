from django.contrib import admin

from .models import CongeAbsence, Contrat, EnseignantMatiere, EvaluationPersonnel, Personnel, Poste


class ContratInline(admin.TabularInline):
    model = Contrat
    extra = 0


@admin.register(Poste)
class PosteAdmin(admin.ModelAdmin):
    list_display = ("intitule", "type", "salaire_base")
    list_filter = ("type",)


@admin.register(Personnel)
class PersonnelAdmin(admin.ModelAdmin):
    list_display = ("matricule_rh", "nom", "prenom", "poste", "statut", "date_embauche")
    list_filter = ("statut", "poste", "sexe")
    search_fields = ("nom", "prenom", "matricule_rh", "email")
    inlines = [ContratInline]


@admin.register(Contrat)
class ContratAdmin(admin.ModelAdmin):
    list_display = ("personnel", "type_contrat", "date_debut", "date_fin", "salaire_net", "est_actif")
    list_filter = ("type_contrat", "est_actif")


@admin.register(CongeAbsence)
class CongeAbsenceAdmin(admin.ModelAdmin):
    list_display = ("personnel", "type", "date_debut", "date_fin", "statut")
    list_filter = ("type", "statut")


@admin.register(EnseignantMatiere)
class EnseignantMatiereAdmin(admin.ModelAdmin):
    list_display = ("personnel", "matiere", "niveau", "est_principal")
    list_filter = ("niveau", "est_principal")


@admin.register(EvaluationPersonnel)
class EvaluationPersonnelAdmin(admin.ModelAdmin):
    list_display = ("personnel", "annee", "note_globale", "evaluateur")
    list_filter = ("annee",)
