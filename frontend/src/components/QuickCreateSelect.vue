<script setup>
import { ref, reactive, watch } from "vue";
import BaseModal from "./BaseModal.vue";

const props = defineProps({
  modelValue: { type: [Number, String, null], default: null },
  options: { type: Array, required: true }, // [{ value, label }]
  label: { type: String, required: true },
  required: { type: Boolean, default: true },
  createTitle: { type: String, required: true },
  createButtonLabel: { type: String, default: "Créer" },
  // Spécification des champs du mini-formulaire de création :
  // [{ key, label, type: 'text'|'number'|'date'|'email'|'select', required, default, options }]
  fields: { type: Array, required: true },
  // async (payload) => rawCreatedObject — le composant appelant fournit l'appel API réel
  onSubmit: { type: Function, required: true },
  // rawCreatedObject => { value, label } — pour peupler l'option et la sélection automatique
  mapToOption: { type: Function, required: true },
});

const emit = defineEmits(["update:modelValue", "created"]);

const showCreate = ref(false);
const creating = ref(false);
const createError = ref(null);

function buildEmptyForm() {
  const obj = {};
  for (const f of props.fields) {
    obj[f.key] = f.default !== undefined ? f.default : "";
  }
  return obj;
}

const localForm = reactive(buildEmptyForm());

function resetForm() {
  Object.assign(localForm, buildEmptyForm());
}

watch(showCreate, (open) => {
  if (open) {
    resetForm();
    createError.value = null;
  }
});

function handleSelectChange(event) {
  const raw = event.target.value;
  emit("update:modelValue", raw === "" ? null : isNaN(raw) ? raw : Number(raw));
}

async function handleCreate() {
  creating.value = true;
  createError.value = null;
  try {
    const created = await props.onSubmit({ ...localForm });
    const option = props.mapToOption(created);
    emit("created", created);
    emit("update:modelValue", option.value);
    showCreate.value = false;
  } catch (err) {
    const data = err?.response?.data;
    createError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    creating.value = false;
  }
}
</script>

<template>
  <div class="field">
    <label>{{ label }}</label>
    <div class="qcs__row">
      <select :value="modelValue" @change="handleSelectChange" :required="required">
        <option :value="null" disabled>— Sélectionner —</option>
        <option v-for="opt in options" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
      </select>
      <button type="button" class="qcs__add-btn" @click="showCreate = true" :title="createTitle">+</button>
    </div>

    <BaseModal v-if="showCreate" :title="createTitle" @close="showCreate = false">
      <form @submit.prevent="handleCreate">
        <div class="form-error" v-if="createError">{{ createError }}</div>

        <div class="field" v-for="f in fields" :key="f.key">
          <label>{{ f.label }}</label>
          <select v-if="f.type === 'select'" v-model="localForm[f.key]" :required="f.required">
            <option v-for="opt in f.options" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
          </select>
          <input v-else :type="f.type" v-model="localForm[f.key]" :required="f.required" />
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showCreate = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="creating">
            {{ creating ? "Création…" : createButtonLabel }}
          </button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>

<style scoped>
.qcs__row {
  display: flex;
  gap: 6px;
}

.qcs__row select {
  flex: 1;
}

.qcs__add-btn {
  flex-shrink: 0;
  width: 38px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border-strong);
  background: var(--color-amber-soft);
  color: var(--color-amber);
  font-size: 17px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.12s ease;
}

.qcs__add-btn:hover {
  background: var(--color-amber);
  color: #fff;
}
</style>
