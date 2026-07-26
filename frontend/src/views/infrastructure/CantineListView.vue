<script setup>
import { ref, onMounted } from "vue";
import { cantineMenus } from "../../api/resources";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";

const rows = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  date_menu: "", type_repas: "déjeuner", entree: "", plat_principal: "",
  accompagnement: "", dessert: "", prix_unitaire: "", nb_prevus: 0, allergenes: "",
});
const form = ref(emptyForm());

const columns = [
  { key: "date_menu", label: "Date" },
  { key: "type_repas", label: "Repas" },
  { key: "plat_principal", label: "Plat principal" },
  { key: "prix_unitaire", label: "Prix (GNF)" },
  { key: "nb_prevus", label: "Nb prévus" },
];

async function loadAll() {
  loading.value = true;
  try {
    const res = await cantineMenus.list({ ordering: "-date_menu", page_size: 50 });
    rows.value = res.results;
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
  editingId.value = row.id_menu;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await cantineMenus.update(editingId.value, form.value);
    else await cantineMenus.create(form.value);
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
  if (!confirm("Supprimer ce menu ?")) return;
  await cantineMenus.remove(row.id_menu);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Infrastructure</span>
        <h1>Menus de cantine</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouveau menu</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le menu' : 'Nouveau menu'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field-row">
          <div class="field">
            <label>Date</label>
            <input v-model="form.date_menu" type="date" required />
          </div>
          <div class="field">
            <label>Type de repas</label>
            <select v-model="form.type_repas">
              <option value="petit-déjeuner">Petit-déjeuner</option>
              <option value="déjeuner">Déjeuner</option>
              <option value="goûter">Goûter</option>
            </select>
          </div>
        </div>

        <div class="field">
          <label>Entrée</label>
          <input v-model="form.entree" />
        </div>
        <div class="field">
          <label>Plat principal</label>
          <input v-model="form.plat_principal" required />
        </div>
        <div class="field-row">
          <div class="field">
            <label>Accompagnement</label>
            <input v-model="form.accompagnement" />
          </div>
          <div class="field">
            <label>Dessert</label>
            <input v-model="form.dessert" />
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Prix unitaire (GNF)</label>
            <input v-model="form.prix_unitaire" type="number" step="0.01" required />
          </div>
          <div class="field">
            <label>Nombre prévu</label>
            <input v-model.number="form.nb_prevus" type="number" min="0" />
          </div>
        </div>

        <div class="field">
          <label>Allergènes</label>
          <input v-model="form.allergenes" placeholder="Ex : arachides, gluten…" />
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
