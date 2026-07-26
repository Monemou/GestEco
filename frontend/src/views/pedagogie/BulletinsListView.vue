<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { useRouter } from "vue-router";
import client from "../../api/client";
import { bulletins, eleves, periodesEval, anneesScolaires } from "../../api/resources";
import { periodeEvalFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const router = useRouter();

const rows = ref([]);
const elevesList = ref([]);
const periodesList = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const calculEnCours = ref(false);
const calculInfo = ref(null); // { classe_libelle, effectif_classe, erreur }

const emptyForm = () => ({
  eleve: null, periode: null, moyenne_generale: "", rang: "", appreciation: "",
  decision: "admis", appreciation_conseil: "", est_publie: false,
});
const form = ref(emptyForm());

const columns = [
  { key: "eleve_nom", label: "Élève" },
  { key: "moyenne_generale", label: "Moyenne /20" },
  { key: "rang", label: "Rang" },
  { key: "decision", label: "Décision" },
  { key: "est_publie", label: "Publié" },
];

const statutTone = { "réalisé": "positif" };
const anneesOptions = computed(() => anneesList.value.map((a) => ({ value: a.id_annee, label: a.libelle })));

async function createPeriode(payload) {
  return periodesEval.create(payload);
}
function onPeriodeCreated(created) {
  periodesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [b, e, p, a] = await Promise.all([
      bulletins.list({ page_size: 100 }),
      eleves.list({ page_size: 200 }),
      periodesEval.list({ page_size: 50 }),
      anneesScolaires.list({ page_size: 20 }),
    ]);
    rows.value = b.results;
    elevesList.value = e.results;
    periodesList.value = p.results;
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
  calculInfo.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id_bulletin;
  form.value = { ...row };
  formError.value = null;
  calculInfo.value = null;
  showModal.value = true;
}

function irVersImpression(row) {
  router.push({ name: "bulletin-impression", params: { id: row.id_bulletin } });
}

// Calcul automatique dès que l'élève ET la période sont renseignés (uniquement à
// la création — en édition, on ne veut pas écraser silencieusement une saisie
// manuelle déjà enregistrée).
watch([() => form.value.eleve, () => form.value.periode], async ([eleve, periode]) => {
  if (editingId.value || !eleve || !periode) return;
  calculEnCours.value = true;
  calculInfo.value = null;
  try {
    const res = await client.get("/api/pedagogie/bulletins/calculer/", { params: { eleve, periode } });
    const d = res.data;
    if (d.erreur) {
      calculInfo.value = { erreur: d.erreur };
      return;
    }
    if (d.moyenne_generale !== null) {
      form.value.moyenne_generale = d.moyenne_generale;
      form.value.rang = d.rang;
      form.value.appreciation = d.appreciation;
      form.value.decision = d.decision_suggeree || form.value.decision;
    }
    calculInfo.value = { classe_libelle: d.classe_libelle, effectif_classe: d.effectif_classe, sansNotes: d.moyenne_generale === null };
  } catch {
    calculInfo.value = { erreur: "Impossible de calculer automatiquement — vous pouvez saisir les valeurs manuellement." };
  } finally {
    calculEnCours.value = false;
  }
});

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await bulletins.update(editingId.value, form.value);
    else await bulletins.create(form.value);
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
  if (!confirm("Supprimer ce bulletin ?")) return;
  await bulletins.remove(row.id_bulletin);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Pédagogie</span>
        <h1>Bulletins</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Générer un bulletin</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete" empty-label="Aucun bulletin visible (les parents/élèves ne voient que les bulletins publiés).">
      <template #cell-moyenne_generale="{ row }"><span class="datatable__mono">{{ row.moyenne_generale }}</span></template>
      <template #cell-est_publie="{ row }">
        <StatusBadge :label="row.est_publie ? 'publié' : 'brouillon'" :tone="row.est_publie ? 'positif' : 'attente'" />
      </template>
      <template #row-actions-extra="{ row }">
        <button class="btn-icon" title="Imprimer / Télécharger en PDF" @click="irVersImpression(row)">⎙</button>
      </template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le bulletin' : 'Nouveau bulletin'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field-row">
          <div class="field">
            <label>Élève</label>
            <select v-model="form.eleve" required>
              <option v-for="e in elevesList" :key="e.id_eleve" :value="e.id_eleve">{{ e.nom }} {{ e.prenom }}</option>
            </select>
          </div>
          <QuickCreateSelect
            v-model="form.periode"
            label="Période"
            :options="periodesList.map((p) => ({ value: p.id_periode, label: p.libelle }))"
            create-title="Nouvelle période d'évaluation"
            create-button-label="Créer la période"
            :fields="periodeEvalFields(anneesOptions)"
            :on-submit="createPeriode"
            :map-to-option="(p) => ({ value: p.id_periode, label: p.libelle })"
            @created="onPeriodeCreated"
          />
        </div>

        <p v-if="calculEnCours" class="calc-hint">Calcul en cours…</p>
        <p v-else-if="calculInfo?.erreur" class="calc-hint calc-hint--error">{{ calculInfo.erreur }}</p>
        <p v-else-if="calculInfo?.sansNotes" class="calc-hint calc-hint--warn">
          Aucune note trouvée pour {{ calculInfo.classe_libelle }} sur cette période — saisie manuelle nécessaire.
        </p>
        <p v-else-if="calculInfo" class="calc-hint calc-hint--ok">
          ✓ Moyenne, rang et appréciation calculés automatiquement ({{ calculInfo.classe_libelle }},
          {{ calculInfo.effectif_classe }} élève(s) noté(s)) — modifiables ci-dessous avant enregistrement.
        </p>

        <div class="field-row">
          <div class="field">
            <label>Moyenne générale (/20)</label>
            <input v-model="form.moyenne_generale" type="number" step="0.01" min="0" max="20" required />
          </div>
          <div class="field">
            <label>Rang</label>
            <input v-model.number="form.rang" type="number" min="1" />
          </div>
        </div>

        <div class="field">
          <label>Décision</label>
          <select v-model="form.decision">
            <option value="admis">Admis</option>
            <option value="admis avec mention">Admis avec mention</option>
            <option value="redoublant">Redoublant</option>
            <option value="ajourné">Ajourné</option>
            <option value="exclu">Exclu</option>
          </select>
        </div>

        <div class="field">
          <label>Appréciation</label>
          <textarea v-model="form.appreciation" rows="2"></textarea>
        </div>

        <div class="field">
          <label>Appréciation du conseil de classe</label>
          <textarea v-model="form.appreciation_conseil" rows="2"></textarea>
        </div>

        <div class="field">
          <label>Publier aux parents/élève ?</label>
          <select v-model="form.est_publie">
            <option :value="false">Non (brouillon)</option>
            <option :value="true">Oui</option>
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

<style scoped>
.calc-hint {
  font-size: 12px;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  margin: -6px 0 14px;
}

.calc-hint--ok {
  background: var(--color-sage-soft);
  color: var(--color-sage);
}

.calc-hint--warn {
  background: var(--color-amber-soft);
  color: #92660a;
}

.calc-hint--error {
  background: var(--color-clay-soft);
  color: var(--color-clay);
}
</style>
