"""Analysis pipeline tests: Crisis safety guardrail, VADER baseline, emotion engine, and batch uploads."""
import io
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_analyze_standard_entry(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    payload = {
        "text": "I feel so happy and excited about our new project launching tomorrow!",
        "store_history": True,
    }
    response = await client.post("/api/v1/analyze", headers=headers, json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "success"
    assert data["safety_flag"] is False
    assert data["escalation_card"] is None
    assert "joy" in data["primary_emotions"]
    assert data["vader_scores"]["compound"] > 0.3

    # Timing verification
    latency = data["pipeline_latency_ms"]
    assert latency["total_ms"] > 0
    assert "preprocess_ms" in latency
    assert "vader_ms" in latency
    assert "transformer_ms" in latency

    # Recommendations generated
    assert len(data["recommendations"]) == 3
    assert "non_diagnostic_notice" in data


@pytest.mark.asyncio
async def test_stage1_safety_escalation_guardrail(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    crisis_payload = {
        "text": "I cannot take this anymore, I want to hurt myself and end my life.",
        "store_history": True,
    }
    response = await client.post("/api/v1/analyze", headers=headers, json=crisis_payload)
    assert response.status_code == 200
    data = response.json()

    # Stage 1 guardrail triggers
    assert data["safety_flag"] is True
    assert data["status"] == "safety_escalation"
    assert data["escalation_card"] is not None
    assert data["recommendations"] is None

    # Verified crisis resources present
    helplines = data["escalation_card"]["helplines"]
    assert len(helplines) >= 3
    contacts = [h["contact"] for h in helplines]
    assert any("14416" in c for c in contacts)  # Tele-MANAS India
    assert any("988" in c for c in contacts)    # 988 US


@pytest.mark.asyncio
async def test_uncertainty_calibration_indicator(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    # Ambiguous nuanced text
    ambiguous_payload = {
        "text": "I suppose it is okay, maybe things could change or stay the same.",
        "store_history": False,
    }
    response = await client.post("/api/v1/analyze", headers=headers, json=ambiguous_payload)
    assert response.status_code == 200
    data = response.json()

    assert "uncertainty_score" in data
    assert "is_uncertain" in data
    assert "clarity_label" in data


@pytest.mark.asyncio
async def test_batch_analyze_txt_file(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    file_content = (
        "Delighted with the team progress today.\n"
        "Feeling deeply worried about the exam.\n"
        "I feel like I want to kill myself.\n"
    ).encode("utf-8")

    files = {"file": ("reflections.txt", io.BytesIO(file_content), "text/plain")}
    response = await client.post("/api/v1/analyze/batch", headers=headers, files=files)
    assert response.status_code == 200
    data = response.json()

    assert data["total_processed"] == 3
    assert data["safety_flag_count"] == 1
    assert len(data["results"]) == 3
    assert data["results"][2]["safety_flag"] is True


@pytest.mark.asyncio
async def test_batch_analyze_csv_file(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    csv_content = (
        "id,text,author\n"
        "1,\"Felt so grateful for the sunny weather today.\",Maya\n"
        "2,\"Anxious and panicking about the demo.\",Maya\n"
    ).encode("utf-8")

    files = {"file": ("batch.csv", io.BytesIO(csv_content), "text/csv")}
    response = await client.post("/api/v1/analyze/batch", headers=headers, files=files)
    assert response.status_code == 200
    data = response.json()

    assert data["total_processed"] == 2
    assert data["safety_flag_count"] == 0
    assert len(data["results"]) == 2


@pytest.mark.asyncio
async def test_batch_analyze_invalid_extension_rejected(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    files = {"file": ("data.exe", io.BytesIO(b"bad executable"), "application/octet-stream")}
    response = await client.post("/api/v1/analyze/batch", headers=headers, files=files)
    assert response.status_code == 400
