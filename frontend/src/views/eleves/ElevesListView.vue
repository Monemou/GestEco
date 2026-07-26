<script setup>
import { ref, onMounted, watch } from "vue";
import { eleves, niveaux, parentsTuteurs, classes, anneesScolaires, inscriptions } from "../../api/resources";
import { anneeScolaireFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const niveauxList = ref([]);
const classesList = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const search = ref("");
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

// L'assistant à onglets (Élève -> Parents -> Inscription) n'est utilisé qu'à la
// création. En édition, on garde un formulaire simple sur l'onglet "eleve" uniquement.
const activeTab = ref("eleve");
const formRef = ref(null);

const emptyEleveForm = () => ({
  nom: "",
  prenom: "",
  date_naissance: "",
  lieu_naissance: "",
  sexe: "F",
  matricule: "",
  nationalite: "Guinéenne",
  adresse: "",
  statut: "actif",
  niveau: null,
});
const form = ref(emptyEleveForm());

const emptyParentForm = () => ({
  nom: "",
  prenom: "",
  lien_parente: "père",
  telephone: "",
  telephone2: "",
  email: "",
  profession: "",
  adresse: "",
  est_contact_urgence: false,
});
const parentForms = ref([]);

const emptyInscriptionForm = () => ({
  annee_scolaire: null,
  classe: null,
  date_inscription: new Date().toISOString().slice(0, 10),
  statut: "en attente",
  type_inscription: "nouveau",
});
const inscriptionForm = ref(emptyInscriptionForm());

const columns = [
  { key: "matricule", label: "Matricule", mono: true },
  { key: "nom", label: "Nom" },
  { key: "prenom", label: "Prénom" },
  { key: "niveau_libelle", label: "Niveau" },
  { key: "statut", label: "Statut" },
];

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = [
  { key: "matricule", label: "Matricule", mono: true },
  { key: "nom", label: "Nom" },
  { key: "prenom", label: "Prénom" },
  { key: "sexe", label: "Sexe" },
  { key: "date_naissance", label: "Date de naissance", mono: true },
  { key: "lieu_naissance", label: "Lieu de naissance" },
  { key: "nationalite", label: "Nationalité" },
  { key: "niveau_libelle", label: "Niveau" },
  { key: "statut", label: "Statut" },
  { key: "adresse", label: "Adresse" },
];

function openDetail(row) {
  detailRow.value = row;
  showDetailModal.value = true;
}

const statutTone = { actif: "positif", inactif: "negatif", "transféré": "neutre", "diplômé": "attente" };

async function createAnnee(payload) {
  return anneesScolaires.create(payload);
}
function onAnneeCreated(created) {
  anneesList.value.push(created);
}

async function loadRefs() {
  const [n, c, a] = await Promise.all([
    niveaux.list({ page_size: 100, ordering: "ordre" }),
    classes.list({ page_size: 100 }),
    anneesScolaires.list({ page_size: 20 }),
  ]);
  niveauxList.value = n.results;
  classesList.value = c.results;
  anneesList.value = a.results;
}

async function loadEleves() {
  loading.value = true;
  try {
    const res = await eleves.list({ search: search.value || undefined, page_size: 50 });
    rows.value = res.results;
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  await Promise.all([loadRefs(), loadEleves()]);
});

let searchTimeout;
watch(search, () => {
  clearTimeout(searchTimeout);
  searchTimeout = setTimeout(loadEleves, 300);
});

function openCreate() {
  editingId.value = null;
  activeTab.value = "eleve";
  form.value = emptyEleveForm();
  parentForms.value = [emptyParentForm()];
  inscriptionForm.value = emptyInscriptionForm();
  formError.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id_eleve;
  activeTab.value = "eleve";
  form.value = { ...row, niveau: row.niveau };
  parentForms.value = [];
  formError.value = null;
  showModal.value = true;
}

function addParentForm() {
  parentForms.value.push(emptyParentForm());
}

function removeParentForm(index) {
  parentForms.value.splice(index, 1);
}

// "Suivant" valide l'onglet courant (via la validation native du navigateur,
// restreinte aux champs actuellement montés grâce au v-if) avant de basculer.
function goToParentsTab() {
  if (formRef.value && !formRef.value.reportValidity()) return;
  activeTab.value = "parents";
}

function goToInscriptionTab() {
  // L'onglet Parents n'a pas de champs requis : rien à valider avant d'avancer.
  activeTab.value = "inscription";
}

function goToEleveTab() {
  activeTab.value = "eleve";
}

function goToParentsTabBack() {
  activeTab.value = "parents";
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    let eleveId = editingId.value;
    if (editingId.value) {
      await eleves.update(editingId.value, form.value);
    } else {
      const created = await eleves.create(form.value);
      eleveId = created.id_eleve;
    }

    // Création des parents/tuteurs renseignés (les blocs vides — sans nom — sont ignorés).
    const parentsToCreate = parentForms.value.filter((p) => p.nom.trim() !== "");
    for (const parent of parentsToCreate) {
      await parentsTuteurs.create({ ...parent, eleve: eleveId });
    }

    // Inscription (optionnelle) : uniquement si une classe a été choisie.
    if (!editingId.value && inscriptionForm.value.classe && inscriptionForm.value.annee_scolaire) {
      await inscriptions.create({ ...inscriptionForm.value, eleve: eleveId });
    }

    showModal.value = false;
    await loadEleves();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
    // En cas d'échec en cours de route, l'élève (et éventuellement les parents déjà
    // créés) restent enregistrés : on rafraîchit la liste et on laisse la modale
    // ouverte sur l'onglet où l'erreur est survenue pour permettre de corriger.
    if (!editingId.value) {
      await loadEleves();
    }
  } finally {
    saving.value = false;
  }
}

