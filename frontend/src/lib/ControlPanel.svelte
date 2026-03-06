<script>
  import { createEventDispatcher } from 'svelte';
  import { statusLabel } from './utils.js';

  export let task;
  export let clickMode = false;

  const dispatch = createEventDispatcher();

  let url = '';

  function downloadScreenshot() {
    if (!url.trim()) return;
    dispatch('download', url.trim());
  }

  $: canScrollUp = task && task.scroll_position > 0;
  $: canScrollDown = task && task.screenshot_height && task.scroll_position < (task.screenshot_height - task.viewport_height);
  $: isEditable = task.status === 'in_progress';
  $: screenshotReady = task.screenshot_status === 'ready';
</script>

<div class="control-panel">
  <button class="back-btn" on:click={() => dispatch('back')}>Back to List</button>
  <h2>{task.name}</h2>
  <div class="status-badge {task.status}">{statusLabel(task.status)}</div>

  <div class="info-section">
    <div><strong>Website:</strong> {task.website}</div>
    <div><strong>Prompt:</strong> {task.prompt}</div>
    <div><strong>Plan:</strong> {task.plan}</div>
  </div>

  {#if isEditable && !screenshotReady}
    <div class="url-section">
      <input bind:value={url} placeholder="https://..." />
      <button on:click={downloadScreenshot} disabled={task.screenshot_status === 'processing'}>Download</button>
    </div>
  {/if}

  {#if isEditable && screenshotReady}
    <div class="action-buttons">
      <button class:active={clickMode} on:click={() => dispatch('toggleclick')}>Click</button>
      <button on:click={() => dispatch('scroll', 'scroll_up')} disabled={!canScrollUp}>Scroll Up</button>
      <button on:click={() => dispatch('scroll', 'scroll_down')} disabled={!canScrollDown}>Scroll Down</button>
    </div>
  {/if}

  {#if clickMode}
    <p class="hint">Draw a rectangle on the screenshot to annotate.</p>
  {/if}

  <div class="annotations-list">
    <h3>Annotations</h3>
    {#each (task.annotations || []) as ann}
      <div class="annotation-item">
        {#if ann.color}
          <span class="step" style="color: {ann.color};">#{ann.step_number}</span>
        {:else}
          <span class="step">#{ann.step_number}</span>
        {/if}
        <span class="type">{ann.action_type}</span>
        {#if ann.action_type === 'click'}
          <span class="coords">({ann.x}, {ann.y}) {ann.width}x{ann.height}</span>
        {/if}
        <span class="explanation">{ann.explanation}</span>
      </div>
    {/each}
    {#if !task.annotations?.length}
      <p class="empty">No annotations yet.</p>
    {/if}
  </div>

  {#if isEditable}
    <button class="btn-complete" on:click={() => dispatch('complete')}>Complete Task</button>
  {/if}
</div>

<style>
  .control-panel { flex: 1; padding: 16px; overflow-y: auto; border-left: 1px solid #ddd; }
  .back-btn { padding: 6px 14px; background: #eee; border: 1px solid #ccc; border-radius: 4px; cursor: pointer; margin-bottom: 10px; }

  .status-badge { display: inline-block; padding: 2px 10px; border-radius: 12px; font-size: 0.85em; margin-bottom: 12px; }
  .status-badge.in_progress { background: #fff3e0; color: #e65100; }
  .status-badge.completed { background: #e8f5e9; color: #2e7d32; }

  .info-section { margin: 12px 0; font-size: 0.9em; }
  .info-section div { margin-bottom: 6px; }

  .url-section { display: flex; gap: 8px; margin: 12px 0; }
  .url-section input { flex: 1; padding: 6px; border: 1px solid #ccc; border-radius: 4px; }
  .url-section button { padding: 6px 14px; background: #2196F3; color: white; border: none; border-radius: 4px; cursor: pointer; }

  .action-buttons { display: flex; gap: 8px; margin: 12px 0; }
  .action-buttons button { padding: 8px 14px; border: 1px solid #ccc; border-radius: 4px; cursor: pointer; background: white; }
  .action-buttons button.active { background: #2196F3; color: white; border-color: #2196F3; }
  .action-buttons button:disabled { opacity: 0.4; cursor: not-allowed; }
  .hint { color: #2196F3; font-style: italic; margin: 4px 0; }

  .annotations-list { margin: 16px 0; }
  .annotation-item { padding: 6px 0; border-bottom: 1px solid #eee; font-size: 0.9em; display: flex; gap: 8px; align-items: baseline; }
  .step { font-weight: bold; color: #1976d2; }
  .type { background: #e3f2fd; padding: 1px 6px; border-radius: 4px; font-size: 0.85em; }
  .coords { color: #666; font-size: 0.85em; }
  .explanation { color: #333; }
  .empty { color: #999; font-style: italic; }

  .btn-complete { width: 100%; padding: 10px; background: #ff9800; color: white; border: none; border-radius: 4px; cursor: pointer; margin-top: 16px; font-size: 1em; }
</style>
