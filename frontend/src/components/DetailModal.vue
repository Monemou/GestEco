<script setup>
import BaseModal from "./BaseModal.vue";

const props = defineProps({
  title: { type: String, required: true },
  row: { type: Object, required: true },
  // [{ key, label, mono?: bool }] — key peut être un chemin simple (row[key])
  fields: { type: Array, required: true },
});

defineEmits(["close"]);

function valeur(field) {
  const v = props.row[field.key];
  if (v === null || v === undefined || v === "") return "—";
  if (typeof v === "boolean") return v ? "Oui" : "Non";
  return v;
}
</script>

<template>
  <BaseModal :title="title" @close="$emit('close')">
    <dl class="detail-grid">
      <template v-for="f in fields" :key="f.key">
        <dt>{{ f.label }}</dt>
        <dd :class="{ 'detail-grid__mono': f.mono }">{{ valeur(f) }}</dd>
      </template>
    </dl>
    <div class="form-actions">
      <button type="button" class="btn btn-ghost" @click="$emit('close')">Fermer</button>
    </div>
  </BaseModal>
</template>

<style scoped>
.detail-grid {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 10px 18px;
  margin: 0;
}

.detail-grid dt {
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--color-slate);
  white-space: nowrap;
  padding-top: 1px;
}

.detail-grid dd {
  margin: 0;
  font-size: 13.5px;
  color: var(--color-ink);
}

.detail-grid__mono {
  font-family: var(--font-mono);
  font-size: 12.5px;
}
</style>
