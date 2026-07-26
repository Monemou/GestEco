# École Privée — Frontend (Vue 3 + Vite)

Interface d'administration pour le personnel de l'établissement (direction, enseignants,
personnel administratif). Les vues élève/parent en lecture seule sont couvertes côté API
(voir `backend/README.md`) mais n'ont pas d'interface dédiée pour l'instant — probablement
plus pertinent pour l'app Flutter en Phase 4.

## Stack

- **Vue 3** (Composition API, `<script setup>`)
- **Vite** — build & dev server
- **Vue Router 4** — navigation, garde d'authentification
- **Pinia** — état global (session utilisateur)
- **Axios** — client HTTP, avec rafraîchissement automatique du token JWT expiré

## Démarrage

```bash
npm install
cp .env.example .env    # ajuster VITE_API_BASE_URL si besoin
npm run dev
```

## Identité visuelle

Le projet n'utilise pas de template générique — quelques partis pris pour un outil
d'administration scolaire francophone :

- **Couleurs** (`src/assets/design-tokens.css`) : indigo profond (`--color-indigo`) comme
  couleur de marque, ambre (`--color-amber`) comme accent d'action, fond papier chaud
  (`--color-paper`) plutôt qu'un blanc/gris neutre de SaaS générique.
- **Typographie** : `Fraunces` (serif) pour les titres et le wordmark, `IBM Plex Sans` pour
  l'interface courante, `IBM Plex Mono` pour tout ce qui relève du registre — matricules,
  montants, dates, identifiants.
- **Élément signature** : le composant `StatusBadge` (`.cachet` en CSS) reprend l'esthétique
  d'un tampon administratif — bordure double, légère rotation — pour tous les champs de
  statut (actif/inactif, validé/en attente...), un clin d'œil aux registres et documents
  administratifs scolaires plutôt qu'un badge de statut SaaS générique.

## Architecture

```
src/
├── api/
│   ├── client.js        Instance Axios + intercepteur JWT (refresh automatique sur 401)
│   └── resources.js      Fabrique CRUD générique + un export par endpoint (35 ressources)
├── stores/
│   └── auth.js            Session utilisateur (login/logout, profil Personnel)
├── router/
│   └── index.js           Routes + garde d'authentification
├── layouts/
│   └── AppLayout.vue      Sidebar + barre supérieure
├── components/
│   ├── DataTable.vue      Tableau générique (slots par colonne, édition/suppression)
│   ├── BaseModal.vue      Modale générique pour les formulaires
│   └── StatusBadge.vue    Badge "cachet" pour les champs de statut
└── views/
    ├── LoginView.vue
    ├── DashboardView.vue
    ├── eleves/             ElevesListView.vue (CRUD complet), ClassesListView.vue
    ├── finances/           PaiementsListView.vue (lecture + saisie, pas de suppression)
    └── rh/                 PersonnelListView.vue (CRUD complet)
```

## Patterns UX avancés

### Formulaire à onglets avec sous-création liée (ex : Élève → Parents)

