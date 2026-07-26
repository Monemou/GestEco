<script setup>
import { ref, onMounted } from "vue";
import { communications, classes, niveaux, evenements } from "../../api/resources";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";

const rows = ref([]);
const classesList = ref([]);
const niveauxList = ref([]);
const evenementsList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  titre: "", contenu: "", canal: "email", destinataires: "tous",
  classe: null, niveau: null, evenement: null, statut: "brouillon",
});
const form = ref(emptyForm());

const columns = [
  { key: "titre", label: "Titre" },
  { key: "canal", label: "Canal" },
  { key: "destinataires", label: "Destinataires" },
  { key: "statut", label: "Statut" },
];

const statutTone = { "envoyé": "positif", "brouillon": "neutre", "planifié": "attente", "échoué": "negatif" };

async function loadAll() {
  loading.value = true;
  try {
    const [c, cl, n, e] = await Promise.all([
      communications.list({ ordering: "-date_envoi", page_size: 50 }),
      classes.list({ page_size: 100 }),
      niveaux.list({ page_size: 100 }),
      evenements.list({ page_size: 50 }),
    ]);
    rows.value = c.results;
    classesList.value = cl.results;
    niveauxList.value = n.results;
    evenementsList.value = e.results;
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
    await communications.create(form.value);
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
  if (!confirm(`Supprimer la communication "${row.titre}" ?`)) return;
  await communications.remove(row.id_comm);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Événements</span>
        <h1>Communications</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle communication</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @delete="handleDelete">
      <template #cell-statut="{ row }"><StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" /></template>
    </DataTable>

    <BaseModal v-if="showModal" title="Nouvelle communication" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Titre</label>
          <input v-model="form.titre" required />
        </div>

        <div class="field">
          <label>Contenu</label>
          <textarea v-model="form.contenu" rows="4" required></textarea>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Canal</label>
            <select v-model="form.canal">
              <option value="email">Email</option>
              <option value="SMS">SMS</option>
              <option value="affichage">Affichage</option>
              <option value="application">Application</option>
              <option value="courrier">Courrier</option>
            </select>
          </div>
          <div class="field">
            <label>Destinataires</label>
            <select v-model="form.destinataires">
              <option value="tous">Tous</option>
              <option value="par classe">Par classe</option>
              <option value="par niveau">Par niveau</option>
              <option value="parents uniquement">Parents uniquement</option>
              <option value="personnel uniquement">Personnel uniquement</option>
              <option value="élèves uniquement">Élèves uniquement</option>
            </select>
          </div>
        </div>

        <div class="field-row" v-if="form.destinataires === 'par classe'">
          <div class="field">
            <label>Classe concernée</label>
            <select v-model="form.classe">
              <option v-for="c in classesList" :key="c.id_classe" :value="c.id_classe">{{ c.libelle }}</option>
            </select>
          </div>
        </div>

        <div class="field-row" v-if="form.destinataires === 'par niveau'">
          <div class="field">
            <label>Niveau concerné</label>
            <select v-model="form.niveau">
              <option v-for="n in niveauxList" :key="n.id_niveau" :value="n.id_niveau">{{ n.libelle }}</option>
            </select>
          </div>
        </div>

        <div class="field">
          <label>Événement lié (optionnel)</label>
          <select v-model="form.evenement">
            <option :value="null">— Aucun —</option>
            <option v-for="e in evenementsList" :key="e.id_evenement" :value="e.id_evenement">{{ e.titre }}</option>
          </select>
        </div>

        <div class="field">
          <label>Statut</label>
          <select v-model="form.statut">
            <option value="brouillon">Brouillon</option>
            <option value="envoyé">Envoyé</option>
            <option value="planifié">Planifié</option>
          </select>
        </div>

        <p style="font-size: 12px; color: var(--color-slate); margin-top: -6px">
          L'expéditeur est déduit automatiquement de votre compte connecté.
        </p>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
