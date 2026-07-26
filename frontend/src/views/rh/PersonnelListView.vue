<script setup>
import { ref, computed, onMounted } from "vue";
import { personnel, postes, niveaux, matieres, enseignantMatiere } from "../../api/resources";
import { posteFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const postesList = ref([]);
const niveauxList = ref([]);
const matieresList = ref([]);
const loading = ref(true);

// --- Modale principale : création (wizard 2 onglets si enseignant) / édition ---
const showModal = ref(false);
const editingId = ref(null);
const activeTab = ref("personnel");
const formRef = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  nom: "", prenom: "", matricule_rh: "", date_naissance: "", sexe: "F",
  telephone: "", email: "", adresse: "", date_embauche: "", statut: "actif", poste: null,
});
const form = ref(emptyForm());

const emptyAffectationBlock = () => ({ niveau: null, matieres: [] });
const affectations = ref([]);

// --- Modale "Affectations" (gestion pour un enseignant existant) ---
const showAffectModal = ref(false);
const affectPersonnel = ref(null);
const affectRows = ref([]);
const newAffect = ref(emptyAffectationBlock());
const affectSaving = ref(false);
const affectError = ref(null);

const columns = [
  { key: "matricule_rh", label: "Matricule", mono: true },
  { key: "nom", label: "Nom" },
  { key: "prenom", label: "Prénom" },
  { key: "poste_intitule", label: "Poste" },
  { key: "statut", label: "Statut" },
];

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = [
  { key: "matricule_rh", label: "Matricule", mono: true },
  { key: "nom", label: "Nom" },
  { key: "prenom", label: "Prénom" },
  { key: "sexe", label: "Sexe" },
  { key: "date_naissance", label: "Date de naissance", mono: true },
  { key: "poste_intitule", label: "Poste" },
  { key: "statut", label: "Statut" },
  { key: "date_embauche", label: "Date d'embauche", mono: true },
  { key: "telephone", label: "Téléphone", mono: true },
  { key: "email", label: "Email" },
  { key: "adresse", label: "Adresse" },
];

function openDetail(row) {
  detailRow.value = row;
  showDetailModal.value = true;
}

const statutTone = { actif: "positif", "congé": "attente", "démissionnaire": "negatif", "retraité": "neutre" };

const postesOptions = computed(() => postesList.value.map((p) => ({ value: p.id_poste, label: p.intitule })));
const posteEstEnseignant = computed(() => postesList.value.find((p) => p.id_poste === form.value.poste)?.type === "enseignant");

function niveauEstSecondaire(niveauId) {
  const cycle = niveauxList.value.find((n) => n.id_niveau === niveauId)?.cycle;
  return cycle === "collège" || cycle === "lycée";
}

async function createPoste(payload) {
  return postes.create(payload);
}
function onPosteCreated(created) {
  postesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [p, po, n, m] = await Promise.all([
      personnel.list({ page_size: 200 }),
      postes.list({ page_size: 50 }),
      niveaux.list({ page_size: 100, ordering: "ordre" }),
      matieres.list({ page_size: 200 }),
    ]);
    rows.value = p.results;
    postesList.value = po.results;
    niveauxList.value = n.results;
    matieresList.value = m.results;
  } finally {
    loading.value = false;
  }
}

onMounted(loadAll);

function openCreate() {
  editingId.value = null;
  activeTab.value = "personnel";
  form.value = emptyForm();
  affectations.value = [emptyAffectationBlock()];
  formError.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id_personnel;
  activeTab.value = "personnel";
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

function addAffectationBlock() {
  affectations.value.push(emptyAffectationBlock());
}
function removeAffectationBlock(index) {
  affectations.value.splice(index, 1);
}

function goToAffectationTab() {
  if (formRef.value && !formRef.value.reportValidity()) return;
  activeTab.value = "affectation";
}
function goToPersonnelTab() {
  activeTab.value = "personnel";
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) {
      await personnel.update(editingId.value, form.value);
    } else {
      const created = await personnel.create(form.value);
      if (posteEstEnseignant.value) {
        for (const bloc of affectations.value) {
          if (!bloc.niveau || !niveauEstSecondaire(bloc.niveau)) continue; // primaire : pas d'affectation matière nécessaire
          for (const matiereId of bloc.matieres) {
            await enseignantMatiere.create({ personnel: created.id_personnel, matiere: matiereId, niveau: bloc.niveau, est_principal: false });
          }
        }
      }
    }
    showModal.value = false;
    await loadAll();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
    if (!editingId.value) activeTab.value = "affectation";
  } finally {
    saving.value = false;
  }
}

