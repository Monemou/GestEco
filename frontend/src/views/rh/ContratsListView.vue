<script setup>
import { ref, computed, onMounted } from "vue";
import { contrats, personnel, postes } from "../../api/resources";
import { personnelFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const personnelList = ref([]);
const postesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ personnel: null, type_contrat: "CDI", date_debut: "", date_fin: "", salaire_net: "", est_actif: true });
const form = ref(emptyForm());

const columns = [
  { key: "personnel", label: "Membre du personnel" },
  { key: "type_contrat", label: "Type" },
  { key: "date_debut", label: "Début" },
  { key: "salaire_net", label: "Salaire net (GNF)" },
  { key: "est_actif", label: "Statut" },
];

function personnelNom(id) {
  const p = personnelList.value.find((x) => x.id_personnel === id);
  return p ? `${p.nom} ${p.prenom}` : id;
}

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = ref([]);

function openDetail(row) {
  detailRow.value = { ...row, personnel_nom: personnelNom(row.personnel) };
  detailFields.value = [
    { key: "personnel_nom", label: "Membre du personnel" },
    { key: "type_contrat", label: "Type de contrat" },
    { key: "date_debut", label: "Date de début", mono: true },
    { key: "date_fin", label: "Date de fin", mono: true },
    { key: "salaire_net", label: "Salaire net (GNF)", mono: true },
    { key: "est_actif", label: "Contrat actif" },
  ];
  showDetailModal.value = true;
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
      contrats.list({ page_size: 100 }),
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
  editingId.value = null;
  form.value = emptyForm();
  formError.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id_contrat;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await contrats.update(editingId.value, form.value);
    else await contrats.create(form.value);
    showModal.value = false;
    await loadAll();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue (réservé à la direction).";
  } finally {
    saving.value = false;
  }
}

async function handleDelete(row) {
  if (!confirm("Supprimer ce contrat ?")) return;
  await contrats.remove(row.id_contrat);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Personnel & RH — réservé à la direction</span>
        <h1>Contrats</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouveau contrat</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" show-detail @detail="openDetail" @edit="openEdit" @delete="handleDelete" empty-label="Aucun contrat visible — module réservé à la direction.">
      <template #cell-personnel="{ row }">{{ personnelNom(row.personnel) }}</template>
      <template #cell-salaire_net="{ row }"><span class="datatable__mono">{{ row.salaire_net }}</span></template>
      <template #cell-est_actif="{ row }">
        <StatusBadge :label="row.est_actif ? 'actif' : 'terminé'" :tone="row.est_actif ? 'positif' : 'neutre'" />
      </template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail du contrat" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le contrat' : 'Nouveau contrat'" @close="showModal = false">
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

        <div class="field-row">
          <div class="field">
            <label>Type de contrat</label>
            <select v-model="form.type_contrat">
              <option value="CDI">CDI</option>
              <option value="CDD">CDD</option>
              <option value="vacataire">Vacataire</option>
              <option value="stage">Stage</option>
            </select>
          </div>
          <div class="field">
            <label>Salaire net (GNF)</label>
            <input v-model="form.salaire_net" type="number" step="0.01" required />
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Date de début</label>
            <input v-model="form.date_debut" type="date" required />
          </div>
          <div class="field">
            <label>Date de fin (optionnel)</label>
            <input v-model="form.date_fin" type="date" />
          </div>
        </div>

        <div class="field">
          <label>Contrat actif ?</label>
          <select v-model="form.est_actif">
            <option :value="true">Oui</option>
            <option :value="false">Non</option>
          </select>
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
