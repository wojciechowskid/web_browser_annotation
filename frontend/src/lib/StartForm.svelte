<script>
  export let taskName;
  export let onBack;
  export let onSubmit;

  let website = '';
  let prompt = '';
  let plan = '';

  function handleSubmit() {
    onSubmit({ website, prompt, plan });
  }
</script>

<div class="start-form">
  <button class="back-btn" on:click={onBack}>Back</button>
  <h2>Start Task: {taskName}</h2>
  <label>Website <input bind:value={website} placeholder="Website description..." /></label>
  <label>Prompt <textarea bind:value={prompt} placeholder="Task prompt..." rows="3"></textarea></label>
  <label>Plan <textarea bind:value={plan} placeholder="Execution plan..." rows="3"></textarea></label>
  <button class="btn-primary" on:click={handleSubmit}>Start Task</button>
</div>

<style>
  .start-form { max-width: 500px; margin: 40px auto; padding: 20px; }
  .start-form label { display: block; margin-bottom: 12px; }
  .start-form input, .start-form textarea { width: 100%; padding: 8px; margin-top: 4px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
  .btn-primary { padding: 10px 24px; background: #4CAF50; color: white; border: none; border-radius: 4px; cursor: pointer; }
  .back-btn { padding: 6px 14px; background: #eee; border: 1px solid #ccc; border-radius: 4px; cursor: pointer; margin-bottom: 10px; }
</style>
