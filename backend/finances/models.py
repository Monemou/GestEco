import uuid

from django.core.exceptions import ValidationError
from django.db import models

from core.models import AnneeScolaire, Niveau


class FraisScolarite(models.Model):
    class TypeFrais(models.TextChoices):
        INSCRIPTION = "inscription", "Inscription"
        SCOLARITE = "scolarité", "Scolarité"
        CANTINE = "cantine", "Cantine"
        TRANSPORT = "transport", "Transport"
        ACTIVITES = "activités", "Activités"

    class Periodicite(models.TextChoices):
        ANNUEL = "annuel", "Annuel"
        TRIMESTRIEL = "trimestriel", "Trimestriel"
        MENSUEL = "mensuel", "Mensuel"

    id_frais = models.AutoField(primary_key=True)
    niveau = models.ForeignKey(Niveau, on_delete=models.CASCADE, db_column="id_niveau", related_name="frais")
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, db_column="id_annee", related_name="frais")
    type_frais = models.CharField(max_length=15, choices=TypeFrais.choices)
    montant_total = models.DecimalField(max_digits=10, decimal_places=2)
    periodicite = models.CharField(max_length=15, choices=Periodicite.choices, default=Periodicite.ANNUEL)
    date_echeance = models.DateField()
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "frais_scolarite"
        verbose_name = "Frais de scolarité"
        verbose_name_plural = "Frais de scolarité"
        constraints = [
            models.UniqueConstraint(fields=["niveau", "annee", "type_frais"], name="uk_frais_niveau_annee_type")
        ]
        indexes = [
            models.Index(fields=["annee"], name="idx_frais_annee"),
            models.Index(fields=["niveau"], name="idx_frais_niveau"),
        ]

    def __str__(self):
        return f"{self.type_frais} — {self.niveau} ({self.annee})"


class Paiement(models.Model):
    class ModePaiement(models.TextChoices):
        ESPECES = "espèces", "Espèces"
        VIREMENT = "virement bancaire", "Virement bancaire"
        CHEQUE = "chèque", "Chèque"
        MOBILE_MONEY = "mobile money", "Mobile money"
        CARTE = "carte bancaire", "Carte bancaire"

    class Statut(models.TextChoices):
        VALIDE = "validé", "Validé"
        EN_ATTENTE = "en attente", "En attente"
        ANNULE = "annulé", "Annulé"
        REMBOURSE = "remboursé", "Remboursé"

    id_paiement = models.AutoField(primary_key=True)
    eleve = models.ForeignKey("eleves.Eleve", on_delete=models.CASCADE, db_column="id_eleve", related_name="paiements")
    frais = models.ForeignKey(FraisScolarite, on_delete=models.PROTECT, db_column="id_frais", related_name="paiements")
    montant_paye = models.DecimalField(max_digits=10, decimal_places=2)
    date_paiement = models.DateTimeField(auto_now_add=True)
    mode_paiement = models.CharField(max_length=20, choices=ModePaiement.choices)
    numero_recu = models.CharField(max_length=30, unique=True, default=uuid.uuid4)
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.VALIDE)
    caissier = models.ForeignKey(
        "rh.Personnel", on_delete=models.PROTECT, db_column="id_caissier", related_name="paiements_encaisses"
    )
    observation = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "paiement"
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        constraints = [models.CheckConstraint(condition=models.Q(montant_paye__gt=0), name="chk_montant_positif")]
        indexes = [
            models.Index(fields=["eleve"], name="idx_paiement_eleve"),
            models.Index(fields=["frais"], name="idx_paiement_frais"),
            models.Index(fields=["date_paiement"], name="idx_paiement_date"),
            models.Index(fields=["statut"], name="idx_paiement_statut"),
        ]

    def __str__(self):
        return f"Reçu {self.numero_recu} — {self.montant_paye}"


class RemiseBourse(models.Model):
    class TypeRemise(models.TextChoices):
        BOURSE = "bourse", "Bourse"
        REMISE_FAMILLE = "remise famille", "Remise famille"
        MERITE = "mérite", "Mérite"
        SOCIAL = "social", "Social"
        AUTRE = "autre", "Autre"

    id_remise = models.AutoField(primary_key=True)
    eleve = models.ForeignKey("eleves.Eleve", on_delete=models.CASCADE, db_column="id_eleve", related_name="remises")
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, db_column="id_annee", related_name="remises")
    type = models.CharField(max_length=20, choices=TypeRemise.choices)
    pourcentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    montant_fixe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    motif = models.TextField()
    date_attribution = models.DateField()
    est_active = models.BooleanField(default=True)

    class Meta:
        db_table = "remise_bourse"
        verbose_name = "Remise / Bourse"
        verbose_name_plural = "Remises / Bourses"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pourcentage__gte=0) & models.Q(pourcentage__lte=100), name="chk_remise_pourcentage"
            )
        ]
        indexes = [
            models.Index(fields=["eleve"], name="idx_remise_eleve"),
            models.Index(fields=["annee"], name="idx_remise_annee"),
        ]

    def __str__(self):
        return f"{self.eleve} — {self.type}"


class Depense(models.Model):
    class Categorie(models.TextChoices):
        FOURNITURES = "fournitures", "Fournitures"
        SALAIRES = "salaires", "Salaires"
        ENTRETIEN = "entretien", "Entretien"
        ENERGIE = "énergie", "Énergie"
        COMMUNICATION = "communication", "Communication"
        EQUIPEMENTS = "équipements", "Équipements"
        AUTRE = "autre", "Autre"

    class Statut(models.TextChoices):
        PREVU = "prévu", "Prévu"
        REALISE = "réalisé", "Réalisé"
        ANNULE = "annulé", "Annulé"

    id_depense = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=150)
    categorie = models.CharField(max_length=20, choices=Categorie.choices)
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    date_depense = models.DateField()
    justificatif = models.FileField(upload_to="depenses/justificatifs/", blank=True, null=True)
    responsable = models.ForeignKey(
        "rh.Personnel", on_delete=models.PROTECT, db_column="id_responsable", related_name="depenses_gerees"
    )
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, db_column="id_annee", related_name="depenses")
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.REALISE)

    class Meta:
        db_table = "depense"
        verbose_name = "Dépense"
        verbose_name_plural = "Dépenses"
        constraints = [models.CheckConstraint(condition=models.Q(montant__gt=0), name="chk_depense_positive")]
        indexes = [
            models.Index(fields=["categorie"], name="idx_depense_categorie"),
            models.Index(fields=["date_depense"], name="idx_depense_date"),
            models.Index(fields=["annee"], name="idx_depense_annee"),
        ]

    def __str__(self):
        return f"{self.libelle} — {self.montant}"


class Budget(models.Model):
    class Categorie(models.TextChoices):
        RECETTES = "recettes", "Recettes"
        DEPENSES = "dépenses", "Dépenses"

    id_budget = models.AutoField(primary_key=True)
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, db_column="id_annee", related_name="budgets")
    poste_budgetaire = models.CharField(max_length=100)
    categorie = models.CharField(max_length=10, choices=Categorie.choices)
    montant_prevu = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_realise = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        db_table = "budget"
        verbose_name = "Budget"
        verbose_name_plural = "Budgets"
        constraints = [
            models.UniqueConstraint(fields=["annee", "poste_budgetaire"], name="uk_budget_annee_poste")
        ]
        indexes = [models.Index(fields=["annee"], name="idx_budget_annee")]

    def __str__(self):
        return f"{self.poste_budgetaire} ({self.annee})"
