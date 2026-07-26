<script setup>
import { ref, computed, onMounted } from "vue";
import { maintenance, salles, personnel, postes } from "../../api/resources";
import { personnelFields, salleFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const sallesList = ref([]);
const personnelList = ref([]);
const postesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  objet: "", type: "corrective", salle: null, description: "",
  date_signalement: "", responsable: null, statut: "ouvert", prestataire: "",
});
const form = ref(emptyForm());

const columns = [
  { key: "objet", label: "Objet" },
  { key: "type", label: "Type" },
  { key: "date_signalement", label: "Signalé le" },
  { key: "statut", label: "Statut" },
];

const statutTone = { "résolu": "positif", "en cours": "attente", "ouvert": "negatif", "annulé": "neutre" };
const postesOptions = computed(() => postesList.value.map((p) => ({ value: p.id_poste, label: p.intitule })));

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = ref([]);

function openDetail(row) {
  const responsable = personnelList.value.find((p) => p.id_personnel === row.responsable);
  const salle = sallesList.value.find((s) => s.id_salle === row.salle);
  detailRow.value = {
    ...row,
    responsable_nom: responsable ? `${responsable.nom} ${responsable.prenom}` : null,
    salle_nom: salle ? salle.nom : null,
  };
  detailFields.value = [
    { key: "objet", label: "Objet" },
    { key: "type", label: "Type" },
    { key: "description", label: "Description" },
    { key: "salle_nom", label: "Salle concernée" },
    { key: "date_signalement", label: "Signalé le", mono: true },
    { key: "date_resolution", label: "Résolu le", mono: true },
    { key: "statut", label: "Statut" },
    { key: "responsable_nom", label: "Responsable" },
    { key: "prestataire", label: "Prestataire" },
    { key: "cout_estime", label: "Coût estimé (GNF)", mono: true },
    { key: "cout_reel", label: "Coût réel (GNF)", mono: true },
  ];
  showDetailModal.value = true;
}

async function createSalle(payload) {
  return salles.create(payload);
}
function onSalleCreated(created) {
  sallesList.value.push(created);
}
async function createPersonnel(payload) {
  return personnel.create({ ...payload, statut: "actif" });
}
function onPersonnelCreated(created) {
  personnelList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [m, s, p, po] = await Promise.all([
      maintenance.list({ ordering: "-date_signalement", page_size: 100 }),
      salles.list({ page_size: 100 }),
      personnel.list({ page_size: 200 }),
      postes.list({ page_size: 50 }),
    ]);
    rows.value = m.results;
    sallesList.value = s.results;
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
  editingId.value = row.id_maintenance;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await maintenance.update(editingId.value, form.value);
    else await maintenance.create(form.value);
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
  if (!confirm(`Supprimer le signalement "${row.objet}" ?`)) return;
  await maintenance.remove(row.id_maintenance);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Infrastructure</span>
        <h1>Maintenance</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Signaler un problème</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" show-detail @detail="openDetail" @edit="openEdit" @delete="handleDelete">
      <template #cell-statut="{ row }"><StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" /></template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail du signalement" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le signalement' : 'Signaler un problème'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Objet</label>
          <input v-model="form.objet" required />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Type</label>
            <select v-model="form.type">
              <option value="préventive">Préventive</option>
              <option value="corrective">Corrective</option>
              <option value="urgente">Urgente</option>
            </select>
          </div>
          <QuickCreateSelect
            v-model="form.salle"
            label="Salle concernée (optionnel)"
            :required="false"
            :options="sallesList.map((s) => ({ value: s.id_salle, label: s.nom }))"
            create-title="Nouvelle salle"
            create-button-label="Créer la salle"
            :fields="salleFields"
            :on-submit="createSalle"
            :map-to-option="(s) => ({ value: s.id_salle, label: s.nom })"
            @created="onSalleCreated"
          />
        </div>

        <div class="field">
          <label>Description</label>
          <textarea v-model="form.description" rows="3" required></textarea>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Date de signalement</label>
            <input v-model="form.date_signalement" type="date" required />
          </div>
          <QuickCreateSelect
            v-model="form.responsable"
            label="Responsable"
            :options="personnelList.map((p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` }))"
            create-title="Nouveau membre du personnel"
            create-button-label="Créer la fiche"
            :fields="personnelFields(postesOptions)"
            :on-submit="createPersonnel"
            :map-to-option="(p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` })"
            @created="onPersonnelCreated"
          />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Statut</label>
            <select v-model="form.statut">
              <option value="ouvert">Ouvert</option>
              <option value="en cours">En cours</option>
              <option value="résolu">Résolu</option>
              <option value="annulé">Annulé</option>
            </select>
          </div>
          <div class="field">
            <label>Prestataire (optionnel)</label>
            <input v-model="form.prestataire" />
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
