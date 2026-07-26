<script setup>
import { ref, onMounted } from "vue";
import { utilisateurs, personnel, eleves, parentsTuteurs } from "../../api/resources";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";

const rows = ref([]);
const personnelList = ref([]);
const elevesList = ref([]);
const parentsList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ username: "", email: "", password: "", is_active: true });
const form = ref(emptyForm());

const lienType = ref(""); // "" | "personnel" | "eleve" | "parent"
const lienId = ref(null);

const columns = [
  { key: "username", label: "Nom d'utilisateur", mono: true },
  { key: "email", label: "Email" },
  { key: "profil", label: "Profil lié" },
  { key: "is_active", label: "Statut" },
];

async function loadAll() {
  loading.value = true;
  try {
    const [u, p, e, pt] = await Promise.all([
      utilisateurs.list({ page_size: 200 }),
      personnel.list({ page_size: 200 }),
      eleves.list({ page_size: 300 }),
      parentsTuteurs.list({ page_size: 200 }),
    ]);
    rows.value = u.results;
    personnelList.value = p.results;
    elevesList.value = e.results;
    parentsList.value = pt.results;
  } finally {
    loading.value = false;
  }
}

onMounted(loadAll);

function openCreate() {
  editingId.value = null;
  form.value = emptyForm();
  lienType.value = "";
  lienId.value = null;
  formError.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id;
  form.value = { username: row.username, email: row.email, password: "", is_active: row.is_active };
  formError.value = null;
  if (row.profil_lie?.type === "personnel" || row.profil_lie?.type === "eleve") {
    lienType.value = row.profil_lie.type;
    lienId.value = row.profil_lie.id;
  } else {
    lienType.value = "";
    lienId.value = null;
  }
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    const payload = { ...form.value };
    if (!payload.password) delete payload.password;

    let userId = editingId.value;
    if (editingId.value) {
      await utilisateurs.update(editingId.value, payload);
    } else {
      const created = await utilisateurs.create(payload);
      userId = created.id;
    }

    if (lienType.value && lienId.value) {
      if (lienType.value === "personnel") await personnel.update(lienId.value, { user: userId });
      if (lienType.value === "eleve") await eleves.update(lienId.value, { user: userId });
      if (lienType.value === "parent") await parentsTuteurs.update(lienId.value, { user: userId });
    }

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
  if (!confirm(`Supprimer le compte "${row.username}" ? Cette action est irréversible.`)) return;
  await utilisateurs.remove(row.id);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Administration — réservé à la direction</span>
        <h1>Utilisateurs</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouveau compte</button>
    </div>

    <p class="hint-text">
      Le rôle et les droits d'un compte découlent du profil auquel il est lié (Personnel, selon son
      poste ; Élève ; ou Parent/Tuteur). Un compte sans profil lié n'a accès à aucune donnée métier.
    </p>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-profil="{ row }">{{ row.profil_lie?.libelle || "— Non lié —" }}</template>
      <template #cell-is_active="{ row }">
        <StatusBadge :label="row.is_active ? 'actif' : 'désactivé'" :tone="row.is_active ? 'positif' : 'negatif'" />
      </template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le compte' : 'Nouveau compte utilisateur'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field-row">
          <div class="field">
            <label>Nom d'utilisateur</label>
            <input v-model="form.username" required />
          </div>
          <div class="field">
            <label>Email</label>
            <input v-model="form.email" type="email" />
          </div>
        </div>

        <div class="field">
          <label>{{ editingId ? "Nouveau mot de passe (laisser vide pour ne pas changer)" : "Mot de passe" }}</label>
          <input v-model="form.password" type="password" :required="!editingId" minlength="8" />
        </div>

        <div class="field">
          <label>Compte actif ?</label>
          <select v-model="form.is_active">
            <option :value="true">Oui</option>
            <option :value="false">Non (accès bloqué)</option>
          </select>
        </div>

        <div class="link-section">
          <p class="link-section__title">Attribution de privilège — lier à un profil</p>
          <div class="field-row">
            <div class="field">
              <label>Type de profil</label>
              <select v-model="lienType">
                <option value="">— Aucun changement —</option>
                <option value="personnel">Personnel (direction, enseignant, administratif...)</option>
                <option value="eleve">Élève</option>
                <option value="parent">Parent / tuteur</option>
              </select>
            </div>
            <div class="field" v-if="lienType === 'personnel'">
              <label>Membre du personnel</label>
              <select v-model="lienId">
                <option :value="null">— Sélectionner —</option>
                <option v-for="p in personnelList" :key="p.id_personnel" :value="p.id_personnel">
                  {{ p.nom }} {{ p.prenom }} — {{ p.poste_intitule }}
                </option>
              </select>
            </div>
            <div class="field" v-if="lienType === 'eleve'">
              <label>Élève</label>
              <select v-model="lienId">
                <option :value="null">— Sélectionner —</option>
                <option v-for="e in elevesList" :key="e.id_eleve" :value="e.id_eleve">{{ e.nom }} {{ e.prenom }} — {{ e.matricule }}</option>
              </select>
            </div>
            <div class="field" v-if="lienType === 'parent'">
              <label>Parent / tuteur</label>
              <select v-model="lienId">
                <option :value="null">— Sélectionner —</option>
                <option v-for="p in parentsList" :key="p.id_parent" :value="p.id_parent">
                  {{ p.nom }} {{ p.prenom }} ({{ p.lien_parente }})
                </option>
              </select>
            </div>
          </div>
          <p style="font-size: 11px; color: var(--color-slate); margin-top: -4px">
            Choisir un profil ici le lie à ce compte (remplace un éventuel lien précédent de ce profil).
            Laisser sur « Aucun changement » conserve les liens existants tels quels.
          </p>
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
.hint-text {
  font-size: 12.5px;
  color: var(--color-slate);
  margin: 0 0 16px;
}

.link-section {
  border-top: 1px solid var(--color-border);
  margin-top: 16px;
  padding-top: 16px;
}

.link-section__title {
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--color-slate);
  margin: 0 0 12px;
}
</style>
