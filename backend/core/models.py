from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class AnneeScolaire(models.Model):
    id_annee = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=20, unique=True, help_text="Ex: 2025-2026")
    date_debut = models.DateField()
    date_fin = models.DateField()
    est_courante = models.BooleanField(default=False)

    class Meta:
        db_table = "annee_scolaire"
        verbose_name = "Année scolaire"
        verbose_name_plural = "Années scolaires"
        ordering = ["-date_debut"]

    def clean(self):
        if self.date_fin and self.date_debut and self.date_fin <= self.date_debut:
            raise ValidationError("La date de fin doit être postérieure à la date de début.")

    def save(self, *args, **kwargs):
        self.full_clean()
        if self.est_courante:
            AnneeScolaire.objects.exclude(pk=self.pk).update(est_courante=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.libelle


class Niveau(models.Model):
    class Cycle(models.TextChoices):
        PRIMAIRE = "primaire", "Primaire"
        COLLEGE = "collège", "Collège"
        LYCEE = "lycée", "Lycée"
        SUPERIEUR = "supérieur", "Supérieur"

    id_niveau = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=50, unique=True, help_text="Ex: 6ème, Terminale S, Licence 1")
    cycle = models.CharField(max_length=20, choices=Cycle.choices)
    ordre = models.PositiveIntegerField(help_text="Position dans le cycle")

    class Meta:
        db_table = "niveau"
        verbose_name = "Niveau"
        verbose_name_plural = "Niveaux"
        ordering = ["ordre"]

    def __str__(self):
        return self.libelle


class Salle(models.Model):
    class TypeSalle(models.TextChoices):
        COURS = "cours", "Cours"
        LABORATOIRE = "laboratoire", "Laboratoire"
        SPORT = "sport", "Sport"
        INFORMATIQUE = "informatique", "Informatique"
        BIBLIOTHEQUE = "bibliothèque", "Bibliothèque"
        POLYVALENTE = "polyvalente", "Polyvalente"

    id_salle = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=50, unique=True)
    type = models.CharField(max_length=20, choices=TypeSalle.choices)
    capacite = models.PositiveIntegerField()
    batiment = models.CharField(max_length=50)
    etage = models.SmallIntegerField(default=0)
    equipements = models.TextField(blank=True, null=True, help_text="Liste des équipements disponibles")
    est_active = models.BooleanField(default=True)

    class Meta:
        db_table = "salle"
        verbose_name = "Salle"
        verbose_name_plural = "Salles"
        ordering = ["batiment", "etage", "nom"]

    def __str__(self):
        return f"{self.nom} ({self.batiment})"


class Filiere(models.Model):
    """
    Filière du lycée (Scientifique-Mathématiques, Sciences Expérimentales,
    Sciences Sociales...). Volontairement NON liée à un Niveau précis : une
    même filière (ex: SM) s'applique à plusieurs niveaux (1ère, Terminale).
    Le lien avec un niveau se fait au point d'usage (Classe.filiere,
    MatiereNiveauCoefficient) plutôt qu'ici, pour éviter de dupliquer la
    filière une fois par niveau.
    """

    id_filiere = models.AutoField(primary_key=True)
    code = models.CharField(max_length=10, unique=True, help_text="Ex: SM, SE, SS")
    libelle = models.CharField(max_length=80, help_text="Ex: Sciences Mathématiques")
    ordre = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "filiere"
        verbose_name = "Filière"
        verbose_name_plural = "Filières"
        ordering = ["ordre"]

    def __str__(self):
        return self.code


class JournalActivite(models.Model):
    """
    Journal d'activité — "qui a fait quoi et quand" sur l'ensemble de l'application.
    Alimenté automatiquement par des signaux Django (post_save/post_delete) sur les
    modèles métier — voir core/signals.py. Lecture réservée à la direction (le poste
    "Fondateur" y a accès comme n'importe quel poste de type direction).
    """

    class Action(models.TextChoices):
        CREATION = "création", "Création"
        MODIFICATION = "modification", "Modification"
        SUPPRESSION = "suppression", "Suppression"

    id_journal = models.AutoField(primary_key=True)
    horodatage = models.DateTimeField(auto_now_add=True)
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="actions_journal"
    )
    action = models.CharField(max_length=15, choices=Action.choices)
    modele = models.CharField(max_length=100, help_text="Ex: eleves.Eleve")
    objet_id = models.CharField(max_length=50)
    objet_repr = models.CharField(max_length=255, help_text="Représentation textuelle de l'objet au moment de l'action")

    class Meta:
        db_table = "journal_activite"
        verbose_name = "Entrée du journal d'activité"
        verbose_name_plural = "Journal d'activité"
        ordering = ["-horodatage"]
        indexes = [
            models.Index(fields=["-horodatage"], name="idx_journal_horodatage"),
            models.Index(fields=["utilisateur"], name="idx_journal_utilisateur"),
            models.Index(fields=["modele"], name="idx_journal_modele"),
        ]

    def __str__(self):
        return f"{self.horodatage} — {self.utilisateur} — {self.action} — {self.modele}#{self.objet_id}"
