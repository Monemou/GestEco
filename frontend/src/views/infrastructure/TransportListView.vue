<script setup>
import { ref, computed, onMounted } from "vue";
import { transport, personnel, postes } from "../../api/resources";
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
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  ligne: "", zone_desservie: "", heure_depart: "07:00", heure_retour: "17:00",
  tarif_mensuel: "", capacite: 30, chauffeur: null, immatriculation: "", est_actif: true,
});
const form = ref(emptyForm());

const columns = [
  { key: "ligne", label: "Ligne" },
  { key: "zone_desservie", label: "Zone desservie" },
  { key: "chauffeur_nom", label: "Chauffeur" },
  { key: "places_disponibles", label: "Places libres" },
  { key: "est_actif", label: "Statut" },
];

const postesOptions = computed(() => postesList.value.map((p) => ({ value: p.id_poste, label: p.intitule })));
const chauffeursOptions = computed(() =>
  personnelList.value
    .filter((p) => p.poste_intitule?.toLowerCase().includes("chauffeur"))
    .map((p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` }))
);
const posteChauffeurId = computed(() => postesList.value.find((p) => p.intitule.toLowerCase().includes("chauffeur"))?.id_poste ?? null);

async function createPersonnel(payload) {
  return personnel.create({ ...payload, statut: "actif" });
}
function onPersonnelCreated(created) {
  personnelList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [t, p, po] = await Promise.all([
      transport.list({ page_size: 50 }),
      personnel.list({ page_size: 200 }),
      postes.list({ page_size: 50 }),
    ]);
    rows.value = t.results;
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
  editingId.value = row.id_transport;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await transport.update(editingId.value, form.value);
    else await transport.create(form.value);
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
  if (!confirm(`Supprimer la ligne ${row.ligne} ?`)) return;
  await transport.remove(row.id_transport);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Infrastructure</span>
        <h1>Transport scolaire</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle ligne</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-est_actif="{ row }">
        <StatusBadge :label="row.est_actif ? 'active' : 'inactive'" :tone="row.est_actif ? 'positif' : 'negatif'" />
      </template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la ligne' : 'Nouvelle ligne de transport'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field-row">
          <div class="field">
            <label>Ligne</label>
            <input v-model="form.ligne" required />
          </div>
          <div class="field">
            <label>Zone desservie</label>
            <input v-model="form.zone_desservie" required />
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Heure de départ</label>
            <input v-model="form.heure_depart" type="time" required />
          </div>
          <div class="field">
            <label>Heure de retour</label>
            <input v-model="form.heure_retour" type="time" required />
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Tarif mensuel (GNF)</label>
            <input v-model="form.tarif_mensuel" type="number" step="0.01" required />
          </div>
          <div class="field">
            <label>Capacité</label>
            <input v-model.number="form.capacite" type="number" min="1" required />
          </div>
        </div>

        <div class="field-row">
          <QuickCreateSelect
            v-model="form.chauffeur"
            label="Chauffeur"
            :options="chauffeursOptions"
            create-title="Nouveau chauffeur"
            create-button-label="Créer la fiche"
            :fields="personnelFields(postesOptions).map((f) => (f.key === 'poste' ? { ...f, default: posteChauffeurId } : f))"
            :on-submit="createPersonnel"
            :map-to-option="(p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` })"
            @created="onPersonnelCreated"
          />
          <div class="field">
            <label>Immatriculation</label>
            <input v-model="form.immatriculation" required />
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
