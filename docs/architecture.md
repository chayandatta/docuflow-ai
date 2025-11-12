# Schema

### `uploaded_documents`
| Column | Type | Description |
|---------|------|-------------|
| id | INTEGER | PK |
| filename | VARCHAR | Original file name |
| content_type | VARCHAR | MIME type |
| size_bytes | FLOAT | File size |
| file_path | VARCHAR | Path to file |
| num_chunks | INTEGER | Number of text chunks |
| processing_status | VARCHAR | pending/processing/ready |
| created_at | DATETIME | Upload timestamp |
| updated_at | DATETIME | Update timestamp |

### `document_chunks`
| Column | Type | Description |
|---------|------|-------------|
| id | INTEGER | PK |
| document_id | INTEGER | FK to uploaded_documents |
| chunk_index | INTEGER | Order |
| text | TEXT | Chunk text |
| embedding | BLOB | Embedding vector |
| created_at | DATETIME | Creation Timestamp |
| updated_at | DATETIME | Update timestamp |

---
---

### Tools used:

| Tools | Purpose |
|------------|----------|
| **FastAPI** | Backend |
| **uvicorn** | ASGI web server implementation for Python |
| **SQLite** | database |
| **aiosqlite** | for async friendly I/O for db |
| **FAISS** | Vector similarity search index |
| **Sentence Transformers** | Local embedding model |
| **aiofiles** | Asynchronous file writing |
| **PyPDF2** | for Pdf management |
| **python-docx** | for word doc management |
| **nltk** | for splitting txt into logical chunks (sentences) |
| **dotenv** | Configuration management |
| **greenlet** | required for aiosqlite |
| **black** | python linter & formatter |
