/// Modèles de données — volontairement simples (Map-based getters) plutôt que
/// des classes générées, pour rester lisibles et faciles à étendre à mesure
/// que de nouveaux champs sont exposés par l'API.

class Personnel {
  final int id;
  final String nom;
  final String prenom;
  final String? posteType;
  final String? posteIntitule;

  Personnel({required this.id, required this.nom, required this.prenom, this.posteType, this.posteIntitule});

  factory Personnel.fromJson(Map<String, dynamic> json) => Personnel(
        id: json['id_personnel'],
        nom: json['nom'] ?? '',
        prenom: json['prenom'] ?? '',
        posteIntitule: json['poste_intitule'],
      );

  String get displayName => '$prenom $nom';
}

class Eleve {
  final int id;
  final String nom;
  final String prenom;
  final String matricule;
  final String statut;
  final String? niveauLibelle;

  Eleve({
    required this.id,
    required this.nom,
    required this.prenom,
    required this.matricule,
    required this.statut,
    this.niveauLibelle,
  });

  factory Eleve.fromJson(Map<String, dynamic> json) => Eleve(
        id: json['id_eleve'],
        nom: json['nom'] ?? '',
        prenom: json['prenom'] ?? '',
        matricule: json['matricule'] ?? '',
        statut: json['statut'] ?? '',
        niveauLibelle: json['niveau_libelle'],
      );

  String get displayName => '$prenom $nom';
}

class Note {
  final int id;
  final String eleveNom;
  final String matiereLibelle;
  final double valeur;
  final String typeEval;
  final String dateEval;
  final String? commentaire;

  Note({
    required this.id,
    required this.eleveNom,
    required this.matiereLibelle,
    required this.valeur,
    required this.typeEval,
    required this.dateEval,
    this.commentaire,
  });

  factory Note.fromJson(Map<String, dynamic> json) => Note(
        id: json['id_note'],
        eleveNom: json['eleve_nom'] ?? '',
        matiereLibelle: json['matiere_libelle'] ?? '',
        valeur: double.tryParse(json['valeur'].toString()) ?? 0,
        typeEval: json['type_eval'] ?? '',
        dateEval: json['date_eval'] ?? '',
        commentaire: json['commentaire'],
      );
}

class AbsenceEleve {
  final int id;
  final String eleveNom;
  final String dateAbsence;
  final String type;
  final bool estRetard;
  final String? motif;

  AbsenceEleve({
    required this.id,
    required this.eleveNom,
    required this.dateAbsence,
    required this.type,
    required this.estRetard,
    this.motif,
  });

  factory AbsenceEleve.fromJson(Map<String, dynamic> json) => AbsenceEleve(
        id: json['id_absence'],
        eleveNom: json['eleve_nom'] ?? '',
        dateAbsence: json['date_absence'] ?? '',
        type: json['type'] ?? '',
        estRetard: json['est_retard'] ?? false,
        motif: json['motif'],
      );
}

class Paiement {
  final int id;
  final String numeroRecu;
  final String eleveNom;
  final String fraisType;
  final String montantPaye;
  final String modePaiement;
  final String statut;
  final String datePaiement;

  Paiement({
    required this.id,
    required this.numeroRecu,
    required this.eleveNom,
    required this.fraisType,
    required this.montantPaye,
    required this.modePaiement,
    required this.statut,
    required this.datePaiement,
  });

  factory Paiement.fromJson(Map<String, dynamic> json) => Paiement(
        id: json['id_paiement'],
        numeroRecu: json['numero_recu'] ?? '',
        eleveNom: json['eleve_nom'] ?? '',
        fraisType: json['frais_type'] ?? '',
        montantPaye: json['montant_paye']?.toString() ?? '0',
        modePaiement: json['mode_paiement'] ?? '',
        statut: json['statut'] ?? '',
        datePaiement: json['date_paiement'] ?? '',
      );
}

class Bulletin {
  final int id;
  final String eleveNom;
  final String periodeLibelle;
  final String moyenneGenerale;
  final int? rang;
  final String decision;
  final bool estPublie;
  final String? appreciation;

  Bulletin({
    required this.id,
    required this.eleveNom,
    required this.periodeLibelle,
    required this.moyenneGenerale,
    required this.decision,
    required this.estPublie,
    this.rang,
    this.appreciation,
  });

  factory Bulletin.fromJson(Map<String, dynamic> json) => Bulletin(
        id: json['id_bulletin'],
        eleveNom: json['eleve_nom'] ?? '',
        periodeLibelle: json['periode']?.toString() ?? '',
        moyenneGenerale: json['moyenne_generale']?.toString() ?? '0',
        rang: json['rang'],
        decision: json['decision'] ?? '',
        estPublie: json['est_publie'] ?? false,
        appreciation: json['appreciation'],
      );
}

class Creneau {
  final int id;
  final String jour;
  final String heureDebut;
  final String heureFin;
  final String matiereLibelle;
  final String enseignantNom;
  final String salleNom;

  Creneau({
    required this.id,
    required this.jour,
    required this.heureDebut,
    required this.heureFin,
    required this.matiereLibelle,
    required this.enseignantNom,
    required this.salleNom,
  });

  factory Creneau.fromJson(Map<String, dynamic> json) => Creneau(
        id: json['id_creneau'],
        jour: json['jour'] ?? '',
        heureDebut: json['heure_debut'] ?? '',
        heureFin: json['heure_fin'] ?? '',
        matiereLibelle: json['matiere_libelle'] ?? '',
        enseignantNom: json['enseignant_nom'] ?? '',
        salleNom: json['salle_nom'] ?? '',
      );
}
