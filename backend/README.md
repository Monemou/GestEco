# École Privée — Backend Django

Système de gestion scolaire complet basé sur le schéma `schema_ecole_privee.sql` (35 tables, 7 modules).

## Architecture

Le projet est découpé en 7 apps Django, chacune correspondant à un module métier :

| App              | Contenu                                                              |
|-------------------|-----------------------------------------------------------------------|
| `core`            | Année scolaire, Niveaux, Salles (référentiel partagé)                |
| `eleves`          | Classes, Élèves, Parents/Tuteurs, Inscriptions                       |
| `rh`              | Postes, Personnel, Contrats, Congés, Évaluations, Attribution matières |
| `finances`        | Frais de scolarité, Paiements, Remises/Bourses, Dépenses, Budget      |
| `pedagogie`       | Matières, Périodes d'évaluation, Notes, Bulletins, Absences élèves   |
| `emploi_temps`    | Emplois du temps, Créneaux, Remplacements, Vacations de salle        |
| `infrastructure`  | Maintenance, Cantine (menus/inscriptions), Transport scolaire        |
| `evenements`      | Événements, Participations, Communications                          |

Chaque modèle reproduit fidèlement les colonnes, contraintes (`CHECK`, `UNIQUE`), index et clés étrangères du
schéma SQL d'origine, avec un `db_column` explicite quand nécessaire pour rester alignable avec le schéma MySQL.

## Démarrage rapide (développement — SQLite)

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python3 manage.py migrate
python3 manage.py seed_reference_data   # charge année scolaire, niveaux, postes de base
python3 manage.py createsuperuser
python3 manage.py runserver
```

Admin Django : http://127.0.0.1:8000/admin/

## Basculer sur MySQL (le schéma d'origine)

1. Installer le driver : `pip install mysqlclient --break-system-packages`
2. Créer la base MySQL et l'utilisateur correspondants
3. Dans `.env` :
   ```
   DB_ENGINE=mysql
   DB_NAME=ecole_privee
   DB_USER=votre_utilisateur
   DB_PASSWORD=votre_mot_de_passe
   DB_HOST=localhost
   DB_PORT=3306
   ```
4. `python3 manage.py migrate`

Les migrations Django recréeront les 35 tables avec les mêmes noms, colonnes, contraintes et index que
`schema_ecole_privee.sql` (les vues SQL du fichier d'origine — `v_paiements_eleve`, `v_moyennes_eleve`,
`v_effectifs_classes`, `v_absences_resume` — devront être ajoutées séparément via une migration `RunSQL`
si vous souhaitez les conserver côté base ; sinon elles peuvent être recréées comme des querysets Django).

## Authentification (JWT)

```
POST /api/auth/login/     { "username": "...", "password": "..." }  -> { access, refresh }
POST /api/auth/refresh/   { "refresh": "..." }                       -> { access }
```

Le modèle `Personnel`, `Eleve` et `ParentTuteur` possèdent chacun un champ `user` (OneToOne vers
`auth.User`) permettant de lier un compte de connexion à une fiche métier — utile pour les rôles
(enseignant, élève, parent) côté API et côté Flutter.

## API REST

Tous les modules exposent des endpoints CRUD standards sous `/api/<module>/`, avec pagination,
recherche (`?search=`), tri (`?ordering=`) et filtres par champ (`?champ=valeur`) :

| Préfixe                  | Endpoints principaux                                                        |
|---------------------------|-------------------------------------------------------------------------------|
| `/api/core/`              | `annees-scolaires/`, `niveaux/`, `salles/`                                   |
| `/api/eleves/`            | `classes/`, `eleves/`, `parents-tuteurs/`, `inscriptions/`                    |
| `/api/rh/`                | `postes/`, `personnel/`, `contrats/`, `conges-absences/`, `enseignant-matiere/`, `evaluations-personnel/` |
| `/api/finances/`          | `frais-scolarite/`, `paiements/`, `remises-bourses/`, `depenses/`, `budgets/` |
| `/api/pedagogie/`         | `matieres/`, `periodes-eval/`, `notes/`, `bulletins/`, `absences-eleves/`     |
| `/api/emploi-temps/`      | `emplois-temps/`, `creneaux/`, `remplacements/`, `vacations-salle/`          |
| `/api/infrastructure/`    | `maintenance/`, `cantine-menus/`, `cantine-inscriptions/`, `transport/`, `eleve-transport/` |
| `/api/evenements/`        | `evenements/`, `participations/`, `communications/`                          |

### Rôles & permissions

Il n'y a pas de champ `role` séparé : le rôle est déduit du profil lié au compte utilisateur
(`Personnel`, `Eleve` ou `ParentTuteur` — chacun a un champ `user` OneToOne), plus `is_staff` /
`is_superuser` pour la direction. Voir `core/permissions.py`.

| Rôle                       | Détection                                    | Accès résumé                                                             |
|------------------------------|-----------------------------------------------|-----------------------------------------------------------------------------|
| Direction / admin            | `is_staff`/`is_superuser`, ou `Personnel.poste.type == "direction"` | Accès complet à tous les modules                        |
| Personnel administratif      | `Personnel.poste.type == "administratif"`     | Écriture sur finances (caissier), lecture large                          |
| Enseignant                   | `Personnel.poste.type == "enseignant"`        | Écriture sur notes/absences/emploi du temps, lecture élèves               |
| Parent                       | Profil `ParentTuteur` lié                     | Lecture seule de son enfant : notes, bulletins publiés, absences, paiements, transport, cantine |
| Élève                        | Profil `Eleve` lié                            | Lecture seule de ses propres données (idem parent)                       |

**Familles avec plusieurs enfants** : un compte parent (`User`) peut être lié à plusieurs fiches
`ParentTuteur` — une par enfant scolarisé, partageant le même compte de connexion. L'API et les
permissions (`eleves_of_user()`) agrègent automatiquement tous les enfants liés à un compte parent.
Une contrainte d'unicité (`user`, `eleve`) évite les doublons de liaison.

Certaines données restent strictement réservées à la direction même en lecture : contrats
(salaires) et évaluations RH du personnel (`core/permissions.py::IsDirectionOrRH`).

### Test rapide

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"..."}'
# -> { "access": "...", "refresh": "..." }

curl http://127.0.0.1:8000/api/eleves/eleves/ -H "Authorization: Bearer <access>"
```

## Prochaines phases

- **Phase 3** — Frontend Vue.js (interface d'administration : gestion élèves, notes, finances, RH).
- **Phase 4** — App mobile Flutter (élèves/parents : notes, absences, paiements, emploi du temps ;
  enseignants : saisie de notes/absences).

## Statut

- ✅ **Phase 1** — Projet Django, 35 modèles/migrations validés, admin Django configuré.
- ✅ **Phase 2** — API REST complète (35 modèles, CRUD, pagination, recherche, filtres),
  authentification JWT, permissions par rôle testées et fonctionnelles.
- ⬜ Phase 3 — Frontend Vue.js
- ⬜ Phase 4 — App mobile Flutter
