<script setup>
defineProps({
  label: { type: String, required: true },
  tone: {
    type: String,
    default: "neutre",
    validator: (v) => ["positif", "negatif", "neutre", "attente"].includes(v),
  },
});
</script>

<template>
  <span class="cachet" :class="`cachet--${tone}`">{{ label }}</span>
</template>
