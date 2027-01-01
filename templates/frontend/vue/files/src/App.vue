<script setup>
import { computed, ref } from 'vue';

const tasks = ref([{ text: 'Edit src/App.vue', done: false }, { text: 'Build with Vite', done: false }]);
const draft = ref('');
const open = computed(() => tasks.value.filter(task => !task.done).length);
function add() {
  if (draft.value.trim()) tasks.value.push({ text: draft.value.trim(), done: false });
  draft.value = '';
}
</script>

<template>
  <main>
    <small>VUE 3 / FIRST STEPS</small>
    <h1>__APP_NAME__</h1>
    <p>{{ open }} tasks remaining</p>
    <label v-for="(task, index) in tasks" :key="index">
      <input type="checkbox" v-model="task.done" /> <span>{{ task.text }}</span>
    </label>
    <form @submit.prevent="add">
      <input v-model="draft" required maxlength="120" aria-label="New task" placeholder="Add a task" />
      <button>Add</button>
    </form>
  </main>
</template>

<style>
body { margin: 0; background: #f2f7f5; color: #183c31; font: 1rem/1.6 system-ui; }
main { max-width: 34rem; margin: 12vh auto; padding: 2rem; overflow-wrap: anywhere; }
small { letter-spacing: .16em; font-weight: 700; }
h1 { font-size: 2.6rem; margin: .3em 0; line-height: 1.1; }
label { display: block; background: white; border-bottom: 1px solid #d8e7e2; padding: 1rem; }
input:checked + span { text-decoration: line-through; color: #607971; }
form { display: flex; margin-top: 1.5rem; }
form input, button { font: inherit; border: 1px solid #205b4a; padding: .65rem 1rem; }
form input { min-width: 0; flex: 1; }
button { background: #205b4a; color: white; cursor: pointer; }
</style>
