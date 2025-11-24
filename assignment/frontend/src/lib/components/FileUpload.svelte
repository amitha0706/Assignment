<script lang="ts">
  import { createEventDispatcher } from 'svelte';

  const dispatch = createEventDispatcher();

  let dragOver = false;
  let status: 'idle' | 'uploading' | 'success' | 'error' = 'idle';
  let message = '';

  const handleFiles = async (files: FileList | null) => {
    if (!files || files.length === 0) return;
    status = 'uploading';
    message = 'Uploading...';
    try {
      for (const file of Array.from(files)) {
        await dispatch('upload', { file });
      }
      status = 'success';
      message = 'Upload successful';
    } catch (err) {
      console.error(err);
      status = 'error';
      message = 'Upload failed';
    }
  };

  const onDrop = async (event: DragEvent) => {
    event.preventDefault();
    dragOver = false;
    await handleFiles(event.dataTransfer?.files ?? null);
  };

  const onDragOver = (event: DragEvent) => {
    event.preventDefault();
    dragOver = true;
  };

  const onDragLeave = (event: DragEvent) => {
    event.preventDefault();
    dragOver = false;
  };

  const onFileChange = async (event: Event) => {
    const input = event.target as HTMLInputElement;
    await handleFiles(input.files);
    input.value = '';
  };
</script>

<div class="space-y-3">
  <div
    role="region"
    class={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-6 text-center transition-colors ${dragOver ? 'border-sky-400 bg-sky-400/10' : 'border-slate-600 bg-slate-900/60 hover:border-sky-400 hover:bg-slate-900'}`}
    on:drop={onDrop}
    on:dragover={onDragOver}
    on:dragleave={onDragLeave}
  >
    <div class="mb-2 text-sm font-medium text-slate-100">Drag & drop files here</div>
    <div class="text-xs text-slate-400">or</div>
    <label class="mt-3 inline-flex cursor-pointer items-center rounded-full bg-sky-600 px-4 py-1.5 text-xs font-semibold text-white shadow hover:bg-sky-500">
      Choose files
      <input type="file" multiple class="hidden" on:change={onFileChange} />
    </label>
  </div>

  {#if status !== 'idle'}
    <p
      class={`text-xs ${status === 'uploading' ? 'text-sky-300' : status === 'success' ? 'text-emerald-400' : 'text-red-400'}`}
    >
      {message}
    </p>
  {/if}
</div>
