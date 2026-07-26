<script setup>
import { ref, computed, onMounted } from "vue";
import { matieres, matiereCoefficients, niveaux, filieres } from "../../api/resources";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";

const rows = ref([]);
const niveauxList = ref([]);
const filieresList = ref([]);
const loading = ref(true);

// --- Modale principale : création (wizard 2 onglets) / édition (onglet unique) ---
const showModal = ref(false);
const editingId = ref(null);
const activeTab = ref("matiere");
const formRef = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyMatiereForm = () => ({ libelle: "", code: "", discipline_parente: null, est_active: true });
const form = ref(emptyMatiereForm());

const emptyCoeffBlock = () => ({ niveau: null, filiere: null, coefficient: 1 });
const coeffBlocks = ref([]);

// --- Modale "Coefficients" (gestion des coefficients d'une matière existante) ---
const showCoeffModal = ref(false);
const coeffMatiere = ref(null);
const coeffRows = ref([]);
const newCoeff = ref(emptyCoeffBlock());
const coeffSaving = ref(false);
const coeffError = ref(null);

const columns = [
  { key: "code", label: "Code", mono: true },
  { key: "libelle", label: "Matière" },
  { key: "discipline_parente_libelle", label: "Discipline de" },
  { key: "nb_coefficients", label: "Coefficients configurés" },
  { key: "est_active", label: "Statut" },
];

const matieresOptions = computed(() =>
  matieres_racines.value.map((m) => ({ value: m.id_matiere, label: m.libelle }))
);
// Une matière ne peut être discipline que d'une matière "racine" (pas déjà elle-même une discipline).
const matieres_racines = computed(() => rows.value.filter((m) => !m.discipline_parente));

function niveauCycle(niveauId) {
  return niveauxList.value.find((n) => n.id_niveau === niveauId)?.cycle;
}
function filiereApplicable(niveauId) {
  return niveauCycle(niveauId) === "lycée";
}

async function loadAll() {
  loading.value = true;
  try {
    const [m, n, f] = await Promise.all([
      matieres.list({ page_size: 200 }),
      niveaux.list({ page_size: 100, ordering: "ordre" }),
      filieres.list({ page_size: 20 }),
    ]);
    rows.value = m.results;
    niveauxList.value = n.results;
    filieresList.value = f.results;
  } finally {
    loading.value = false;
  }
}

onMounted(loadAll);

function openCreate() {
  editingId.value = null;
  activeTab.value = "matiere";
  form.value = emptyMatiereForm();
  coeffBlocks.value = [emptyCoeffBlock()];
  formError.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id_matiere;
  activeTab.value = "matiere";
  form.value = {
    libelle: row.libelle,
    code: row.code,
    discipline_parente: row.discipline_parente,
    est_active: row.est_active,
  };
  formError.value = null;
  showModal.value = true;
}

function addCoeffBlock() {
  coeffBlocks.value.push(emptyCoeffBlock());
}
function removeCoeffBlock(index) {
  coeffBlocks.value.splice(index, 1);
}

function goToCoeffTab() {
  if (formRef.value && !formRef.value.reportValidity()) return;
  activeTab.value = "coefficients";
}
function goToMatiereTab() {
  activeTab.value = "matiere";
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) {
      await matieres.update(editingId.value, form.value);
    } else {
      const created = await matieres.create(form.value);
      const blocsValides = coeffBlocks.value.filter((b) => b.niveau);
      for (const bloc of blocsValides) {
        await matiereCoefficients.create({
          matiere: created.id_matiere,
          niveau: bloc.niveau,
          filiere: filiereApplicable(bloc.niveau) ? bloc.filiere : null,
          coefficient: bloc.coefficient,
        });
      }
    }
    showModal.value = false;
    await loadAll();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
    if (!editingId.value) activeTab.value = "coefficients";
  } finally {
    saving.value = false;
  }
}

async function handleDelete(row) {
  if (!confirm(`Supprimer la matière "${row.libelle}" ? Ses coefficients et disciplines seront également supprimés.`)) return;
  await matieres.remove(row.id_matiere);
  await loadAll();
}

