# File Storage Stack (SvelteKit + FastAPI)

End-to-end file upload/list/rename/delete/download application with SvelteKit + Tailwind frontend, FastAPI backend, MongoDB metadata, and local/MinIO storage. Fully dockerized with hot reload for development.

## Features

- SvelteKit + TailwindCSS frontend (TypeScript)
- Drag-and-drop + button-based file upload
- Upload status messages (Uploading / Success / Error)
- List of uploaded files with name, size, type, date
- Inline rename, delete (with confirmation), and download
- FastAPI backend (Python 3.11+)
- MongoDB for file metadata with index on `upload_date`
- Local storage by default with optional MinIO support
- Async services with clean architecture-style separation
- Docker Compose to run full stack in one command

## Project Structure

```text
project/
  data/                # volumes for Mongo + MinIO
  frontend/            # SvelteKit + Tailwind app
  backend/             # FastAPI app
  docker-compose.yml
  .env.example
  .gitignore
```

---

## 1. Prerequisites

- Docker Desktop (or compatible Docker + Compose)
- Git (optional but recommended)

For direct local (non-Docker) runs:
- Node.js 20+
- Python 3.11+

---

## 2. Initial Setup

1. Clone or copy this project.
2. Create an `.env` file in the project root based on `.env.example`:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

3. Adjust values in `.env` if needed (Mongo URI, storage mode, MinIO, etc.).

---

## 3. Running with Docker (Recommended)

From the project root:

```powershell
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API docs (Swagger): http://localhost:8000/docs
- MongoDB: localhost:27017
- MinIO console (if enabled): http://localhost:9001

Hot reload is enabled for both frontend and backend during development via mounted volumes.

To stop the stack:

```powershell
docker compose down
```

To remove volumes as well:

```powershell
docker compose down -v
```

---

## 4. Backend Details (FastAPI)

### 4.1. Tech Stack

- FastAPI (async Python web framework)
- Uvicorn (ASGI server)
- Motor / PyMongo for async MongoDB access
- Pydantic models for validation
- Local filesystem or MinIO for file data

### 4.2. Services and Architecture

Backend is organized as:

```text
backend/
  app/
    main.py
    config.py
    models.py
    schemas.py
    routers/
      files.py
    services/
      db_service.py
      storage_service.py
      file_service.py
  storage/              # local file storage (mounted in Docker)
  requirements.txt
  Dockerfile
```

- `config.py`: loads environment variables (Mongo, storage mode, MinIO, etc.).
- `db_service.py`: Mongo connection and collection access with index on `upload_date`.
- `storage_service.py`: abstract storage layer with local + optional MinIO implementations.
- `file_service.py`: business logic for upload/list/rename/delete/download.
- `routers/files.py`: REST API endpoints.
- `main.py`: FastAPI app setup, CORS, logging, and router registration.

### 4.3. API Endpoints

- `POST /files/upload` – Upload a file.
- `GET /files` – List files (sorted by newest first).
- `PUT /files/{id}/rename` – Rename a file.
- `DELETE /files/{id}` – Delete file and metadata.
- `GET /files/{id}/download` – Download file content.

Swagger UI is available at `http://localhost:8000/docs` once the backend container is running.

---

## 5. Frontend Details (SvelteKit + Tailwind)

### 5.1. Tech Stack

- SvelteKit (TypeScript)
- TailwindCSS
- Vite dev server

### 5.2. Structure

```text
frontend/
  src/
    lib/
      api.ts           # API helpers
      components/
        FileUpload.svelte
        FileList.svelte
        ConfirmDialog.svelte
    routes/
      +layout.svelte
      +page.svelte     # main file management UI
  static/
  svelte.config.js
  tailwind.config.cjs
  postcss.config.cjs
  tsconfig.json
  vite.config.ts
  package.json
  Dockerfile
```

### 5.3. UI Behavior

- Drag-and-drop area + "Choose Files" button.
- Shows status messages: Uploading / Success / Error.
- Displays table-like list of files with:
  - Name (inline editable on click).
  - Size (human-readable).
  - Type (MIME type).
  - Upload date (formatted).
  - Actions (Download, Rename, Delete).
- Delete uses a confirmation dialog component.
- Mobile responsive using Tailwind utility classes.

---

## 6. Running Locally Without Docker

### 6.1. Start MongoDB (and optionally MinIO)

You may run MongoDB via Docker only:

```powershell
docker run -d --name mongodb -p 27017:27017 -v "$PWD/data/mongo:/data/db" mongo:7
```

(Adjust path if needed.)

If you want MinIO locally:

```powershell
docker run -d --name minio `
  -e MINIO_ROOT_USER=admin `
  -e MINIO_ROOT_PASSWORD=password `
  -p 9000:9000 -p 9001:9001 `
  -v "$PWD/data/minio:/data" `
  minio/minio server /data --console-address ":9001"
```

### 6.2. Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Ensure your `.env` (root) or backend env variables are visible to the backend (you can also create a separate `.env` inside `backend` if preferred).

### 6.3. Frontend (SvelteKit)

```powershell
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

Open http://localhost:5173 in your browser.

---

## 7. Environment Variables

Root `.env` (see `.env.example` for full list):

```env
# Backend
MONGO_URI=mongodb://mongodb:27017
MONGO_DB_NAME=driveDB

STORAGE_MODE=local
LOCAL_STORAGE_PATH=storage/

# MinIO (optional)
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=admin
MINIO_SECRET_KEY=password
MINIO_BUCKET=files
USE_MINIO=false

# Frontend
PUBLIC_API_BASE_URL=http://localhost:8000
```

- Do not commit real secrets.
- In Docker, the backend and frontend use these env values via `env_file: .env`.
- `PUBLIC_API_BASE_URL` is exposed to SvelteKit as a public env var.

---

## 8. API Usage from Frontend

The frontend uses a centralized `src/lib/api.ts` module to call the backend:

- `uploadFile(file: File)` – calls `POST /files/upload`.
- `listFiles()` – calls `GET /files`.
- `renameFile(id: string, filename: string)` – calls `PUT /files/{id}/rename`.
- `deleteFile(id: string)` – calls `DELETE /files/{id}`.
- `downloadFile(id: string)` – calls `GET /files/{id}/download` and triggers browser download.

---

## 9. Development Tips

- Use the Swagger UI at `/docs` to test backend endpoints.
- Check container logs with `docker compose logs -f backend` or `frontend`.
- Confirm Mongo index on `upload_date` via Mongo shell or UI tool.

---

## 10. Next Steps / Customization

- Add authentication (JWT, OAuth) to secure file operations.
- Extend metadata (tags, owner, sharing permissions).
- Add pagination, sorting, and search in the frontend table.
- Integrate a proper design system or component library on top of Tailwind.

This README should serve as complete documentation to run and extend the project. Adjust ports and environment variables as needed for your environment.
