# École Privée — Système de gestion scolaire

Monorepo complet : backend Django (API REST), frontend Vue.js (panel d'administration),
application mobile Flutter (élèves, parents, enseignants).

```
ecole_privee_fullstack/
├── backend/     Django + Django REST Framework + JWT
├── frontend/    Vue 3 + Vite + Pinia
└── mobile/      Flutter (élèves/parents/enseignants)
```

## Statut du projet — Phases A à E complètes ✅

### Phase A — Schéma matières
- Modèle `Matiere` indépendant du niveau (une matière = un seul enregistrement), avec
  disciplines (auto-référence `discipline_parente`, ex : Dictée/Rédaction sous Français).
- `MatiereNiveauCoefficient` : coefficients par niveau **et** par filière (SM/SE/SS au lycée).
- `Filiere` en table autonome, liée à `Classe` et aux coefficients — pas dupliquée par niveau.
- `seed_reference_data` étendu : filières, 12 matières + 3 disciplines, 125 coefficients
  pré-remplis (valeurs illustratives, à ajuster au barème officiel guinéen).
- **Bug corrigé** : Django REST Framework n'appelle jamais `Model.clean()` automatiquement —
  plusieurs règles métier (conflits de créneaux, effectifs max, cohérence de dates) étaient
  silencieusement ignorées par l'API. Corrigé via un mixin réutilisable `ModelCleanValidateMixin`.

### Phase B — Rôles & personnel
- **Restriction enseignant** : un enseignant ne voit/modifie que les élèves de ses propres
  classes (cours donnés ou classe dont il est principal) — en lecture ET en écriture.
- **Journal d'activité** : traçabilité automatique (qui a fait quoi, quand) via signaux Django,
  consultable par la direction uniquement.
- **Gestion des utilisateurs** : création de comptes + attribution de privilège par liaison à
  un profil (Personnel/Élève/Parent) — pas de système de permissions séparé à maintenir.
- **Wizard Personnel** : à la création d'un enseignant, attribution niveau → matières
  (uniquement pour le secondaire ; le primaire n'a pas besoin de cette précision).
- **Bug corrigé** : le frontend ne détectait jamais correctement le rôle direction
  (`poste_type` manquant côté API).

### Phase C — Filtres de champs
- Champs de sélection filtrés par fonction : chauffeur → poste "chauffeur", enseignant →
  poste "enseignant", matière du créneau → matières affectées à l'enseignant sélectionné.

### Phase D — Bulletins
- Calcul automatique : moyenne pondérée (note × coefficient / somme des coefficients),
  rang (méthode compétition, ex-æquo gérés), appréciation suggérée.
- Page d'impression dédiée avec `window.print()` (impression + export PDF natif navigateur,
  sans dépendance supplémentaire).

### Phase E — Ergonomie
- Formulaire "Nouvel élève" en assistant à 3 étapes : Élève → Parents & tuteurs → Inscription.
- Saisie de notes en lot : par élève (plusieurs notes à la suite) ou par matière/classe
  (avance automatiquement élève par élève).
- Action "Détail" généralisée (composant réutilisable `DetailModal`) sur 8 modules.

### Mobile (Flutter)
- Authentification JWT, détection de rôle (staff vs famille, multi-enfants géré nativement).
- Écrans élèves/parents (notes, bulletins publiés, absences, paiements, emploi du temps) et
  enseignants (saisie de notes/absences).
- ⚠️ Écrit sans compilateur Flutter disponible côté génération — corrigé collaborativement
  avec des retours `flutter analyze` réels (voir section Historique de debug ci-dessous).

## Démarrage rapide

### Backend

```bash
cd backend
python -m venv venv && venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_reference_data
python manage.py createsuperuser
python manage.py runserver
```

### Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

### Mobile

```bash
cd mobile
flutter create --org com.ecoleprivee --project-name ecole_privee_mobile .
flutter pub get
flutter analyze
flutter run --dart-define=API_BASE_URL=http://<IP_DU_PC>:8000
```

## Points d'attention connus

- **Un compte Django superuser n'a pas de fiche Personnel liée par défaut** — normal, mais
  signifie qu'il ne peut ni saisir de notes ni apparaître avec un rôle métier tant qu'on ne
  le lie pas à une fiche Personnel/Élève/Parent (module Utilisateurs).
- **Test sur téléphone Android physique** (pas émulateur) :
  - Utiliser l'IP locale du PC (`ipconfig` → IPv4), pas `127.0.0.1` ni `10.0.2.2`.
  - Backend à lancer avec `python manage.py runserver 0.0.0.0:8000` (sinon invisible depuis
    le réseau local).
  - `ALLOWED_HOSTS` doit inclure l'IP du PC (ou `"*"` en développement).
  - Pare-feu Windows : autoriser le port 8000 en entrant (`New-NetFirewallRule` en admin, ou
    interface graphique du pare-feu).
  - CORS ne concerne que les navigateurs (Chrome web) — inutile de le configurer pour l'app
    Android native.
- **Test sur Chrome (Flutter web)** : CORS s'applique — ajouter l'origine de l'app Flutter web
  à `CORS_ALLOWED_ORIGINS` dans `backend/config/settings.py`.
- **`adb` introuvable** : ajouter `<SDK Android>\platform-tools` au PATH système (trouver le
  chemin du SDK via `flutter doctor -v`).

## Git — gestion des versions

Dépôt initialisé à la racine (`ecole_privee_fullstack14/`), avec un `.gitignore` couvrant les
trois sous-projets (venv, node_modules, build Flutter, fichiers `.env`, base SQLite locale).

Convention suggérée pour les commits : un commit par correctif ou étape stable, et un tag Git
pour chaque jalon important (ex : `git tag -a phase-E-complete -m "..."`) — permet de revenir
précisément à une version antérieure avec `git checkout <tag-ou-hash>`.

## Historique de debug notable (mobile)

Le code Flutter a été écrit sans compilateur disponible côté génération, puis corrigé
progressivement à partir des vrais retours de `flutter analyze`/`flutter run` :
- `CardTheme` → `CardThemeData` (renommage Flutter 3.27+, la classe historique n'est plus
  assignable directement au champ `ThemeData.cardTheme`).
- `test/widget_test.dart` référençait `MyApp` (template par défaut de `flutter create`) au
  lieu de `EcolePriveeApp`, le vrai widget racine du projet.
- Messages d'erreur de connexion trop génériques dans `AuthProvider.login()` — différenciés
  entre erreur réseau (backend injoignable) et identifiants réellement incorrects (401).

Les avertissements `info` restants (`deprecated_member_use` sur `value`/`withOpacity`) sont
sans conséquence — API dépréciées mais toujours fonctionnelles.
