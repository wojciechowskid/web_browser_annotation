<script>
  export let show = false;
  export let onSubmit;
  export let onCancel;

  let explanation = '';

  function handleSubmit() {
    if (explanation.trim()) {
      onSubmit(explanation.trim());
      explanation = '';
    }
  }

  function handleCancel() {
    explanation = '';
    onCancel();
  }
</script>

{#if show}
  <!-- svelte-ignore a11y_click_events_have_key_events a11y_no_static_element_interactions -->
  <div class="overlay" on:click={handleCancel}>
    <!-- svelte-ignore a11y_click_events_have_key_events a11y_no_static_element_interactions -->
    <div class="modal" on:click|stopPropagation>
      <h3>Add Explanation</h3>
      <textarea bind:value={explanation} placeholder="Describe this action..." rows="3"></textarea>
      <div class="buttons">
        <button on:click={handleCancel}>Cancel</button>
        <button class="primary" on:click={handleSubmit} disabled={!explanation.trim()}>Save</button>
      </div>
    </div>
  </div>
{/if}

<style>
  .overlay {
    position: fixed; top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center;
    z-index: 1000;
  }
  .modal {
    background: white; padding: 20px; border-radius: 8px; min-width: 400px;
  }
  textarea { width: 100%; margin: 10px 0; padding: 8px; box-sizing: border-box; }
  .buttons { display: flex; gap: 10px; justify-content: flex-end; }
  button { padding: 6px 16px; cursor: pointer; border: 1px solid #ccc; border-radius: 4px; background: white; }
  button.primary { background: #4CAF50; color: white; border-color: #4CAF50; }
  button:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
