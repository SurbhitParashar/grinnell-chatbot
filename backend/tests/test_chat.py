from fastapi.testclient import TestClient

from app.main import app, retriever


def test_chat_returns_grounded_answer():
    retriever.build_index(
        [
            {
                "url": "https://college.edu/admissions",
                "title": "Admissions",
                "text": "Admissions deadline is January 15. Need transcripts and recommendations.",
            }
        ]
    )

    client = TestClient(app)
    response = client.post("/chat", json={"question": "When is the admissions deadline?"})

    assert response.status_code == 200
    data = response.json()
    assert data["grounded"] is True
    assert "January 15" in data["answer"]
    assert data["sources"][0]["url"] == "https://college.edu/admissions"
