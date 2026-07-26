from django.contrib import admin

from .models import CantineInscription, CantineMenu, EleveTransport, Maintenance, Transport


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display = ("objet", "type", "salle", "statut", "date_signalement", "responsable")
    list_filter = ("type", "statut")


@admin.register(CantineMenu)
class CantineMenuAdmin(admin.ModelAdmin):
    list_display = ("date_menu", "type_repas", "plat_principal", "prix_unitaire", "nb_prevus", "nb_realises")
    list_filter = ("type_repas",)


@admin.register(CantineInscription)
class CantineInscriptionAdmin(admin.ModelAdmin):
    list_display = ("eleve", "annee", "regime", "est_active")
    list_filter = ("regime", "annee", "est_active")


@admin.register(Transport)
class TransportAdmin(admin.ModelAdmin):
    list_display = ("ligne", "zone_desservie", "chauffeur", "capacite", "tarif_mensuel", "est_actif")
    list_filter = ("est_actif",)


@admin.register(EleveTransport)
class EleveTransportAdmin(admin.ModelAdmin):
    list_display = ("eleve", "transport", "annee", "date_inscription")
    list_filter = ("annee", "transport")