async function handleDelete(row) {
  if (!confirm(`Supprimer la fiche de ${row.nom} ${row.prenom} ? Cette action est irréversible.`)) return;
  await eleves.remove(row.id_eleve);
  await loadEleves();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Élèves & Inscriptions</span>
        <h1>Registre des élèves</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvel élève</button>
    </div>

    <div class="toolbar">
      <input class="search-input" v-model="search" type="search" placeholder="Rechercher un élève (nom, matricule)…" />
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" show-detail @detail="openDetail" @edit="openEdit" @delete="handleDelete">
      <template #cell-statut="{ row }">
        <StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" />
      </template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail de l'élève" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la fiche élève' : 'Nouvel élève'" @close="showModal = false">
      <!-- Onglets — uniquement affichés à la création -->
      <div class="tabs" v-if="!editingId">
        <button type="button" class="tabs__item" :class="{ 'tabs__item--active': activeTab === 'eleve' }" @click="activeTab = 'eleve'">
          1. Élève
        </button>
        <button type="button" class="tabs__item" :class="{ 'tabs__item--active': activeTab === 'parents' }" @click="goToParentsTab">
          2. Parents & tuteurs <span class="tabs__optional">(optionnel)</span>
        </button>
        <button type="button" class="tabs__item" :class="{ 'tabs__item--active': activeTab === 'inscription' }" @click="goToInscriptionTab">
          3. Inscription <span class="tabs__optional">(optionnel)</span>
        </button>
      </div>

      <form ref="formRef" @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <!-- Onglet 1 : Élève -->
        <div v-if="activeTab === 'eleve'">
          <div class="field-row">
            <div class="field">
              <label>Nom</label>
              <input v-model="form.nom" required />
            </div>
            <div class="field">
              <label>Prénom</label>
              <input v-model="form.prenom" required />
            </div>
          </div>

          <div class="field-row">
            <div class="field">
              <label>Date de naissance</label>
              <input v-model="form.date_naissance" type="date" required />
            </div>
            <div class="field">
              <label>Lieu de naissance</label>
              <input v-model="form.lieu_naissance" required />
            </div>
          </div>

          <div class="field-row">
            <div class="field">
              <label>Sexe</label>
              <select v-model="form.sexe">
                <option value="F">Féminin</option>
                <option value="M">Masculin</option>
              </select>
            </div>
            <div class="field">
              <label>Matricule</label>
              <input v-model="form.matricule" required />
            </div>
          </div>

          <div class="field-row">
            <div class="field">
              <label>Niveau</label>
              <select v-model="form.niveau" required>
                <option v-for="n in niveauxList" :key="n.id_niveau" :value="n.id_niveau">{{ n.libelle }}</option>
              </select>
            </div>
            <div class="field">
              <label>Statut</label>
              <select v-model="form.statut">
                <option value="actif">Actif</option>
                <option value="inactif">Inactif</option>
                <option value="transféré">Transféré</option>
                <option value="diplômé">Diplômé</option>
              </select>
            </div>
          </div>

          <div class="field">
            <label>Adresse</label>
            <input v-model="form.adresse" required />
          </div>
        </div>

        <!-- Onglet 2 : Parents & tuteurs (création uniquement) -->
        <div v-if="activeTab === 'parents' && !editingId">
          <p class="tabs__hint">
            Renseignez un ou plusieurs contacts pour cet élève, ou laissez vide et ajoutez-les plus tard
            depuis le module « Parents & tuteurs ».
          </p>

          <div v-for="(parent, index) in parentForms" :key="index" class="parent-block">
            <div class="parent-block__header">
              <span>Contact {{ index + 1 }}</span>
              <button type="button" class="btn-icon btn-icon--danger" @click="removeParentForm(index)" title="Retirer ce contact">✕</button>
            </div>

            <div class="field-row">
              <div class="field">
                <label>Nom</label>
                <input v-model="parent.nom" />
              </div>
              <div class="field">
                <label>Prénom</label>
                <input v-model="parent.prenom" />
              </div>
            </div>

            <div class="field-row">
              <div class="field">
                <label>Lien de parenté</label>
                <select v-model="parent.lien_parente">
                  <option value="père">Père</option>
                  <option value="mère">Mère</option>
                  <option value="tuteur légal">Tuteur légal</option>
                  <option value="autre">Autre</option>
                </select>
              </div>
              <div class="field">
                <label>Contact d'urgence ?</label>
                <select v-model="parent.est_contact_urgence">
                  <option :value="false">Non</option>
                  <option :value="true">Oui</option>
                </select>
              </div>
            </div>

            <div class="field-row">
              <div class="field">
                <label>Téléphone</label>
                <input v-model="parent.telephone" />
              </div>
              <div class="field">
                <label>Email</label>
                <input v-model="parent.email" type="email" />
              </div>
            </div>
          </div>

          <button type="button" class="btn btn-ghost" @click="addParentForm">+ Ajouter un autre contact</button>
        </div>

        <!-- Onglet 3 : Inscription (affectation à une classe, création uniquement) -->
        <div v-if="activeTab === 'inscription' && !editingId">
          <p class="tabs__hint">
            Affectez immédiatement cet élève à une classe pour l'année scolaire en cours, ou laissez
            vide et inscrivez-le plus tard depuis le module « Inscriptions ».
          </p>

          <div class="field-row">
            <QuickCreateSelect
              v-model="inscriptionForm.annee_scolaire"
              label="Année scolaire"
              :required="false"
              :options="anneesList.map((a) => ({ value: a.id_annee, label: a.libelle }))"
              create-title="Nouvelle année scolaire"
              create-button-label="Créer l'année"
              :fields="anneeScolaireFields"
              :on-submit="createAnnee"
              :map-to-option="(a) => ({ value: a.id_annee, label: a.libelle })"
              @created="onAnneeCreated"
            />
            <div class="field">
              <label>Classe</label>
              <select v-model="inscriptionForm.classe">
                <option :value="null">— Aucune (à faire plus tard) —</option>
                <option v-for="c in classesList" :key="c.id_classe" :value="c.id_classe">{{ c.libelle }}</option>
              </select>
            </div>
          </div>

          <div class="field-row">
            <div class="field">
              <label>Date d'inscription</label>
              <input v-model="inscriptionForm.date_inscription" type="date" />
            </div>
            <div class="field">
              <label>Type</label>
              <select v-model="inscriptionForm.type_inscription">
                <option value="nouveau">Nouveau</option>
                <option value="redoublant">Redoublant</option>
                <option value="transféré">Transféré</option>
              </select>
            </div>
          </div>

          <div class="field">
            <label>Statut de l'inscription</label>
            <select v-model="inscriptionForm.statut">
              <option value="en attente">En attente</option>
              <option value="validée">Validée</option>
              <option value="annulée">Annulée</option>
            </select>
          </div>
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>

          <!-- Assistant de création : navigation Suivant / Précédent -->
          <template v-if="!editingId">
            <button v-if="activeTab === 'eleve'" type="button" class="btn btn-primary" @click="goToParentsTab">
              Suivant →
            </button>
            <template v-else-if="activeTab === 'parents'">
              <button type="button" class="btn btn-ghost" @click="goToEleveTab">← Précédent</button>
              <button type="button" class="btn btn-primary" @click="goToInscriptionTab">Suivant →</button>
            </template>
            <template v-else>
              <button type="button" class="btn btn-ghost" @click="goToParentsTabBack">← Précédent</button>
              <button type="submit" class="btn btn-primary" :disabled="saving">
                {{ saving ? "Enregistrement…" : "Enregistrer" }}
              </button>
            </template>
          </template>

          <!-- Édition : formulaire simple, un seul bouton -->
          <button v-else type="submit" class="btn btn-primary" :disabled="saving">
            {{ saving ? "Enregistrement…" : "Enregistrer" }}
          </button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>

<style scoped>
.tabs {
  display: flex;
  gap: 4px;
  padding: 0 22px;
  margin-top: -4px;
  border-bottom: 1px solid var(--color-border);
}

.tabs__item {
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  padding: 10px 4px;
  margin-right: 20px;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--color-slate);
  cursor: pointer;
}

.tabs__item--active {
  color: var(--color-indigo);
  border-bottom-color: var(--color-amber);
}

.tabs__optional {
  font-weight: 400;
  font-size: 11.5px;
  color: var(--color-slate);
}

.tabs__hint {
  font-size: 12.5px;
  color: var(--color-slate);
  margin: 0 0 14px;
}

.parent-block {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 14px;
  margin-bottom: 14px;
  background: #fbfaf7;
}

.parent-block__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--color-slate);
  margin-bottom: 10px;
}
</style>
