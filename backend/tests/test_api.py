from fastapi.testclient import TestClient

from citerag.api import app

client = TestClient(app)


def test_health():
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["chunks"] > 0


def test_ask_returns_answer_with_citations():
    body = client.post("/ask", json={"question": "How much does the Plus plan cost per month?"}).json()
    assert body["status"] == "answered"
    assert body["citations"]


def test_ask_validates_input():
    assert client.post("/ask", json={"question": ""}).status_code == 422


def test_documents_lists_the_corpus():
    docs = client.get("/documents").json()
    assert len(docs) == 6
