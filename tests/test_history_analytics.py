"""History, analytics summary, performance metrics, and report export tests."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_history_retrieval_and_decryption(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    secret_text = "This is my private encrypted journal entry for test."

    await client.post(
        "/api/v1/analyze",
        headers=headers,
        json={"text": secret_text, "store_history": True},
    )

    response = await client.get("/api/v1/history", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_count"] >= 1
    items = data["items"]
    # Check that owner receives decrypted text
    assert items[0]["original_text"] == secret_text


@pytest.mark.asyncio
async def test_history_delete_single_entry(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    await client.post(
        "/api/v1/analyze",
        headers=headers,
        json={"text": "To be deleted soon.", "store_history": True},
    )
    hist = await client.get("/api/v1/history", headers=headers)
    item_id = hist.json()["items"][0]["id"]

    del_resp = await client.delete(f"/api/v1/history/{item_id}", headers=headers)
    assert del_resp.status_code == 200

    # Ensure deleted
    del_again = await client.delete(f"/api/v1/history/{item_id}", headers=headers)
    assert del_again.status_code == 404


@pytest.mark.asyncio
async def test_analytics_summary_kpis(client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    # Create entries
    await client.post(
        "/api/v1/analyze",
        headers=headers,
        json={"text": "Full of joy and contentment.", "store_history": True},
    )

    response = await client.get("/api/v1/analytics/summary", headers=headers)
    assert response.status_code == 200
    data = response.json()

    assert data["total_reflections"] >= 1
    assert "acceptance_rate_percent" in data
    assert "emotion_distribution" in data
    assert "timeline" in data


@pytest.mark.asyncio
async def test_performance_metrics_endpoint(client: AsyncClient):
    response = await client.get("/api/v1/metrics/performance")
    assert response.status_code == 200
    data = response.json()
    assert "p50_latency_ms" in data
    assert "p95_latency_ms" in data
    assert "p99_latency_ms" in data
    assert "target_met_p95_under_500ms" in data


@pytest.mark.asyncio
async def test_reports_generation_all_formats(client: AsyncClient, registered_user):
    headers = registered_user["headers"]

    for fmt in ["json", "csv", "markdown", "pdf"]:
        res = await client.post(
            "/api/v1/reports/generate",
            headers=headers,
            json={"report_type": fmt},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["report_type"] == fmt
        assert data["content"] != ""
        assert "summary_metrics" in data
