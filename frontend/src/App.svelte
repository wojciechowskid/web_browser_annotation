<script>
  import TaskList from './lib/TaskList.svelte';
  import TaskDetail from './lib/TaskDetail.svelte';

  let currentTaskId = null;

  function navigate(taskId) {
    currentTaskId = taskId;
  }

  function goBack() {
    currentTaskId = null;
  }
</script>

{#if currentTaskId}
  <TaskDetail taskId={currentTaskId} onBack={goBack} />
{:else}
  <TaskList onNavigate={navigate} />
{/if}
