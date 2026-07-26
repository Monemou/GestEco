from django.contrib import admin

from .models import Communication, Evenement, ParticipationEvenement


class ParticipationInline(admin.TabularInline):
    model = ParticipationEvenement
    extra = 0


@admin.register(Evenement)
class EvenementAdmin(admin.ModelAdmin):
    list_display = ("titre", "type", "date_debut", "date_fin", "statut", "organisateur")
    list_filter = ("type", "statut", "public_cible")
    search_fields = ("titre",)
    inlines = [ParticipationInline]


@admin.register(ParticipationEvenement)
class ParticipationEvenementAdmin(admin.ModelAdmin):
    list_display = ("evenement", "type_participant", "id_participant", "statut_participation")
    list_filter = ("type_participant", "statut_participation")


@admin.register(Communication)
class CommunicationAdmin(admin.ModelAdmin):
    list_display = ("titre", "canal", "destinataires", "statut", "date_envoi", "expediteur")
    list_filter = ("canal", "statut", "destinataires")
    search_fields = ("titre",)
