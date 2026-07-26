from django.core.exceptions import ValidationError
from django.db import models

from core.models import Salle


class Evenement(models.Model):
    class TypeEvenement(models.TextChoices):
        SPORTIF = "sportif", "Sportif"
        CULTUREL = "culturel", "Culturel"
        ACADEMIQUE = "académique", "Académique"
        REUNION_PARENTS = "réunion parents", "Réunion parents"
        SORTIE_SCOLAIRE = "sortie scolaire", "Sortie scolaire"
        FETE = "fête", "Fête"
        FORMATION = "formation", "Formation"

    class PublicCible(models.TextChoices):
        TOUS = "tous", "Tous"
        ELEVES = "élèves", "Élèves"
        PARENTS = "parents", "Parents"
        PERSONNEL = "personnel", "Personnel"
        ELEVES_PARENTS = "élèves et parents", "Élèves et parents"

    class Statut(models.TextChoices):
        PLANIFIE = "planifié", "Planifié"
        EN_COURS = "en cours", "En cours"
        TERMINE = "terminé", "Terminé"
        ANNULE = "annulé", "Annulé"
        REPORTE = "reporté", "Reporté"

    id_evenement = models.AutoField(primary_key=True)
    titre = models.CharField(max_length=150)
    description = models.TextField()
    type = models.CharField(max_length=20, choices=TypeEvenement.choices)
    date_debut = models.DateTimeField()
    date_fin = models.DateTimeField()
    lieu = models.CharField(max_length=150)
    budget_prevu = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    budget_realise = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    public_cible = models.CharField(max_length=20, choices=PublicCible.choices, default=PublicCible.TOUS)
    organisateur = models.ForeignKey(
        "rh.Personnel", on_delete=models.PROTECT, db_column="id_organisateur", related_name="evenements_organises"
    )
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.PLANIFIE)
    capacite_max = models.PositiveIntegerField(blank=True, null=True, help_text="Places disponibles (vide = illimité)")
    salle = models.ForeignKey(
        Salle, on_delete=models.SET_NULL, db_column="id_salle", related_name="evenements",
        blank=True, null=True, help_text="Salle si événement interne",
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "evenement"
        verbose_name = "Événement"
        verbose_name_plural = "Événements"
        constraints = [
            models.CheckConstraint(condition=models.Q(date_fin__gte=models.F("date_debut")), name="chk_event_dates")
        ]
        indexes = [
            models.Index(fields=["date_debut"], name="idx_evenement_date"),
            models.Index(fields=["statut"], name="idx_evenement_statut"),
            models.Index(fields=["type"], name="idx_evenement_type"),
            models.Index(fields=["organisateur"], name="idx_evenement_organisateur"),
        ]

    def __str__(self):
        return self.titre


class ParticipationEvenement(models.Model):
    class TypeParticipant(models.TextChoices):
        ELEVE = "élève", "Élève"
        PERSONNEL = "personnel", "Personnel"
        PARENT = "parent", "Parent"
        EXTERNE = "externe", "Externe"

    class StatutParticipation(models.TextChoices):
        INSCRIT = "inscrit", "Inscrit"
        PRESENT = "présent", "Présent"
        ABSENT = "absent", "Absent"
        ANNULE = "annulé", "Annulé"

    id_participation = models.AutoField(primary_key=True)
    evenement = models.ForeignKey(Evenement, on_delete=models.CASCADE, db_column="id_evenement", related_name="participations")
    type_participant = models.CharField(max_length=15, choices=TypeParticipant.choices)
    id_participant = models.PositiveIntegerField(help_text="ID dans la table correspondante (élève, personnel, parent...)")
    statut_participation = models.CharField(
        max_length=15, choices=StatutParticipation.choices, default=StatutParticipation.INSCRIT
    )
    date_inscription = models.DateTimeField(auto_now_add=True)
    observation = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "participation_evenement"
        verbose_name = "Participation à un événement"
        verbose_name_plural = "Participations aux événements"
        constraints = [
            models.UniqueConstraint(
                fields=["evenement", "type_participant", "id_participant"], name="uk_participation"
            )
        ]
        indexes = [
            models.Index(fields=["evenement"], name="idx_part_event"),
            models.Index(fields=["type_participant", "id_participant"], name="idx_part_participant"),
        ]

    def __str__(self):
        return f"{self.type_participant} #{self.id_participant} — {self.evenement}"


class Communication(models.Model):
    class Canal(models.TextChoices):
        EMAIL = "email", "Email"
        SMS = "SMS", "SMS"
        AFFICHAGE = "affichage", "Affichage"
        APPLICATION = "application", "Application"
        COURRIER = "courrier", "Courrier"

    class Destinataires(models.TextChoices):
        TOUS = "tous", "Tous"
        PAR_CLASSE = "par classe", "Par classe"
        PAR_NIVEAU = "par niveau", "Par niveau"
        PARENTS = "parents uniquement", "Parents uniquement"
        PERSONNEL = "personnel uniquement", "Personnel uniquement"
        ELEVES = "élèves uniquement", "Élèves uniquement"

    class Statut(models.TextChoices):
        BROUILLON = "brouillon", "Brouillon"
        ENVOYE = "envoyé", "Envoyé"
        PLANIFIE = "planifié", "Planifié"
        ECHOUE = "échoué", "Échoué"

    id_comm = models.AutoField(primary_key=True)
    titre = models.CharField(max_length=150)
    contenu = models.TextField()
    canal = models.CharField(max_length=15, choices=Canal.choices)
    date_envoi = models.DateTimeField(auto_now_add=True)
    date_programmee = models.DateTimeField(blank=True, null=True, help_text="Si envoi différé")
    destinataires = models.CharField(max_length=25, choices=Destinataires.choices)
    classe = models.ForeignKey(
        "eleves.Classe", on_delete=models.SET_NULL, db_column="id_classe", related_name="communications",
        blank=True, null=True, help_text="Si destinataire = par classe",
    )
    niveau = models.ForeignKey(
        "core.Niveau", on_delete=models.SET_NULL, db_column="id_niveau", related_name="communications",
        blank=True, null=True, help_text="Si destinataire = par niveau",
    )
    evenement = models.ForeignKey(
        Evenement, on_delete=models.SET_NULL, db_column="id_evenement", related_name="communications",
        blank=True, null=True,
    )
    expediteur = models.ForeignKey(
        "rh.Personnel", on_delete=models.PROTECT, db_column="id_expediteur", related_name="communications_envoyees"
    )
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.BROUILLON)
    nb_destinataires = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "communication"
        verbose_name = "Communication"
        verbose_name_plural = "Communications"
        indexes = [
            models.Index(fields=["date_envoi"], name="idx_comm_date"),
            models.Index(fields=["evenement"], name="idx_comm_evenement"),
            models.Index(fields=["expediteur"], name="idx_comm_expediteur"),
        ]

    def __str__(self):
        return self.titre
