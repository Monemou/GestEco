# École Privée — Application mobile (Flutter)

Application pour **élèves/parents** (consultation : notes, bulletins publiés, absences,
paiements, emploi du temps) et **enseignants** (saisie rapide de notes et d'absences).
L'administration complète (RH, finances, tous les modules) reste sur le panel Vue.js —
volontairement hors scope mobile.

## ⚠️ Étape indispensable avant de lancer le projet

Le SDK Flutter n'était pas disponible dans l'environnement où ce code a été généré : je n'ai
donc **pas pu exécuter `flutter create`, `flutter pub get` ni `flutter analyze`** pour ce
projet, contrairement au backend Django et au frontend Vue.js qui ont été testés de bout en
bout. Le dossier ne contient que `lib/`, `pubspec.yaml` et `analysis_options.yaml` — il
manque les dossiers de plateforme (`android/`, `ios/`, `web/`...) que Flutter génère
automatiquement.

**Pour démarrer, sur une machine où Flutter est installé (version stable récente,
Flutter 3.22 ou plus — pour Material 3 / `ColorScheme.fromSeed` à jour) :**

```bash
cd mobile
flutter create --org com.ecoleprivee --project-name ecole_privee_mobile .
```

Cette commande génère `android/`, `ios/`, etc. **sans écraser** `lib/`, `pubspec.yaml` ni
`analysis_options.yaml` déjà présents (Flutter détecte le projet existant et ne régénère que
ce qui manque). Ensuite :

```bash
flutter pub get
flutter analyze          # à faire impérativement — ce code n'a pas été vérifié par le compilateur
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000   # émulateur Android
```

Si `flutter analyze` remonte des erreurs, ce sont très probablement des broutilles (import
manquant, léger changement d'API entre versions de packages) plutôt qu'un problème
d'architecture — n'hésitez pas à me les soumettre pour correction.

**Relecture manuelle effectuée** (en l'absence de compilateur) : vérification de l'équilibre
des accolades sur tous les fichiers, et correction de 3 points de compatibilité identifiés à
la lecture — `DropdownButtonFormField` (paramètre `value` plutôt que `initialValue`, plus
universellement supporté), `Color.withOpacity()` plutôt que `withValues()` (plus récent),
et `ColorScheme.fromSeed()` simplifié puis complété via `.copyWith()` plutôt que des
paramètres de surcharge qui n'existent que dans les versions Flutter très récentes.

## Configuration de l'URL de l'API

Voir `lib/core/constants.dart`. Par défaut : `http://10.0.2.2:8000` (alias de `localhost`
depuis un émulateur Android). Ajustez selon votre cible :

```bash
# Simulateur iOS
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000

# Appareil physique (remplacer par l'IP locale de votre machine)
flutter run --dart-define=API_BASE_URL=http://192.168.1.42:8000
```

## Architecture

```
lib/
├── core/
│   ├── constants.dart      URL de l'API (configurable via --dart-define)
│   ├── theme.dart           Thème Material 3 — même identité que le frontend Vue.js
│   ├── token_storage.dart   Stockage sécurisé des JWT (Keychain/Keystore)
│   └── api_client.dart      Client Dio + rafraîchissement automatique du token
├── models/
│   └── models.dart           Modèles de données (Eleve, Note, AbsenceEleve, Paiement...)
├── services/
│   └── auth_provider.dart    Session + détection du rôle (staff vs famille)
├── widgets/
│   ├── stamp_badge.dart      Badge "cachet" — même élément signature que le frontend
│   └── state_widgets.dart    Chargement / erreur / liste vide / carte de registre
└── screens/
    ├── auth/login_screen.dart
    ├── home/home_screen.dart          Menu par rôle, sélecteur d'enfant (comptes famille)
    ├── notes/                          Consultation (famille) + saisie (enseignant)
    ├── absences/                       Consultation (famille) + saisie (enseignant)
    ├── bulletins/                      Consultation (famille, bulletins publiés uniquement)
    ├── paiements/                      Consultation (famille)
    └── emploi_temps/                   Consultation (staff + famille)
```

## Détection du rôle

Comme il n'existe pas d'endpoint "qui suis-je" côté backend, `AuthProvider` déduit le rôle en
interrogeant `/api/rh/personnel/` (filtré côté serveur pour ne renvoyer que le compte
connecté) puis, à défaut, `/api/eleves/eleves/` (qui renvoie soit l'élève lui-même, soit tous
les enfants liés à un compte parent — familles avec plusieurs enfants gérées nativement).

## Identité visuelle

Même palette et typographie que le frontend Vue.js (`lib/core/theme.dart`) : indigo/ambre,
Fraunces pour les titres, IBM Plex Sans pour l'interface, IBM Plex Mono pour les données de
registre (notes, montants, dates). Le badge `StampBadge` reprend l'esthétique du `.cachet`
CSS du frontend — un même élément signature décliné nativement en Flutter.

## Portée volontairement limitée

Cette première version couvre les usages mobiles prioritaires. Non couverts pour l'instant
(gérés côté Vue.js) : gestion administrative complète, RH, finances détaillées (budget,
dépenses), création d'événements, communications. Le pattern de `notes_screen.dart` /
`saisie_note_screen.dart` peut être répliqué pour étendre la couverture si besoin.