async function handleDelete(row) {
  if (!confirm(`Supprimer la fiche de ${row.nom} ${row.prenom} ?`)) return;
  await personnel.remove(row.id_personnel);
  await loadAll();
}

// --- Gestion des affectations pédagogiques d'un enseignant existant ---
async function openAffectations(row) {
  affectPersonnel.value = row;
  affectError.value = null;
  newAffect.value = emptyAffectationBlock();
  const res = await enseignantMatiere.list({ personnel: row.id_personnel, page_size: 200 });
  affectRows.value = res.results;
  showAffectModal.value = true;
}

async function addAffectation() {
  if (!newAffect.value.niveau || newAffect.value.matieres.length === 0) return;
  affectSaving.value = true;
  affectError.value = null;
  try {
    for (const matiereId of newAffect.value.matieres) {
      const created = await enseignantMatiere.create({
        personnel: affectPersonnel.value.id_personnel, matiere: matiereId, niveau: newAffect.value.niveau, est_principal: false,
      });
      affectRows.value.push(created);
    }
    newAffect.value = emptyAffectationBlock();
  } catch (err) {
    const data = err?.response?.data;
    affectError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    affectSaving.value = false;
  }
}

async function removeAffectation(affect) {
  if (!confirm("Retirer cette affectation ?")) return;
  await enseignantMatiere.remove(affect.id);
  affectRows.value = affectRows.value.filter((a) => a.id !== affect.id);
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Personnel & RH</span>
        <h1>Personnel</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouveau membre</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" show-detail @detail="openDetail" @edit="openEdit" @delete="handleDelete">
      <template #cell-statut="{ row }">
        <StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" />
      </template>
      <template #row-actions-extra="{ row }">
        <button v-if="row.poste_type === 'enseignant'" class="btn-icon" title="Affectations pédagogiques" @click="openAffectations(row)">
          Ⓐ
        </button>
      </template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail du membre du personnel" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <!-- Modale création (wizard) / édition -->
    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la fiche' : 'Nouveau membre du personnel'" @close="showModal = false">
      <div class="tabs" v-if="!editingId && posteEstEnseignant">
        <button type="button" class="tabs__item" :class="{ 'tabs__item--active': activeTab === 'personnel' }" @click="activeTab = 'personnel'">
          1. Personnel
        </button>
        <button type="button" class="tabs__item" :class="{ 'tabs__item--active': activeTab === 'affectation' }" @click="goToAffectationTab">
          2. Attribution pédagogique
        </button>
      </div>

      <form ref="formRef" @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div v-if="activeTab === 'personnel'">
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
              <label>Matricule RH</label>
              <input v-model="form.matricule_rh" required />
            </div>
            <QuickCreateSelect
              v-model="form.poste"
              label="Poste"
              :options="postesOptions"
              create-title="Nouveau poste"
              create-button-label="Créer le poste"
              :fields="posteFields"
              :on-submit="createPoste"
              :map-to-option="(p) => ({ value: p.id_poste, label: p.intitule })"
              @created="onPosteCreated"
            />
          </div>

          <div class="field-row">
            <div class="field">
              <label>Date de naissance</label>
              <input v-model="form.date_naissance" type="date" required />
            </div>
            <div class="field">
              <label>Date d'embauche</label>
              <input v-model="form.date_embauche" type="date" required />
            </div>
          </div>

          <div class="field-row">
            <div class="field">
              <label>Téléphone</label>
              <input v-model="form.telephone" required />
            </div>
            <div class="field">
              <label>Email</label>
              <input v-model="form.email" type="email" required />
            </div>
          </div>

          <div class="field">
            <label>Adresse</label>
            <input v-model="form.adresse" required />
          </div>
        </div>

        <div v-if="activeTab === 'affectation' && !editingId && posteEstEnseignant">
          <p class="hint-text">
            Indiquez le(s) niveau(x) où cette personne enseigne. Pour le <strong>primaire</strong>, un
            seul enseignant gère toutes les matières de sa classe — aucune matière à préciser. Pour le
            <strong>collège/lycée</strong>, sélectionnez la ou les matières enseignées à ce niveau.
          </p>

          <div v-for="(bloc, index) in affectations" :key="index" class="affect-block">
            <div class="affect-block__header">
              <span>Affectation {{ index + 1 }}</span>
              <button type="button" class="btn-icon btn-icon--danger" @click="removeAffectationBlock(index)" title="Retirer">✕</button>
            </div>
            <div class="field-row">
              <div class="field">
                <label>Niveau</label>
                <select v-model="bloc.niveau">
                  <option :value="null">— Sélectionner —</option>
                  <option v-for="n in niveauxList" :key="n.id_niveau" :value="n.id_niveau">{{ n.libelle }}</option>
                </select>
              </div>
              <div class="field">
                <label>Matières (collège/lycée uniquement)</label>
                <select v-model="bloc.matieres" multiple :disabled="!niveauEstSecondaire(bloc.niveau)" size="4">
                  <option v-for="m in matieresList" :key="m.id_matiere" :value="m.id_matiere">{{ m.libelle }}</option>
                </select>
              </div>
            </div>
          </div>

          <button type="button" class="btn btn-ghost" @click="addAffectationBlock">+ Ajouter un niveau</button>
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <template v-if="!editingId && posteEstEnseignant">
            <button v-if="activeTab === 'personnel'" type="button" class="btn btn-primary" @click="goToAffectationTab">Suivant →</button>
            <template v-else>
              <button type="button" class="btn btn-ghost" @click="goToPersonnelTab">← Précédent</button>
              <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
            </template>
          </template>
          <button v-else type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>

    <!-- Modale gestion des affectations d'un enseignant existant -->
    <BaseModal v-if="showAffectModal" :title="`Affectations — ${affectPersonnel.nom} ${affectPersonnel.prenom}`" @close="showAffectModal = false">
      <div class="form-error" v-if="affectError">{{ affectError }}</div>

      <table class="affect-table" v-if="affectRows.length">
        <thead><tr><th>Niveau</th><th>Matière</th><th></th></tr></thead>
        <tbody>
          <tr v-for="a in affectRows" :key="a.id">
            <td>{{ niveauxList.find((n) => n.id_niveau === a.niveau)?.libelle }}</td>
            <td>{{ a.matiere_libelle }}</td>
            <td><button class="btn-icon btn-icon--danger" @click="removeAffectation(a)" title="Retirer">✕</button></td>
          </tr>
        </tbody>
      </table>
      <p v-else class="hint-text">Aucune affectation pour l'instant — cet enseignant verra toutes les matières dans les créneaux (comportement par défaut).</p>

      <div class="affect-add">
        <p class="affect-add__title">Ajouter une affectation</p>
        <div class="field-row">
          <div class="field">
            <label>Niveau</label>
            <select v-model="newAffect.niveau">
              <option :value="null">— Sélectionner —</option>
              <option v-for="n in niveauxList" :key="n.id_niveau" :value="n.id_niveau">{{ n.libelle }}</option>
            </select>
          </div>
          <div class="field">
            <label>Matières</label>
            <select v-model="newAffect.matieres" multiple :disabled="!niveauEstSecondaire(newAffect.niveau)" size="4">
              <option v-for="m in matieresList" :key="m.id_matiere" :value="m.id_matiere">{{ m.libelle }}</option>
            </select>
          </div>
        </div>
        <button type="button" class="btn btn-accent" @click="addAffectation" :disabled="!newAffect.niveau || newAffect.matieres.length === 0 || affectSaving">
          {{ affectSaving ? "Ajout…" : "+ Ajouter" }}
        </button>
      </div>
    </BaseModal>
  </div>
</template>

<style scoped>
.hint-text {
  font-size: 12.5px;
  color: var(--color-slate);
  margin: 0 0 14px;
}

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

.affect-block {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 14px;
  margin-bottom: 14px;
  background: #fbfaf7;
}

.affect-block__header {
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

.affect-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 18px;
  font-size: 13px;
}

.affect-table th {
  text-align: left;
  font-size: 11px;
  text-transform: uppercase;
  color: var(--color-slate);
  padding: 6px 8px;
  border-bottom: 1px solid var(--color-border-strong);
}

.affect-table td {
  padding: 7px 8px;
  border-bottom: 1px solid var(--color-border);
}

.affect-add {
  border-top: 1px solid var(--color-border);
  padding-top: 16px;
}

.affect-add__title {
  font-size: 12px;
  font-weight: 700;
  color: var(--color-slate);
  margin: 0 0 10px;
}
</style>
