<script setup>
import { ref, onMounted } from "vue";
import { budgets, anneesScolaires } from "../../api/resources";
import { anneeScolaireFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ annee: null, poste_budgetaire: "", categorie: "dépenses", montant_prevu: 0, montant_realise: 0 });
const form = ref(emptyForm());

const columns = [
  { key: "poste_budgetaire", label: "Poste budgétaire" },
  { key: "categorie", label: "Catégorie" },
  { key: "montant_prevu", label: "Prévu (GNF)" },
  { key: "montant_realise", label: "Réalisé (GNF)" },
  { key: "solde", label: "Écart" },
];

async function createAnnee(payload) {
  return anneesScolaires.create(payload);
}
function onAnneeCreated(created) {
  anneesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [b, a] = await Promise.all([budgets.list({ page_size: 100 }), anneesScolaires.list({ page_size: 20 })]);
    rows.value = b.results;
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
  editingId.value = row.id_budget;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await budgets.update(editingId.value, form.value);
    else await budgets.create(form.value);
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
  if (!confirm(`Supprimer le poste "${row.poste_budgetaire}" ?`)) return;
  await budgets.remove(row.id_budget);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Finances</span>
        <h1>Budget</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouveau poste</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-montant_prevu="{ row }"><span class="datatable__mono">{{ row.montant_prevu }}</span></template>
      <template #cell-montant_realise="{ row }"><span class="datatable__mono">{{ row.montant_realise }}</span></template>
      <template #cell-solde="{ row }"><span class="datatable__mono">{{ row.solde }}</span></template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le poste' : 'Nouveau poste budgétaire'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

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

        <div class="field">
          <label>Poste budgétaire</label>
          <input v-model="form.poste_budgetaire" placeholder="Ex : Salaires enseignants" required />
        </div>

        <div class="field">
          <label>Catégorie</label>
          <select v-model="form.categorie">
            <option value="recettes">Recettes</option>
            <option value="dépenses">Dépenses</option>
          </select>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Montant prévu (GNF)</label>
            <input v-model.number="form.montant_prevu" type="number" step="0.01" required />
          </div>
          <div class="field">
            <label>Montant réalisé (GNF)</label>
            <input v-model.number="form.montant_realise" type="number" step="0.01" />
          </div>
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
