<script>
  import { api } from './api.js';
  import { onMount } from 'svelte';

  export let onNavigate;

  let tasks = [];
  let newTaskName = '';

  onMount(loadTasks);

  async function loadTasks() {
    tasks = await api.listTasks();
  }

  async function createTask() {
    if (!newTaskName.trim()) return;
    await api.createTask(newTaskName.trim());
    newTaskName = '';
    await loadTasks();
  }

  async function deleteTask(id) {
    await api.deleteTask(id);
    await loadTasks();
  }

  function statusLabel(s) {
    return { new: 'New', in_progress: 'In Progress', completed: 'Completed' }[s] || s;
  }

  function statusClass(s) {
    return { new: 'status-new', in_progress: 'status-progress', completed: 'status-done' }[s] || '';
  }
</script>

<div class="task-list">
  <h1>Annotation Tasks</h1>

  <div class="add-task">
    <input bind:value={newTaskName} placeholder="New task name..." on:keydown={(e) => e.key === 'Enter' && createTask()} />
    <button on:click={createTask}>Add Task</button>
  </div>

  <table>
    <thead>
      <tr><th>Name</th><th>Status</th><th>Actions</th></tr>
    </thead>
    <tbody>
      {#each tasks as task}
        <tr>
          <td>
            {#if task.status !== 'new'}
              <a href="#" on:click|preventDefault={() => onNavigate(task.id)}>{task.name}</a>
            {:else}
              {task.name}
            {/if}
          </td>
          <td><span class="status {statusClass(task.status)}">{statusLabel(task.status)}</span></td>
          <td class="actions">
            {#if task.status === 'new'}
              <button class="btn-start" on:click={() => onNavigate(task.id)}>Start</button>
            {/if}
            {#if task.status !== 'completed'}
              <button class="btn-delete" on:click={() => deleteTask(task.id)}>Delete</button>
            {/if}
          </td>
        </tr>
      {/each}
      {#if tasks.length === 0}
        <tr><td colspan="3" class="empty">No tasks yet. Create one above.</td></tr>
      {/if}
    </tbody>
  </table>
</div>

<style>
  .task-list { max-width: 800px; margin: 0 auto; padding: 20px; }
  .add-task { display: flex; gap: 10px; margin-bottom: 20px; }
  .add-task input { flex: 1; padding: 8px; border: 1px solid #ccc; border-radius: 4px; }
  .add-task button { padding: 8px 20px; background: #4CAF50; color: white; border: none; border-radius: 4px; cursor: pointer; }
  table { width: 100%; border-collapse: collapse; }
  th, td { padding: 10px; text-align: left; border-bottom: 1px solid #eee; }
  th { background: #f5f5f5; }
  .status { padding: 2px 8px; border-radius: 12px; font-size: 0.85em; }
  .status-new { background: #e3f2fd; color: #1565c0; }
  .status-progress { background: #fff3e0; color: #e65100; }
  .status-done { background: #e8f5e9; color: #2e7d32; }
  .actions { display: flex; gap: 6px; }
  .btn-start { padding: 4px 12px; background: #2196F3; color: white; border: none; border-radius: 4px; cursor: pointer; }
  .btn-delete { padding: 4px 12px; background: #f44336; color: white; border: none; border-radius: 4px; cursor: pointer; }
  a { color: #1976d2; text-decoration: none; }
  a:hover { text-decoration: underline; }
  .empty { text-align: center; color: #999; }
</style>
