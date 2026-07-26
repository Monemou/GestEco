from django.core.exceptions import ValidationError
from django.db import models

from core.models import AnneeScolaire, Salle


class Maintenance(models.Model):
    class TypeMaintenance(models.TextChoices):
        PREVENTIVE = "préventive", "Préventive"
        CORRECTIVE = "corrective", "Corrective"
        URGENTE = "urgente", "Urgente"

    class Statut(models.TextChoices):
        OUVERT = "ouvert", "Ouvert"
        EN_COURS = "en cours", "En cours"
        RESOLU = "résolu", "Résolu"
        ANNULE = "annulé", "Annulé"

    id_maintenance = models.AutoField(primary_key=True)
    objet = models.CharField(max_length=150)
    type = models.CharField(max_length=15, choices=TypeMaintenance.choices)
    salle = models.ForeignKey(
        Salle, on_delete=models.SET_NULL, db_column="id_salle", related_name="maintenances",
        blank=True, null=True, help_text="NULL si maintenance générale",
    )
    description = models.TextField()
    date_signalement = models.DateField()
    date_resolution = models.DateField(blank=True, null=True)
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.OUVERT)
    cout_estime = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    cout_reel = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    responsable = models.ForeignKey(
        "rh.Personnel", on_delete=models.PROTECT, db_column="id_responsable", related_name="maintenances_gerees"
    )
    prestataire = models.CharField(max_length=100, blank=True, null=True, help_text="Entreprise externe si applicable")

    class Meta:
        db_table = "maintenance"
        verbose_name = "Maintenance"
        verbose_name_plural = "Maintenances"
        indexes = [
            models.Index(fields=["salle"], name="idx_maint_salle"),
            models.Index(fields=["statut"], name="idx_maint_statut"),
            models.Index(fields=["date_signalement"], name="idx_maint_date"),
        ]

    def __str__(self):
        return f"{self.objet} ({self.statut})"


class CantineMenu(models.Model):
    class TypeRepas(models.TextChoices):
        DEJEUNER = "déjeuner", "Déjeuner"
        GOUTER = "goûter", "Goûter"
        PETIT_DEJEUNER = "petit-déjeuner", "Petit-déjeuner"

    id_menu = models.AutoField(primary_key=True)
    date_menu = models.DateField()
    type_repas = models.CharField(max_length=15, choices=TypeRepas.choices, default=TypeRepas.DEJEUNER)
    entree = models.CharField(max_length=200, blank=True, null=True)
    plat_principal = models.CharField(max_length=200)
    accompagnement = models.CharField(max_length=200, blank=True, null=True)
    dessert = models.CharField(max_length=200, blank=True, null=True)
    prix_unitaire = models.DecimalField(max_digits=6, decimal_places=2)
    nb_prevus = models.PositiveIntegerField(default=0)
    nb_realises = models.PositiveIntegerField(blank=True, null=True, default=0)
    allergenes = models.TextField(blank=True, null=True, help_text="Liste des allergènes présents")

    class Meta:
        db_table = "cantine_menu"
        verbose_name = "Menu de cantine"
        verbose_name_plural = "Menus de cantine"
        constraints = [
            models.UniqueConstraint(fields=["date_menu", "type_repas"], name="uk_menu_date_type")
        ]

    def __str__(self):
        return f"{self.date_menu} — {self.type_repas}"


class CantineInscription(models.Model):
    class Regime(models.TextChoices):
        EXTERNAT = "externat", "Externat"
        DEMI_PENSION = "demi-pension", "Demi-pension"
        INTERNAT = "internat", "Internat"

    class Jour(models.TextChoices):
        LUNDI = "Lundi", "Lundi"
        MARDI = "Mardi", "Mardi"
        MERCREDI = "Mercredi", "Mercredi"
        JEUDI = "Jeudi", "Jeudi"
        VENDREDI = "Vendredi", "Vendredi"

    id_cant_inscr = models.AutoField(primary_key=True)
    eleve = models.ForeignKey("eleves.Eleve", on_delete=models.CASCADE, db_column="id_eleve", related_name="inscriptions_cantine")
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, db_column="id_annee", related_name="inscriptions_cantine")
    regime = models.CharField(max_length=15, choices=Regime.choices, default=Regime.EXTERNAT)
    jours_cantine = models.CharField(
        max_length=60, blank=True, null=True,
        help_text="Jours séparés par des virgules si demi-pension partielle (ex: Lundi,Mardi,Jeudi)",
    )
    allergie = models.TextField(blank=True, null=True, help_text="Allergies et régimes spéciaux")
    est_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cantine_inscription"
        verbose_name = "Inscription cantine"
        verbose_name_plural = "Inscriptions cantine"
        constraints = [
            models.UniqueConstraint(fields=["eleve", "annee"], name="uk_cant_inscr_eleve_annee")
        ]
        indexes = [models.Index(fields=["annee"], name="idx_cant_inscr_annee")]

    def __str__(self):
        return f"{self.eleve} — {self.regime}"


class Transport(models.Model):
    id_transport = models.AutoField(primary_key=True)
    ligne = models.CharField(max_length=50, unique=True)
    zone_desservie = models.CharField(max_length=100)
    heure_depart = models.TimeField()
    heure_retour = models.TimeField()
    tarif_mensuel = models.DecimalField(max_digits=8, decimal_places=2)
    capacite = models.PositiveIntegerField(default=30)
    chauffeur = models.ForeignKey(
        "rh.Personnel", on_delete=models.PROTECT, db_column="id_chauffeur", related_name="lignes_conduites"
    )
    immatriculation = models.CharField(max_length=20, help_text="Plaque d'immatriculation du véhicule")
    est_actif = models.BooleanField(default=True)

    class Meta:
        db_table = "transport"
        verbose_name = "Ligne de transport"
        verbose_name_plural = "Lignes de transport"
        indexes = [models.Index(fields=["chauffeur"], name="idx_transport_chauffeur")]

    def __str__(self):
        return f"Ligne {self.ligne} — {self.zone_desservie}"


class EleveTransport(models.Model):
    eleve = models.ForeignKey("eleves.Eleve", on_delete=models.CASCADE, db_column="id_eleve")
    transport = models.ForeignKey(Transport, on_delete=models.CASCADE, db_column="id_transport", related_name="eleves_inscrits")
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, db_column="id_annee")
    date_inscription = models.DateField()

    class Meta:
        db_table = "eleve_transport"
        verbose_name = "Inscription transport élève"
        verbose_name_plural = "Inscriptions transport élèves"
        constraints = [
            models.UniqueConstraint(fields=["eleve", "transport", "annee"], name="pk_eleve_transport")
        ]
        indexes = [
            models.Index(fields=["transport"], name="idx_eleve_transport_transport"),
            models.Index(fields=["annee"], name="idx_eleve_transport_annee"),
        ]

    def __str__(self):
        return f"{self.eleve} — {self.transport}"
