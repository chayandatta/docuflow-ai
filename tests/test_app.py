from fastapi.testclient import TestClient
from pathlib import Path
from main import app

client = TestClient(app)
TESTS_DIR = Path(__file__).parent


def test_health_check():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["message"] == "API backend is healthy"


def test_file_upload_and_query(tmp_path):
    # --- Step 1: create a sample text file ---
    file_path = TESTS_DIR / "invictus.txt"

    with open(file_path, "rb") as f:
        files = {"file": ("invictus.txt", f, "text/plain")}
        upload_resp = client.post("/api/upload", files=files)

    assert upload_resp.status_code == 200, upload_resp.text
    data = upload_resp.json()
    assert "File uploaded successfully" in data["message"]
    doc_id = data.get("id", 1) or 1

    query_payload = {
        "document_id": doc_id, 
        "question": "What is this document about?"
    }
    query_resp = client.post("/api/query", json=query_payload)
    
    assert query_resp.status_code in (200, 202)
    qdata = query_resp.json()

    if query_resp.status_code == 202:
        assert "pending" in qdata["status"]
    else:
        assert "answer" in qdata
