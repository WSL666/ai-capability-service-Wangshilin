import os

from fastapi.testclient import TestClient

from app.main import app

os.environ["USE_REAL_MODEL"] = "false"

client = TestClient(app)


def test_run_text_summary_success() -> None:
    response = client.post(
        "/v1/capabilities/run",
        json={
            "capability": "text_summary",
            "input": {"text": "This is a long text for summary.", "max_length": 12},
            "request_id": "req-1",
        },
    )
    body = response.json()
    assert response.status_code == 200
    assert body["ok"] is True
    assert body["meta"]["request_id"] == "req-1"
    assert body["meta"]["capability"] == "text_summary"
    assert body["data"]["result"].endswith("...")


def test_run_text_summary_invalid_input() -> None:
    response = client.post(
        "/v1/capabilities/run",
        json={"capability": "text_summary", "input": {"text": "", "max_length": 10}},
    )
    body = response.json()
    assert response.status_code == 400
    assert body["ok"] is False
    assert body["error"]["code"] == "INVALID_INPUT"


def test_run_unsupported_capability() -> None:
    response = client.post(
        "/v1/capabilities/run",
        json={"capability": "not_exists", "input": {"text": "hello"}},
    )
    body = response.json()
    assert response.status_code == 404
    assert body["ok"] is False
    assert body["error"]["code"] == "CAPABILITY_NOT_FOUND"


def test_word_count_english_by_whitespace() -> None:
    response = client.post(
        "/v1/capabilities/run",
        json={"capability": "word_count", "input": {"text": "count my words please"}},
    )
    body = response.json()
    assert response.status_code == 200
    assert body["ok"] is True
    assert body["data"]["result"]["word_count"] == 4
    assert body["data"]["result"]["count_mode"] == "en_whitespace"


def test_word_count_chinese_by_character() -> None:
    response = client.post(
        "/v1/capabilities/run",
        json={"capability": "word_count", "input": {"text": "华夏文明，源远流长。"}},
    )
    body = response.json()
    assert response.status_code == 200
    assert body["ok"] is True
    assert body["data"]["result"]["word_count"] == 8
    assert body["data"]["result"]["count_mode"] == "zh_char"
