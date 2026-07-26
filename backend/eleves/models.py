from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from core.models import AnneeScolaire, Filiere, Niveau, Salle


class Classe(models.Model):
    id_classe = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=30, help_text="Ex: 6ème A, Terminale SM 2")
    niveau = models.ForeignKey(Niveau, on_delete=models.PROTECT, db_column="id_niveau", related_name="classes")
    filiere = models.ForeignKey(
        Filiere, on_delete=models.PROTECT, db_column="id_filiere", related_name="classes",
        blank=True, null=True, help_text="Uniquement pour les niveaux du lycée avec filières (1ère, Terminale...)",
    )
    salle = models.ForeignKey(Salle, on_delete=models.PROTECT, db_column="id_salle", related_name="classes")
    effectif_max = models.PositiveIntegerField(default=35)
    enseignant_principal = models.ForeignKey(
        "rh.Personnel", on_delete=models.PROTECT, db_column="id_enseignant_principal", related_name="classes_dirigees"
    )

    class Meta:
        db_table = "classe"
        verbose_name = "Classe"
        verbose_name_plural = "Classes"
        constraints = [models.UniqueConstraint(fields=["libelle", "niveau"], name="uk_classe_libelle_niveau")]
        indexes = [
            models.Index(fields=["niveau"], name="idx_classe_niveau"),
            models.Index(fields=["salle"], name="idx_classe_salle"),
            models.Index(fields=["filiere"], name="idx_classe_filiere"),
        ]
        ordering = ["niveau__ordre", "libelle"]

    def __str__(self):
        return self.libelle


class Eleve(models.Model):
    class Sexe(models.TextChoices):
        M = "M", "Masculin"
        F = "F", "Féminin"

    class Statut(models.TextChoices):
        ACTIF = "actif", "Actif"
        INACTIF = "inactif", "Inactif"
        TRANSFERE = "transféré", "Transféré"
        DIPLOME = "diplômé", "Diplômé"

    id_eleve = models.AutoField(primary_key=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="eleve"
    )
    nom = models.CharField(max_length=80)
    prenom = models.CharField(max_length=80)
    date_naissance = models.DateField()
    lieu_naissance = models.CharField(max_length=100)
    sexe = models.CharField(max_length=1, choices=Sexe.choices)
    matricule = models.CharField(max_length=20, unique=True)
    nationalite = models.CharField(max_length=50, default="Française")
    adresse = models.TextField()
    photo = models.ImageField(upload_to="eleves/photos/", blank=True, null=True)
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.ACTIF)
    niveau = models.ForeignKey(Niveau, on_delete=models.PROTECT, db_column="id_niveau", related_name="eleves")
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "eleve"
        verbose_name = "Élève"
        verbose_name_plural = "Élèves"
        indexes = [
            models.Index(fields=["statut"], name="idx_eleve_statut"),
            models.Index(fields=["niveau"], name="idx_eleve_niveau"),
        ]
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"


class ParentTuteur(models.Model):
    class LienParente(models.TextChoices):
        PERE = "père", "Père"
        MERE = "mère", "Mère"
        TUTEUR = "tuteur légal", "Tuteur légal"
        AUTRE = "autre", "Autre"

    id_parent = models.AutoField(primary_key=True)
    # ForeignKey (et non OneToOne) : un même compte parent doit pouvoir être lié à
    # PLUSIEURS fiches ParentTuteur, une par enfant scolarisé (famille avec fratrie).
    # Le compte de connexion reste unique (User), mais possède ici un enregistrement
    # ParentTuteur distinct par enfant — voir core/permissions.py::eleves_of_user.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="parent_tuteur_liens",
    )
    nom = models.CharField(max_length=80)
    prenom = models.CharField(max_length=80)
    lien_parente = models.CharField(max_length=15, choices=LienParente.choices)
    telephone = models.CharField(max_length=20)
    telephone2 = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=120, help_text="Peut se répéter : un même parent a une fiche par enfant")
    profession = models.CharField(max_length=100, blank=True, null=True)
    adresse = models.TextField(blank=True, null=True)
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, db_column="id_eleve", related_name="parents")
    est_contact_urgence = models.BooleanField(default=False)

    class Meta:
        db_table = "parent_tuteur"
        verbose_name = "Parent / Tuteur"
        verbose_name_plural = "Parents / Tuteurs"
        indexes = [
            models.Index(fields=["eleve"], name="idx_parent_eleve"),
            models.Index(fields=["email"], name="idx_parent_email"),
        ]
        constraints = [
            models.UniqueConstraint(fields=["user", "eleve"], name="uk_parent_user_eleve")
        ]

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.get_lien_parente_display()})"


class Inscription(models.Model):
    class Statut(models.TextChoices):
        VALIDEE = "validée", "Validée"
        EN_ATTENTE = "en attente", "En attente"
        ANNULEE = "annulée", "Annulée"

    class TypeInscription(models.TextChoices):
        NOUVEAU = "nouveau", "Nouveau"
        REDOUBLANT = "redoublant", "Redoublant"
        TRANSFERE = "transféré", "Transféré"

    id_inscription = models.AutoField(primary_key=True)
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, db_column="id_eleve", related_name="inscriptions")
    annee_scolaire = models.ForeignKey(
        AnneeScolaire, on_delete=models.PROTECT, db_column="id_annee_scolaire", related_name="inscriptions"
    )
    classe = models.ForeignKey(Classe, on_delete=models.PROTECT, db_column="id_classe", related_name="inscriptions")
    date_inscription = models.DateField()
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.EN_ATTENTE)
    type_inscription = models.CharField(max_length=15, choices=TypeInscription.choices, default=TypeInscription.NOUVEAU)
    documents_fournis = models.TextField(blank=True, null=True)
    observation = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "inscription"
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"
        constraints = [
            models.UniqueConstraint(fields=["eleve", "annee_scolaire"], name="uk_inscription_eleve_annee")
        ]
        indexes = [
            models.Index(fields=["classe"], name="idx_inscription_classe"),
            models.Index(fields=["annee_scolaire"], name="idx_inscription_annee"),
            models.Index(fields=["statut"], name="idx_inscription_statut"),
        ]

    def clean(self):
        if self.classe_id and self.classe.effectif_max is not None and self.statut == self.Statut.VALIDEE:
            effectif_actuel = Inscription.objects.filter(
                classe=self.classe, statut=self.Statut.VALIDEE
            ).exclude(pk=self.pk).count()
            if effectif_actuel >= self.classe.effectif_max:
                raise ValidationError("Effectif maximum atteint pour cette classe.")

    def __str__(self):
        return f"{self.eleve} — {self.classe} ({self.annee_scolaire})"
