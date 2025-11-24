import { PUBLIC_API_BASE_URL } from '$env/static/public';

export type FileItem = {
  id: string;
  filename: string;
  original_filename: string;
  size: number;
  file_type: string;
  upload_date: string;
  storage_path: string;
  download_url?: string | null;
};

const base = PUBLIC_API_BASE_URL ?? 'http://localhost:8000';

export async function uploadFile(file: File): Promise<FileItem> {
  const form = new FormData();
  form.append('file', file);

  const res = await fetch(`${base}/files/upload`, {
    method: 'POST',
    body: form
  });

  if (!res.ok) {
    throw new Error('Upload failed');
  }

  return (await res.json()) as FileItem;
}

export async function listFiles(): Promise<FileItem[]> {
  const res = await fetch(`${base}/files`);
  if (!res.ok) throw new Error('Failed to fetch files');
  const data = (await res.json()) as { files: FileItem[] };
  return data.files;
}

export async function renameFile(id: string, filename: string): Promise<FileItem> {
  const res = await fetch(`${base}/files/${id}/rename`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ filename })
  });
  if (!res.ok) throw new Error('Rename failed');
  return (await res.json()) as FileItem;
}

export async function deleteFile(id: string): Promise<void> {
  const res = await fetch(`${base}/files/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error('Delete failed');
}

export async function downloadFile(id: string): Promise<void> {
  const res = await fetch(`${base}/files/${id}/download`);
  if (!res.ok) throw new Error('Download failed');
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = '';
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

export function formatSize(bytes: number): string {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`;
}
