<script setup>
import { ref, onMounted } from "vue";
import { paiements, eleves, fraisScolarite } from "../../api/resources";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const elevesList = ref([]);
const fraisList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ eleve: null, frais: null, montant_paye: "", mode_paiement: "espèces" });
const form = ref(emptyForm());

const columns = [
  { key: "numero_recu", label: "N° Reçu", mono: true },
  { key: "eleve_nom", label: "Élève" },
  { key: "frais_type", label: "Type de frais" },
  { key: "montant_paye", label: "Montant (GNF)" },
  { key: "mode_paiement", label: "Mode" },
  { key: "statut", label: "Statut" },
];

const statutTone = { "validé": "positif", "en attente": "attente", "annulé": "negatif", "remboursé": "neutre" };

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = [
  { key: "numero_recu", label: "N° Reçu", mono: true },
  { key: "eleve_nom", label: "Élève" },
  { key: "frais_type", label: "Type de frais" },
  { key: "montant_paye", label: "Montant (GNF)", mono: true },
  { key: "mode_paiement", label: "Mode de paiement" },
  { key: "statut", label: "Statut" },
  { key: "date_paiement", label: "Date du paiement", mono: true },
  { key: "observation", label: "Observation" },
];

function openDetail(row) {
  detailRow.value = row;
  showDetailModal.value = true;
}

async function loadAll() {
  loading.value = true;
  try {
    const [p, e, f] = await Promise.all([
      paiements.list({ ordering: "-date_paiement", page_size: 50 }),
      eleves.list({ page_size: 200 }),
      fraisScolarite.list({ page_size: 100 }),
    ]);
    rows.value = p.results;
    elevesList.value = e.results;
    fraisList.value = f.results;
  } catch (err) {
    // L'utilisateur n'a peut-être pas les droits (parent/élève) — la vue reste utilisable en lecture vide.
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
    await paiements.create(form.value);
    showModal.value = false;
    await loadAll();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Finances</span>
        <h1>Paiements</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Enregistrer un paiement</button>
    </div>

    <DataTable
      :columns="columns"
      :rows="rows"
      :loading="loading"
      :empty-label="'Aucun paiement visible avec votre compte.'"
      show-detail
      :show-edit="false"
      :show-delete="false"
      @detail="openDetail"
    >
      <template #cell-montant_paye="{ row }">
        <span class="datatable__mono">{{ row.montant_paye }}</span>
      </template>
      <template #cell-statut="{ row }">
        <StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" />
      </template>
      <template #cell-mode_paiement="{ row }">{{ row.mode_paiement }}</template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail du paiement" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <BaseModal v-if="showModal" title="Enregistrer un paiement" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Élève</label>
          <select v-model="form.eleve" required>
            <option v-for="e in elevesList" :key="e.id_eleve" :value="e.id_eleve">
              {{ e.nom }} {{ e.prenom }} — {{ e.matricule }}
            </option>
          </select>
        </div>

        <div class="field">
          <label>Frais concerné</label>
          <select v-model="form.frais" required>
            <option v-for="f in fraisList" :key="f.id_frais" :value="f.id_frais">
              {{ f.type_frais }} — {{ f.montant_total }} GNF
            </option>
          </select>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Montant payé (GNF)</label>
            <input v-model="form.montant_paye" type="number" step="0.01" min="0" required />
          </div>
          <div class="field">
            <label>Mode de paiement</label>
            <select v-model="form.mode_paiement">
              <option value="espèces">Espèces</option>
              <option value="virement bancaire">Virement bancaire</option>
              <option value="chèque">Chèque</option>
              <option value="mobile money">Mobile Money</option>
              <option value="carte bancaire">Carte bancaire</option>
            </select>
          </div>
        </div>

        <p style="font-size: 12px; color: var(--color-slate); margin-top: -6px">
          Le caissier est déduit automatiquement de votre compte connecté.
        </p>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
