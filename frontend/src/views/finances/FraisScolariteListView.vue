<script setup>
import { ref, onMounted } from "vue";
import { fraisScolarite, niveaux, anneesScolaires } from "../../api/resources";
import { niveauFields, anneeScolaireFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const niveauxList = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  niveau: null, annee: null, type_frais: "scolarité", montant_total: "",
  periodicite: "annuel", date_echeance: "", description: "",
});
const form = ref(emptyForm());

const columns = [
  { key: "niveau_libelle", label: "Niveau" },
  { key: "type_frais", label: "Type" },
  { key: "montant_total", label: "Montant (GNF)" },
  { key: "periodicite", label: "Périodicité" },
  { key: "date_echeance", label: "Échéance" },
];

async function createNiveau(payload) {
  return niveaux.create(payload);
}
function onNiveauCreated(created) {
  niveauxList.value.push(created);
}
async function createAnnee(payload) {
  return anneesScolaires.create(payload);
}
function onAnneeCreated(created) {
  anneesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [f, n, a] = await Promise.all([
      fraisScolarite.list({ page_size: 100 }),
      niveaux.list({ page_size: 100, ordering: "ordre" }),
      anneesScolaires.list({ page_size: 20 }),
    ]);
    rows.value = f.results;
    niveauxList.value = n.results;
    anneesList.value = a.results;
  } finally {
    loading.value = false;
  }
}

onMounted(loadAll);

function openCreate() {
  editingId.value = null;
  form.value = emptyForm();
  formError.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id_frais;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await fraisScolarite.update(editingId.value, form.value);
    else await fraisScolarite.create(form.value);
    showModal.value = false;
    await loadAll();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    saving.value = false;
  }
}

async function handleDelete(row) {
  if (!confirm("Supprimer ce barème de frais ?")) return;
  await fraisScolarite.remove(row.id_frais);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Finances</span>
        <h1>Frais de scolarité</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouveau barème</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-montant_total="{ row }"><span class="datatable__mono">{{ row.montant_total }}</span></template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le barème' : 'Nouveau barème de frais'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field-row">
          <QuickCreateSelect
            v-model="form.niveau"
            label="Niveau"
            :options="niveauxList.map((n) => ({ value: n.id_niveau, label: n.libelle }))"
            create-title="Nouveau niveau"
            create-button-label="Créer le niveau"
            :fields="niveauFields"
            :on-submit="createNiveau"
            :map-to-option="(n) => ({ value: n.id_niveau, label: n.libelle })"
            @created="onNiveauCreated"
          />
          <QuickCreateSelect
            v-model="form.annee"
            label="Année scolaire"
            :options="anneesList.map((a) => ({ value: a.id_annee, label: a.libelle }))"
            create-title="Nouvelle année scolaire"
            create-button-label="Créer l'année"
            :fields="anneeScolaireFields"
            :on-submit="createAnnee"
            :map-to-option="(a) => ({ value: a.id_annee, label: a.libelle })"
            @created="onAnneeCreated"
          />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Type de frais</label>
            <select v-model="form.type_frais">
              <option value="inscription">Inscription</option>
              <option value="scolarité">Scolarité</option>
              <option value="cantine">Cantine</option>
              <option value="transport">Transport</option>
              <option value="activités">Activités</option>
            </select>
          </div>
          <div class="field">
            <label>Périodicité</label>
            <select v-model="form.periodicite">
              <option value="annuel">Annuel</option>
              <option value="trimestriel">Trimestriel</option>
              <option value="mensuel">Mensuel</option>
            </select>
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Montant total (GNF)</label>
            <input v-model="form.montant_total" type="number" step="0.01" required />
          </div>
          <div class="field">
            <label>Date d'échéance</label>
            <input v-model="form.date_echeance" type="date" required />
          </div>
        </div>

        <div class="field">
          <label>Description</label>
          <input v-model="form.description" />
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
