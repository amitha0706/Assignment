<script lang="ts">
  import { onMount } from 'svelte';
  import FileUpload from '$components/FileUpload.svelte';
  import FileList from '$components/FileList.svelte';
  import ConfirmDialog from '$components/ConfirmDialog.svelte';
  import { deleteFile, downloadFile, listFiles, renameFile, uploadFile, type FileItem } from '$lib/api';

  let files: FileItem[] = [];
  let confirmOpen = false;
  let fileToDelete: string | null = null;

  const refresh = async () => {
    files = await listFiles();
  };

  const handleUpload = async (event: CustomEvent<{ file: File }>) => {
    const { file } = event.detail;
    const uploaded = await uploadFile(file);
    files = [uploaded, ...files];
  };

  const handleRename = async (id: string, name: string) => {
    const updated = await renameFile(id, name);
    files = files.map((f) => (f.id === id ? updated : f));
  };

  const askDelete = (id: string) => {
    fileToDelete = id;
    confirmOpen = true;
  };

  const confirmDelete = async () => {
    if (!fileToDelete) return;
    await deleteFile(fileToDelete);
    files = files.filter((f) => f.id !== fileToDelete);
    fileToDelete = null;
    confirmOpen = false;
  };

  const cancelDelete = () => {
    confirmOpen = false;
    fileToDelete = null;
  };

  const handleDownload = async (id: string) => {
    await downloadFile(id);
  };

  onMount(() => {
    refresh();
  });
</script>

<main class="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 px-4 py-6 text-slate-50">
  <div class="mx-auto flex max-w-5xl flex-col gap-6">
    <header class="flex flex-col gap-2 border-b border-slate-800 pb-4 sm:flex-row sm:items-baseline sm:justify-between">
      <div>
        <h1 class="text-2xl font-semibold tracking-tight text-slate-50 sm:text-3xl">Personal Drive</h1>
        <p class="mt-1 text-xs text-slate-400 sm:text-sm">
          Upload, manage, and download your files in a clean, responsive UI.
        </p>
      </div>
      <button
        type="button"
        class="mt-2 self-start rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-300 hover:border-sky-500 hover:text-sky-300 sm:mt-0"
        on:click={refresh}
      >
        Refresh
      </button>
    </header>

    <section class="grid gap-5 md:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
      <div class="space-y-4">
        <h2 class="text-sm font-semibold uppercase tracking-wide text-slate-300">Upload</h2>
        <FileUpload on:upload={handleUpload} />
      </div>

      <div class="space-y-4">
        <div class="flex items-center justify-between">
          <h2 class="text-sm font-semibold uppercase tracking-wide text-slate-300">Your files</h2>
          <span class="text-xs text-slate-500">{files.length} items</span>
        </div>
        <FileList
          {files}
          onRename={handleRename}
          onDelete={askDelete}
          onDownload={handleDownload}
        />
      </div>
    </section>
  </div>

  <ConfirmDialog
    bind:open={confirmOpen}
    title="Delete file?"
    message="This action cannot be undone. The file will be permanently removed."
    onConfirm={confirmDelete}
    onCancel={cancelDelete}
  />
</main>
