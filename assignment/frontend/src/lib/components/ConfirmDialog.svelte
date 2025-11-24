<script lang="ts">
  export let open = false;
  export let title = 'Confirm';
  export let message = 'Are you sure?';
  export let onConfirm: () => void;
  export let onCancel: () => void;

  const handleBackgroundClick = (event: MouseEvent) => {
    if ((event.target as HTMLElement).id === 'dialog-bg') {
      onCancel();
    }
  };

  const handleKeyDown = (event: KeyboardEvent) => {
    if (event.key === 'Escape') {
      onCancel();
    }
  };
</script>

{#if open}
  <div
    id="dialog-bg"
    role="button"
    tabindex="0"
    class="fixed inset-0 z-40 flex items-center justify-center bg-black/60"
    on:click={handleBackgroundClick}
    on:keydown={handleKeyDown}
  >
    <div class="w-full max-w-sm rounded-xl bg-slate-900 p-6 shadow-xl">
      <h2 class="mb-2 text-lg font-semibold text-slate-50">{title}</h2>
      <p class="mb-4 text-sm text-slate-300">{message}</p>
      <div class="flex justify-end gap-2">
        <button
          type="button"
          class="rounded-md border border-slate-600 px-3 py-1.5 text-sm text-slate-200 hover:bg-slate-800"
          on:click={onCancel}
        >
          Cancel
        </button>
        <button
          type="button"
          class="rounded-md bg-red-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-red-700"
          on:click={onConfirm}
        >
          Delete
        </button>
      </div>
    </div>
  </div>
{/if}
