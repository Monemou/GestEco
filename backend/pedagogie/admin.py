from django.contrib import admin

from .models import AbsenceEleve, Bulletin, Matiere, MatiereNiveauCoefficient, Note, PeriodeEval


class DisciplineInline(admin.TabularInline):
    model = Matiere
    fk_name = "discipline_parente"
    extra = 0
    fields = ("libelle", "code", "est_active")


class CoefficientInline(admin.TabularInline):
    model = MatiereNiveauCoefficient
    extra = 0


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ("libelle", "code", "discipline_parente", "est_active")
    list_filter = ("est_active",)
    search_fields = ("libelle", "code")
    inlines = [DisciplineInline, CoefficientInline]


@admin.register(MatiereNiveauCoefficient)
class MatiereNiveauCoefficientAdmin(admin.ModelAdmin):
    list_display = ("matiere", "niveau", "filiere", "coefficient")
    list_filter = ("niveau", "filiere")


@admin.register(PeriodeEval)
class PeriodeEvalAdmin(admin.ModelAdmin):
    list_display = ("libelle", "type", "annee", "date_debut", "date_fin", "est_close")
    list_filter = ("type", "annee", "est_close")


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("eleve", "matiere", "periode", "valeur", "type_eval", "date_eval")
    list_filter = ("matiere", "periode", "type_eval")
    search_fields = ("eleve__nom", "eleve__prenom")


@admin.register(Bulletin)
class BulletinAdmin(admin.ModelAdmin):
    list_display = ("eleve", "periode", "moyenne_generale", "rang", "decision", "est_publie")
    list_filter = ("periode", "decision", "est_publie")


@admin.register(AbsenceEleve)
class AbsenceEleveAdmin(admin.ModelAdmin):
    list_display = ("eleve", "date_absence", "type", "est_retard")
    list_filter = ("type", "est_retard")
