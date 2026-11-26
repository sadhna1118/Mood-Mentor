"""Contextual recommendations, 1-click feedback, and preference adaptation tests."""
import uuid
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_standalone_recommend_endpoint(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    payload = {
        "emotion_probabilities": {"joy": 0.8, "love": 0.15, "fear": 0.05},
        "primary_emotions": ["joy"],
    }
    response = await client.post(
        "/api/v1/recommend",
        headers=headers,
        json=payload,
    )
    assert response.status_code == 200
    recs = response.json()
    assert len(recs) == 3
    for r in recs:
        assert "title" in r
        assert "category" in r
        assert "description" in r
        assert "rationale" in r


@pytest.mark.asyncio
async def test_submit_recommendation_feedback(client: AsyncClient, registered_user):
    headers = registered_user["headers"]

    # 1. Run analysis to create recommendations
    res = await client.post(
        "/api/v1/analyze",
        headers=headers,
        json={"text": "Relaxed and happy morning.", "store_history": True},
    )
    assert res.status_code == 200
    recs = res.json()["recommendations"]
    target_rec = recs[0]
    rec_id = target_rec["id"]
    assert rec_id is not None

    # 2. Submit 'accepted' feedback
    fb_res = await client.post(
        f"/api/v1/recommendations/{rec_id}/feedback",
        headers=headers,
        json={"status": "accepted", "feedback_note": "Felt very calming"},
    )
    assert fb_res.status_code == 200
    fb_data = fb_res.json()
    assert fb_data["status"] == "accepted"
    assert fb_data["feedback_note"] == "Felt very calming"


@pytest.mark.asyncio
async def test_recommendation_feedback_idor_defense(client: AsyncClient, registered_user, second_user):
    # User 1 creates recommendation
    res = await client.post(
        "/api/v1/analyze",
        headers=registered_user["headers"],
        json={"text": "User 1 private journal reflection.", "store_history": True},
    )
    user1_rec_id = res.json()["recommendations"][0]["id"]

    # User 2 attempts to submit feedback on User 1's recommendation
    tamper_res = await client.post(
        f"/api/v1/recommendations/{user1_rec_id}/feedback",
        headers=second_user["headers"],
        json={"status": "rejected", "feedback_note": "Tampering attempt"},
    )
    # Must return 404 cleanly (IDOR protection)
    assert tamper_res.status_code == 404
