<script>
  import { api } from './api.js';
  import { statusLabel } from './utils.js';
  import { onMount, onDestroy } from 'svelte';
  import ExplanationModal from './ExplanationModal.svelte';

  export let taskId;
  export let onBack;

  let task = null;
  let url = '';
  let clickMode = false;
  let showModal = false;
  let pendingAction = null;
  let pollInterval = null;

  // Rectangle drawing state
  let drawing = false;
  let drawStart = null;
  let drawCurrent = null;
  let imgEl = null;

  // Start form fields
  let website = '';
  let prompt = '';
  let plan = '';

  onMount(() => {
    loadTask();
    window.addEventListener('resize', updateScale);
  });
  onDestroy(() => {
    if (pollInterval) clearInterval(pollInterval);
    window.removeEventListener('resize', updateScale);
  });

  async function loadTask() {
    task = await api.getTask(taskId);
    if (task.screenshot_status === 'processing') startPolling();
  }

  async function startTaskAction() {
    await api.startTask(taskId, { website, prompt, plan });
    await loadTask();
  }

  async function downloadScreenshot() {
    if (!url.trim()) return;
    await api.requestScreenshot(taskId, url.trim());
    task.screenshot_status = 'processing';
    startPolling();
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

  const ANNOTATION_COLORS = ['#e53935','#8e24aa','#1e88e5','#00897b','#f4511e','#6d4c41','#3949ab','#00acc1','#7cb342','#c0ca33'];
  const MIN_RECT_SIZE = 5;

  function randomColor() {
    return ANNOTATION_COLORS[Math.floor(Math.random() * ANNOTATION_COLORS.length)];
  }

  function toImageCoords(e) {
    const rect = imgEl.getBoundingClientRect();
    const scaleX = imgEl.naturalWidth / imgEl.clientWidth;
    const scaleY = imgEl.naturalHeight / imgEl.clientHeight;
    return {
      x: Math.round((e.clientX - rect.left) * scaleX),
      y: Math.round((e.clientY - rect.top) * scaleY),
    };
  }

  function normalizeRect(a, b) {
    return {
      x: Math.min(a.x, b.x),
      y: Math.min(a.y, b.y),
      w: Math.abs(b.x - a.x),
      h: Math.abs(b.y - a.y),
    };
  }

  function handleMouseDown(e) {
    if (!clickMode || task.status !== 'in_progress') return;
    e.preventDefault();
    drawing = true;
    drawStart = toImageCoords(e);
    drawCurrent = drawStart;
  }

  function handleMouseMove(e) {
    if (!drawing) return;
    e.preventDefault();
    drawCurrent = toImageCoords(e);
  }

  function handleMouseUp(e) {
    if (!drawing) return;
    e.preventDefault();
    drawing = false;
    const end = toImageCoords(e);
    const { x, y, w, h } = normalizeRect(drawStart, end);
    drawStart = null;
    drawCurrent = null;
    if (w < MIN_RECT_SIZE && h < MIN_RECT_SIZE) return;
    pendingAction = { action_type: 'click', x, y, width: w, height: h, color: randomColor() };
    clickMode = false;
    showModal = true;
  }

  function scrollAction(direction) {
    pendingAction = { action_type: direction };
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

  async function completeTask() {
    await api.completeTask(taskId);
    await loadTask();
  }

  // Convert image coords to percentage for overlay positioning
  function pctX(x) { return imgEl ? (x / imgEl.naturalWidth) * 100 : 0; }
  function pctY(y) { return imgEl ? (y / imgEl.naturalHeight) * 100 : 0; }

  // Scale factor: displayed image width vs original viewport width
  let displayScale = 1;
  function updateScale() {
    if (imgEl) displayScale = imgEl.clientWidth / imgEl.naturalWidth;
  }

  $: canScrollUp = task && task.scroll_position > 0;
  $: canScrollDown = task && task.screenshot_height && task.scroll_position < (task.screenshot_height - task.viewport_height);
  $: isEditable = task && task.status === 'in_progress';
  $: screenshotReady = task && task.screenshot_status === 'ready';
  $: clickAnnotations = task?.annotations?.filter(a => a.action_type === 'click') || [];

  $: drawRect = (drawing && drawStart && drawCurrent) ? normalizeRect(drawStart, drawCurrent) : null;
</script>

{#if !task}
  <p>Loading...</p>
{:else if task.status === 'new'}
  <div class="start-form">
    <button class="back-btn" on:click={onBack}>Back</button>
    <h2>Start Task: {task.name}</h2>
    <label>Website <input bind:value={website} placeholder="Website description..." /></label>
    <label>Prompt <textarea bind:value={prompt} placeholder="Task prompt..." rows="3"></textarea></label>
    <label>Plan <textarea bind:value={plan} placeholder="Execution plan..." rows="3"></textarea></label>
    <button class="btn-primary" on:click={startTaskAction}>Start Task</button>
  </div>
{:else}
  <div class="detail-layout">
    <div class="screenshot-panel">
      {#if screenshotReady}
        <div class="screenshot-container" style="height: {task.viewport_height * displayScale}px; overflow: hidden;">
          <!-- svelte-ignore a11y_no_static_element_interactions -->
          <div
            class="screenshot-inner"
            style="position: relative; transform: translateY(-{task.scroll_position * displayScale}px);"
            on:mousedown={handleMouseDown}
            on:mousemove={handleMouseMove}
            on:mouseup={handleMouseUp}
          >
            <!-- svelte-ignore a11y_click_events_have_key_events a11y_no_noninteractive_element_interactions -->
            <img
              bind:this={imgEl}
              src="/screenshots/{task.screenshot_path}"
              alt="Screenshot"
              class:click-mode={clickMode}
              draggable="false"
              on:load={updateScale}
            />
            {#each clickAnnotations as ann}
              <div
                class="annotation-rect"
                style="left: {pctX(ann.x)}%; top: {pctY(ann.y)}%; width: {pctX(ann.width)}%; height: {pctY(ann.height)}%; border-color: {ann.color};"
                title={ann.explanation}
              >
                <span class="annotation-label" style="background: {ann.color};">{ann.step_number}</span>
              </div>
            {/each}
            {#if drawRect}
              <div
                class="annotation-rect drawing"
                style="left: {pctX(drawRect.x)}%; top: {pctY(drawRect.y)}%; width: {pctX(drawRect.w)}%; height: {pctY(drawRect.h)}%;"
              ></div>
            {/if}
          </div>
        </div>
      {:else if task.screenshot_status === 'processing'}
        <div class="placeholder">Taking screenshot...</div>
      {:else if task.screenshot_status === 'error'}
        <div class="placeholder error">Screenshot failed. Try again.</div>
      {:else}
        <div class="placeholder">No screenshot yet. Enter a URL and click Download.</div>
      {/if}
    </div>

    <div class="control-panel">
      <button class="back-btn" on:click={onBack}>Back to List</button>
      <h2>{task.name}</h2>
      <div class="status-badge {task.status}">{statusLabel(task.status)}</div>

      <div class="info-section">
        <div><strong>Website:</strong> {task.website}</div>
        <div><strong>Prompt:</strong> {task.prompt}</div>
        <div><strong>Plan:</strong> {task.plan}</div>
      </div>

      {#if isEditable && task.screenshot_status !== 'ready'}
        <div class="url-section">
          <input bind:value={url} placeholder="https://..." />
          <button on:click={downloadScreenshot} disabled={task.screenshot_status === 'processing'}>Download</button>
        </div>
      {/if}

      {#if isEditable && screenshotReady}
        <div class="action-buttons">
          <button class:active={clickMode} on:click={() => clickMode = !clickMode}>Click</button>
          <button on:click={() => scrollAction('scroll_up')} disabled={!canScrollUp}>Scroll Up</button>
          <button on:click={() => scrollAction('scroll_down')} disabled={!canScrollDown}>Scroll Down</button>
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
        <button class="btn-complete" on:click={completeTask}>Complete Task</button>
      {/if}
    </div>
  </div>
{/if}

<ExplanationModal show={showModal} onSubmit={submitAnnotation} onCancel={cancelModal} />

<style>
  .start-form { max-width: 500px; margin: 40px auto; padding: 20px; }
  .start-form label { display: block; margin-bottom: 12px; }
  .start-form input, .start-form textarea { width: 100%; padding: 8px; margin-top: 4px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
  .btn-primary { padding: 10px 24px; background: #4CAF50; color: white; border: none; border-radius: 4px; cursor: pointer; }
  .back-btn { padding: 6px 14px; background: #eee; border: 1px solid #ccc; border-radius: 4px; cursor: pointer; margin-bottom: 10px; }

  .detail-layout { display: flex; height: 100vh; }
  .screenshot-panel { flex: 2; background: #f0f0f0; overflow: hidden; position: relative; }
  .screenshot-container { position: relative; }
  .screenshot-inner { user-select: none; }
  .screenshot-inner img { display: block; width: 100%; cursor: default; }
  .screenshot-inner img.click-mode { cursor: crosshair; }
  .control-panel { flex: 1; padding: 16px; overflow-y: auto; border-left: 1px solid #ddd; }

  .placeholder { display: flex; align-items: center; justify-content: center; height: 400px; color: #999; font-size: 1.1em; }
  .placeholder.error { color: #f44336; }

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

  .annotation-rect {
    position: absolute;
    border: 3px solid;
    pointer-events: none;
    box-sizing: border-box;
  }
  .annotation-rect.drawing {
    border: 2px dashed #1976d2;
  }
  .annotation-label {
    position: absolute;
    top: -2px; left: -2px;
    color: white;
    font-size: 11px; font-weight: bold;
    padding: 1px 5px;
    border-radius: 0 0 4px 0;
    line-height: 1.4;
  }
</style>