`ElevesListView.vue` illustre un assistant à deux étapes pour la création (pas l'édition) :
onglet 1 « Élève », onglet 2 « Parents & tuteurs » (optionnel, plusieurs contacts possibles).
Le bouton « Suivant » valide l'onglet courant via `formRef.value.reportValidity()` — les
champs de l'onglet caché sont retirés du DOM par `v-if` (pas `v-show`), ce qui évite les
pièges de validation HTML5 sur des champs masqués. À la soumission finale : création de
l'élève, puis création en série de chaque contact renseigné avec `eleve: <id nouvellement
créé>`. En cas d'échec partiel (élève créé mais un contact échoue), la modale reste ouverte
sur l'onglet Parents pour corriger et réessayer — l'élève n'est pas perdu.

Pour répliquer ce pattern sur un autre module (ex : Personnel → Contrat), dupliquer la
structure `activeTab` / `goToXTab()` / tableau de sous-formulaires + bouclage de création.

### Création rapide d'une option manquante dans un select (`QuickCreateSelect`)

`components/QuickCreateSelect.vue` est un composant générique : un `<select>` classique
accompagné d'un bouton « + » qui ouvre un mini-formulaire de création pour la ressource liée.
À la création, l'élément est automatiquement sélectionné dans le select parent et ajouté à sa
liste d'options (`@created`), sans recharger la page ni perdre le reste du formulaire en
cours de remplissage. Utilisé dans `ClassesListView.vue` pour Salle et Enseignant principal
(deux champs obligatoires qui, en pratique, n'existent pas encore lors des premières saisies).

Pour l'appliquer à un autre champ obligatoire pointant vers une ressource qui peut manquer,
remplacer le `<select v-model="form.x">...</select>` par :

```vue
<QuickCreateSelect
  v-model="form.x"
  label="Mon champ"
  :options="mesOptions"                 <!-- computed: [{ value, label }] -->
  create-title="Nouvel élément"
  :fields="monFormulaireDeCreation"      <!-- [{ key, label, type, required, default, options? }] -->
  :on-submit="(payload) => maRessource.create(payload)"
  :map-to-option="(item) => ({ value: item.id_x, label: item.nom })"
  @created="(item) => maListe.push(item)"
/>
```

Types de champ supportés dans `fields` : `text`, `number`, `date`, `email`, `select` (avec un
tableau `options`). Si la ressource cible a elle-même une dépendance obligatoire non
visible dans le mini-formulaire (ex : `Personnel` a besoin d'un `poste`), l'injecter dans la
fonction `on-submit` plutôt que de l'exposer à l'utilisateur — voir `createEnseignant()` dans
`ClassesListView.vue`, qui déduit automatiquement le poste « Enseignant ».

**Définitions de champs partagées** (`src/api/quickCreateFields.js`) : pour éviter de
dupliquer les mêmes formulaires de création rapide (Personnel, Salle, Année scolaire,
Niveau, Matière, Poste, Élève) dans chaque vue, ce fichier centralise les `fields` réutilisés
partout où c'était pertinent. Déployé sur 14 formulaires : Classes (salle, enseignant),
Personnel (poste), Contrats (personnel), Congés (personnel), Matières (niveau), Périodes
d'évaluation (année), Notes (matière, période), Bulletins (période), Créneaux (matière,
enseignant, salle), Emplois du temps (année), Frais de scolarité (niveau, année), Remises &
bourses (année), Dépenses (personnel, année), Budget (année), Parents & tuteurs (élève),
Inscriptions (année), Événements (organisateur), Transport (chauffeur), Maintenance
(responsable, salle).

**Volontairement non couvert** : Paiements → Frais (le barème de frais doit exister avant
tout encaissement, imbriquer sa création ajouterait de la confusion plutôt que de la
simplicité) ; Absences élèves et Notes/Bulletins/Paiements → Élève (un élève doit déjà être
inscrit — via Classe + Inscription — avant qu'on lui attribue notes/absences/paiements ;
créer l'élève à la volée depuis ces écrans risquerait de laisser une fiche incomplète, sans
classe ni inscription) ; Communications → Classe/Niveau (champs conditionnels, plus rarement
en situation de blocage).

## Modules déjà couverts vs. à ajouter

**Couverts avec CRUD complet (22 vues, sur 25 endpoints "principaux")** : Élèves, Classes,
Inscriptions, Parents/Tuteurs, Matières, Périodes d'évaluation, Notes, Bulletins, Absences
élèves, Emplois du temps, Créneaux, Personnel, Contrats (réservé direction), Congés &
absences, Événements, Communications, Transport, Cantine (menus), Maintenance.
**Couvert en lecture + saisie** : Paiements, Frais de scolarité, Remises & bourses, Dépenses,
Budget (pas de suppression sur Paiements — historique comptable).

**Endpoints API exposés mais sans vue dédiée** (tables de liaison secondaires, moins
prioritaires pour une première version) : Remplacements, Vacations de salle, Participations
aux événements, Inscriptions cantine, Inscriptions transport élève. Le pattern à suivre reste
le même (voir `ClassesListView.vue`) si besoin de les ajouter.

### Comment ajouter un nouveau module

Le pattern est le même partout (voir `ClassesListView.vue` pour l'exemple le plus simple) :

1. La ressource API existe déjà dans `src/api/resources.js` (ou l'ajouter si besoin —
   une ligne : `export const maRessource = createResource("/api/module/endpoint/")`).
2. Créer `src/views/<module>/MaRessourceListView.vue` sur le modèle de `ClassesListView.vue` :
   état (`rows`, `loading`, `showModal`...), `loadAll()`, `<DataTable>` + `<BaseModal>` avec
   formulaire.
3. Ajouter la route dans `src/router/index.js` et l'entrée correspondante dans le menu
   (`nav` dans `src/layouts/AppLayout.vue`).

Compter environ 15-20 minutes par module sur ce modèle, une fois le premier assimilé.

## Rôles côté interface

Le frontend ne masque pas activement les éléments de menu selon le rôle (à faire si
besoin) — c'est l'API qui applique les permissions strictement (un enseignant qui tente de
supprimer un contrat, par exemple, recevra une erreur 403 du backend, affichée dans le
formulaire). Pour une interface vraiment adaptée à chaque rôle, la prochaine étape serait de
lire `authStore.posteType` et de filtrer `nav` dans `AppLayout.vue` en conséquence.
