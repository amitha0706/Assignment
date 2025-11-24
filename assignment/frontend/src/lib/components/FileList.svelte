<script lang="ts">
  import type { FileItem } from '$lib/api';
  import { formatSize } from '$lib/api';

  export let files: FileItem[] = [];
  export let onRename: (id: string, name: string) => Promise<void>;
  export let onDelete: (id: string) => Promise<void>;
  export let onDownload: (id: string) => Promise<void>;

  let editingId: string | null = null;
  let editName = '';

  const startEdit = (file: FileItem) => {
    editingId = file.id;
    editName = file.filename;
  };

  const commitEdit = async () => {
    if (!editingId) return;
    const id = editingId;
    const name = editName.trim();
    if (!name) return;
    await onRename(id, name);
    editingId = null;
  };

  const onKeyDown = async (event: KeyboardEvent) => {
    if (event.key === 'Enter') {
      await commitEdit();
    } else if (event.key === 'Escape') {
      editingId = null;
    }
  };
</script>

<div class="overflow-hidden rounded-2xl border border-slate-700 bg-slate-900/80">
  <table class="min-w-full text-left text-sm">
    <thead class="bg-slate-800/80 text-xs uppercase text-slate-400">
      <tr>
        <th class="px-4 py-3">Name</th>
        <th class="px-4 py-3">Size</th>
        <th class="hidden px-4 py-3 md:table-cell">Type</th>
        <th class="hidden px-4 py-3 md:table-cell">Uploaded</th>
        <th class="px-4 py-3 text-right">Actions</th>
      </tr>
    </thead>
    <tbody>
      {#if files.length === 0}
        <tr>
          <td colspan="5" class="px-4 py-6 text-center text-xs text-slate-400">
            No files uploaded yet.
          </td>
        </tr>
      {:else}
        {#each files as file}
          <tr class="border-t border-slate-800/60 hover:bg-slate-800/40">
            <td class="px-4 py-3 align-middle">
              {#if editingId === file.id}
                <input
                  class="w-full rounded-md border border-slate-600 bg-slate-900 px-2 py-1 text-sm text-slate-50 focus:border-sky-500 focus:outline-none"
                  bind:value={editName}
                  on:keydown={onKeyDown}
                  on:blur={commitEdit}
                />
              {:else}
                <button
                  class="max-w-xs truncate text-left text-sm font-medium text-sky-300 hover:text-sky-200 md:max-w-sm"
                  type="button"
                  on:click={() => startEdit(file)}
                  title="Click to rename"
                >
                  {file.filename}
                </button>
              {/if}
            </td>
            <td class="px-4 py-3 align-middle text-xs text-slate-300">{formatSize(file.size)}</td>
            <td class="hidden px-4 py-3 align-middle text-xs text-slate-400 md:table-cell">{file.file_type}</td>
            <td class="hidden px-4 py-3 align-middle text-xs text-slate-400 md:table-cell">
              {new Date(file.upload_date).toLocaleString()}
            </td>
            <td class="px-4 py-3 align-middle text-right">
              <div class="flex items-center justify-end gap-2">
                <button
                  type="button"
                  class="rounded-full border border-sky-500 px-3 py-1 text-xs font-medium text-sky-300 hover:bg-sky-600/20"
                  on:click={() => onDownload(file.id)}
                >
                  Download
                </button>
                <button
                  type="button"
                  class="rounded-full border border-red-500 px-3 py-1 text-xs font-medium text-red-300 hover:bg-red-600/20"
                  on:click={() => onDelete(file.id)}
                >
                  Delete
                </button>
              </div>
            </td>
          </tr>
        {/each}
      {/if}
    </tbody>
  </table>
</div>
