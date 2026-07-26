<script setup>
import { ref, computed, onMounted } from "vue";
import { congesAbsences, personnel, postes } from "../../api/resources";
import { personnelFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const personnelList = ref([]);
const postesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ personnel: null, type: "congé annuel", date_debut: "", date_fin: "", motif: "" });
const form = ref(emptyForm());

const columns = [
  { key: "personnel", label: "Membre du personnel" },
  { key: "type", label: "Type" },
  { key: "date_debut", label: "Début" },
  { key: "date_fin", label: "Fin" },
  { key: "statut", label: "Statut" },
];

const statutTone = { "approuvé": "positif", "en attente": "attente", "refusé": "negatif" };

function personnelNom(id) {
  const p = personnelList.value.find((x) => x.id_personnel === id);
  return p ? `${p.nom} ${p.prenom}` : id;
}

const personnelOptions = computed(() => personnelList.value.map((p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` })));
const postesOptions = computed(() => postesList.value.map((p) => ({ value: p.id_poste, label: p.intitule })));

async function createPersonnel(payload) {
  return personnel.create({ ...payload, statut: "actif" });
}
function onPersonnelCreated(created) {
  personnelList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [c, p, po] = await Promise.all([
      congesAbsences.list({ ordering: "-date_debut", page_size: 50 }),
      personnel.list({ page_size: 200 }),
      postes.list({ page_size: 50 }),
    ]);
    rows.value = c.results;
    personnelList.value = p.results;
    postesList.value = po.results;
  } finally {
    loading.value = false;
  }
}

onMounted(loadAll);

function openCreate() {
  form.value = emptyForm();
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    await congesAbsences.create(form.value);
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
  if (!confirm("Supprimer cette demande de congé ?")) return;
  await congesAbsences.remove(row.id_conge);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Personnel & RH</span>
        <h1>Congés & absences</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle demande</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @delete="handleDelete">
      <template #cell-personnel="{ row }">{{ personnelNom(row.personnel) }}</template>
      <template #cell-statut="{ row }"><StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" /></template>
    </DataTable>

    <BaseModal v-if="showModal" title="Nouvelle demande de congé" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <QuickCreateSelect
          v-model="form.personnel"
          label="Membre du personnel"
          :options="personnelOptions"
          create-title="Nouveau membre du personnel"
          create-button-label="Créer la fiche"
          :fields="personnelFields(postesOptions)"
          :on-submit="createPersonnel"
          :map-to-option="(p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` })"
          @created="onPersonnelCreated"
        />

        <div class="field">
          <label>Type</label>
          <select v-model="form.type">
            <option value="congé annuel">Congé annuel</option>
            <option value="maladie">Maladie</option>
            <option value="maternité">Maternité</option>
            <option value="paternité">Paternité</option>
            <option value="sans solde">Sans solde</option>
            <option value="formation">Formation</option>
          </select>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Date de début</label>
            <input v-model="form.date_debut" type="date" required />
          </div>
          <div class="field">
            <label>Date de fin</label>
            <input v-model="form.date_fin" type="date" required />
          </div>
        </div>

        <div class="field">
          <label>Motif</label>
          <input v-model="form.motif" />
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
