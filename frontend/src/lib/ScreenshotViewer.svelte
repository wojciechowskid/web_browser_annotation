<script>
  import { onMount, onDestroy, createEventDispatcher } from 'svelte';
  import { toImageCoords, normalizeRect, pctX, pctY, randomColor, MIN_RECT_SIZE } from './drawing.js';

  export let task;
  export let clickMode = false;

  const dispatch = createEventDispatcher();

  let imgEl = null;
  let drawing = false;
  let drawStart = null;
  let drawCurrent = null;
  let displayScale = 1;

  function updateScale() {
    if (imgEl) displayScale = imgEl.clientWidth / imgEl.naturalWidth;
  }

  onMount(() => window.addEventListener('resize', updateScale));
  onDestroy(() => window.removeEventListener('resize', updateScale));

  function handleMouseDown(e) {
    if (!clickMode || task.status !== 'in_progress') return;
    e.preventDefault();
    drawing = true;
    drawStart = toImageCoords(e, imgEl);
    drawCurrent = drawStart;
  }

  function handleMouseMove(e) {
    if (!drawing) return;
    e.preventDefault();
    drawCurrent = toImageCoords(e, imgEl);
  }

  function handleMouseUp(e) {
    if (!drawing) return;
    e.preventDefault();
    drawing = false;
    const end = toImageCoords(e, imgEl);
    const { x, y, w, h } = normalizeRect(drawStart, end);
    drawStart = null;
    drawCurrent = null;
    if (w < MIN_RECT_SIZE && h < MIN_RECT_SIZE) return;
    dispatch('annotate', { action_type: 'click', x, y, width: w, height: h, color: randomColor() });
  }

  $: clickAnnotations = task?.annotations?.filter(a => a.action_type === 'click') || [];
  $: drawRect = (drawing && drawStart && drawCurrent) ? normalizeRect(drawStart, drawCurrent) : null;
</script>

{#if task.screenshot_status === 'ready'}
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
          style="left: {pctX(ann.x, imgEl)}%; top: {pctY(ann.y, imgEl)}%; width: {pctX(ann.width, imgEl)}%; height: {pctY(ann.height, imgEl)}%; border-color: {ann.color};"
          title={ann.explanation}
        >
          <span class="annotation-label" style="background: {ann.color};">{ann.step_number}</span>
        </div>
      {/each}
      {#if drawRect}
        <div
          class="annotation-rect drawing"
          style="left: {pctX(drawRect.x, imgEl)}%; top: {pctY(drawRect.y, imgEl)}%; width: {pctX(drawRect.w, imgEl)}%; height: {pctY(drawRect.h, imgEl)}%;"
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

<style>
  .screenshot-container { position: relative; }
  .screenshot-inner { user-select: none; }
  .screenshot-inner img { display: block; width: 100%; cursor: default; }
  .screenshot-inner img.click-mode { cursor: crosshair; }

  .placeholder { display: flex; align-items: center; justify-content: center; height: 400px; color: #999; font-size: 1.1em; }
  .placeholder.error { color: #f44336; }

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
