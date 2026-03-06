<script>
  import { api } from './api.js';
  import { onMount, onDestroy } from 'svelte';
  import StartForm from './StartForm.svelte';
  import ScreenshotViewer from './ScreenshotViewer.svelte';
  import ControlPanel from './ControlPanel.svelte';
  import ExplanationModal from './ExplanationModal.svelte';

  export let taskId;
  export let onBack;

  let task = null;
  let clickMode = false;
  let showModal = false;
  let pendingAction = null;
  let pollInterval = null;

  onMount(loadTask);
  onDestroy(() => { if (pollInterval) clearInterval(pollInterval); });

  async function loadTask() {
    task = await api.getTask(taskId);
    if (task.screenshot_status === 'processing') startPolling();
  }

  function startPolling() {
    if (pollInterval) clearInterval(pollInterval);
    pollInterval = setInterval(async () => {
      const s = await api.screenshotStatus(taskId);
      if (s.status !== 'processing') {
        clearInterval(pollInterval);
        pollInterval = null;
        await loadTask();
      }
    }, 1000);
  }

  async function handleStart(data) {
    await api.startTask(taskId, data);
    await loadTask();
  }

  async function handleDownload(e) {
    const url = e.detail;
    await api.requestScreenshot(taskId, url);
    task.screenshot_status = 'processing';
    startPolling();
  }

  function handleAnnotate(e) {
    pendingAction = e.detail;
    clickMode = false;
    showModal = true;
  }

  function handleScroll(e) {
    pendingAction = { action_type: e.detail };
    showModal = true;
  }

  async function submitAnnotation(explanation) {
    showModal = false;
    await api.addAnnotation(taskId, { ...pendingAction, explanation });
    pendingAction = null;
    await loadTask();
  }

  function cancelModal() {
    showModal = false;
    pendingAction = null;
    clickMode = false;
  }

  async function handleComplete() {
    await api.completeTask(taskId);
    await loadTask();
  }
</script>

{#if !task}
  <p>Loading...</p>
{:else if task.status === 'new'}
  <StartForm taskName={task.name} {onBack} onSubmit={handleStart} />
{:else}
  <div class="detail-layout">
    <div class="screenshot-panel">
      <ScreenshotViewer {task} {clickMode} on:annotate={handleAnnotate} />
    </div>
    <ControlPanel
      {task}
      {clickMode}
      on:back={() => onBack()}
      on:download={handleDownload}
      on:toggleclick={() => clickMode = !clickMode}
      on:scroll={handleScroll}
      on:complete={handleComplete}
    />
  </div>
{/if}

<ExplanationModal show={showModal} onSubmit={submitAnnotation} onCancel={cancelModal} />

<style>
  .detail-layout { display: flex; height: 100vh; }
  .screenshot-panel { flex: 2; background: #f0f0f0; overflow: hidden; position: relative; }
</style>
