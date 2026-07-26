from django.contrib import admin

from .models import Budget, Depense, FraisScolarite, Paiement, RemiseBourse


@admin.register(FraisScolarite)
class FraisScolariteAdmin(admin.ModelAdmin):
    list_display = ("type_frais", "niveau", "annee", "montant_total", "periodicite", "date_echeance")
    list_filter = ("type_frais", "annee", "niveau")


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ("numero_recu", "eleve", "frais", "montant_paye", "mode_paiement", "statut", "date_paiement")
    list_filter = ("mode_paiement", "statut")
    search_fields = ("numero_recu", "eleve__nom")


@admin.register(RemiseBourse)
class RemiseBourseAdmin(admin.ModelAdmin):
    list_display = ("eleve", "type", "pourcentage", "montant_fixe", "annee", "est_active")
    list_filter = ("type", "annee", "est_active")


@admin.register(Depense)
class DepenseAdmin(admin.ModelAdmin):
    list_display = ("libelle", "categorie", "montant", "date_depense", "statut", "responsable")
    list_filter = ("categorie", "statut", "annee")


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ("poste_budgetaire", "annee", "categorie", "montant_prevu", "montant_realise")
    list_filter = ("categorie", "annee")