// --- Gestion des coefficients d'une matière existante ---
function openCoefficients(row) {
  coeffMatiere.value = row;
  coeffRows.value = [...row.coefficients];
  newCoeff.value = emptyCoeffBlock();
  coeffError.value = null;
  showCoeffModal.value = true;
}

async function addCoefficient() {
  coeffSaving.value = true;
  coeffError.value = null;
  try {
    const created = await matiereCoefficients.create({
      matiere: coeffMatiere.value.id_matiere,
      niveau: newCoeff.value.niveau,
      filiere: filiereApplicable(newCoeff.value.niveau) ? newCoeff.value.filiere : null,
      coefficient: newCoeff.value.coefficient,
    });
    coeffRows.value.push(created);
    newCoeff.value = emptyCoeffBlock();
    await loadAll();
  } catch (err) {
    const data = err?.response?.data;
    coeffError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    coeffSaving.value = false;
  }
}

async function removeCoefficient(coeff) {
  if (!confirm("Supprimer ce coefficient ?")) return;
  await matiereCoefficients.remove(coeff.id_coefficient);
  coeffRows.value = coeffRows.value.filter((c) => c.id_coefficient !== coeff.id_coefficient);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Pédagogie</span>
        <h1>Matières</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle matière</button>
    </div>

    <p class="hint-text">
      Une matière est enregistrée une seule fois puis ses coefficients sont attribués par niveau
      (et par filière au lycée) via le bouton <strong>Ⓒ</strong> de chaque ligne.
    </p>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-discipline_parente_libelle="{ row }">{{ row.discipline_parente_libelle || "—" }}</template>
      <template #cell-nb_coefficients="{ row }">{{ row.coefficients.length }}</template>
      <template #cell-est_active="{ row }">
        <StatusBadge :label="row.est_active ? 'active' : 'inactive'" :tone="row.est_active ? 'positif' : 'negatif'" />
      </template>
      <template #row-actions-extra="{ row }">
        <button class="btn-icon" title="Gérer les coefficients" @click="openCoefficients(row)">Ⓒ</button>
      </template>
    </DataTable>

    <!-- Modale création (wizard) / édition -->
    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la matière' : 'Nouvelle matière'" @close="showModal = false">
      <div class="tabs" v-if="!editingId">
        <button type="button" class="tabs__item" :class="{ 'tabs__item--active': activeTab === 'matiere' }" @click="activeTab = 'matiere'">
          1. Matière
        </button>
        <button type="button" class="tabs__item" :class="{ 'tabs__item--active': activeTab === 'coefficients' }" @click="goToCoeffTab">
          2. Coefficients <span class="tabs__optional">(optionnel)</span>
        </button>
      </div>

      <form ref="formRef" @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div v-if="activeTab === 'matiere'">
          <div class="field-row">
            <div class="field">
              <label>Libellé</label>
              <input v-model="form.libelle" required />
            </div>
            <div class="field">
              <label>Code</label>
              <input v-model="form.code" placeholder="Ex : MATH" required />
            </div>
          </div>

          <div class="field">
            <label>Discipline d'une matière plus large (optionnel)</label>
            <select v-model="form.discipline_parente">
              <option :value="null">— Matière autonome —</option>
              <option v-for="m in matieres_racines" :key="m.id_matiere" :value="m.id_matiere">{{ m.libelle }}</option>
            </select>
            <small style="color: var(--color-slate); font-size: 11px">
              Ex : « Dictée » est une discipline de « Français ».
            </small>
          </div>

          <div class="field">
            <label>Active ?</label>
            <select v-model="form.est_active">
              <option :value="true">Oui</option>
              <option :value="false">Non</option>
            </select>
          </div>
        </div>

        <div v-if="activeTab === 'coefficients' && !editingId">
          <p class="hint-text">
            Attribuez un coefficient par niveau. Pour les niveaux du lycée, précisez la filière si
            le coefficient en dépend (laissez vide pour un coefficient commun à toutes les filières).
          </p>

          <div v-for="(bloc, index) in coeffBlocks" :key="index" class="coeff-block">
            <div class="coeff-block__header">
              <span>Coefficient {{ index + 1 }}</span>
              <button type="button" class="btn-icon btn-icon--danger" @click="removeCoeffBlock(index)" title="Retirer">✕</button>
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
                <label>Filière (si applicable)</label>
                <select v-model="bloc.filiere" :disabled="!filiereApplicable(bloc.niveau)">
                  <option :value="null">— Toutes / non applicable —</option>
                  <option v-for="f in filieresList" :key="f.id_filiere" :value="f.id_filiere">{{ f.libelle }}</option>
                </select>
              </div>
              <div class="field">
                <label>Coefficient</label>
                <input v-model.number="bloc.coefficient" type="number" step="0.5" min="0.5" />
              </div>
            </div>
          </div>

          <button type="button" class="btn btn-ghost" @click="addCoeffBlock">+ Ajouter un niveau</button>
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <template v-if="!editingId">
            <button v-if="activeTab === 'matiere'" type="button" class="btn btn-primary" @click="goToCoeffTab">Suivant →</button>
            <template v-else>
              <button type="button" class="btn btn-ghost" @click="goToMatiereTab">← Précédent</button>
              <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
            </template>
          </template>
          <button v-else type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>

    <!-- Modale gestion des coefficients d'une matière existante -->
    <BaseModal v-if="showCoeffModal" :title="`Coefficients — ${coeffMatiere.libelle}`" @close="showCoeffModal = false">
      <div class="form-error" v-if="coeffError">{{ coeffError }}</div>

      <table class="coeff-table" v-if="coeffRows.length">
        <thead>
          <tr><th>Niveau</th><th>Filière</th><th>Coefficient</th><th></th></tr>
        </thead>
        <tbody>
          <tr v-for="c in coeffRows" :key="c.id_coefficient">
            <td>{{ c.niveau_libelle }}</td>
            <td>{{ c.filiere_code || "—" }}</td>
            <td class="datatable__mono">{{ c.coefficient }}</td>
            <td><button class="btn-icon btn-icon--danger" @click="removeCoefficient(c)" title="Supprimer">✕</button></td>
          </tr>
        </tbody>
      </table>
      <p v-else class="hint-text">Aucun coefficient configuré pour l'instant.</p>

      <div class="coeff-add">
        <p class="coeff-add__title">Ajouter un coefficient</p>
        <div class="field-row">
          <div class="field">
            <label>Niveau</label>
            <select v-model="newCoeff.niveau">
              <option :value="null">— Sélectionner —</option>
              <option v-for="n in niveauxList" :key="n.id_niveau" :value="n.id_niveau">{{ n.libelle }}</option>
            </select>
          </div>
          <div class="field">
            <label>Filière (si applicable)</label>
            <select v-model="newCoeff.filiere" :disabled="!filiereApplicable(newCoeff.niveau)">
              <option :value="null">— Toutes / non applicable —</option>
              <option v-for="f in filieresList" :key="f.id_filiere" :value="f.id_filiere">{{ f.libelle }}</option>
            </select>
          </div>
          <div class="field">
            <label>Coefficient</label>
            <input v-model.number="newCoeff.coefficient" type="number" step="0.5" min="0.5" />
          </div>
        </div>
        <button type="button" class="btn btn-accent" @click="addCoefficient" :disabled="!newCoeff.niveau || coeffSaving">
          {{ coeffSaving ? "Ajout…" : "+ Ajouter" }}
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

.tabs__optional {
  font-weight: 400;
  font-size: 11.5px;
  color: var(--color-slate);
}

.coeff-block {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 14px;
  margin-bottom: 14px;
  background: #fbfaf7;
}

.coeff-block__header {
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

.coeff-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 18px;
  font-size: 13px;
}

.coeff-table th {
  text-align: left;
  font-size: 11px;
  text-transform: uppercase;
  color: var(--color-slate);
  padding: 6px 8px;
  border-bottom: 1px solid var(--color-border-strong);
}

.coeff-table td {
  padding: 7px 8px;
  border-bottom: 1px solid var(--color-border);
}

.coeff-add {
  border-top: 1px solid var(--color-border);
  padding-top: 16px;
}

.coeff-add__title {
  font-size: 12px;
  font-weight: 700;
  color: var(--color-slate);
  margin: 0 0 10px;
}
</style>
