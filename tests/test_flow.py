import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_activate_upload(client: AsyncClient):
    reg = await client.post(
        "/api/v1/devices/register",
        json={"fingerprint": "test-machine-abc-12345", "label": "dev-pc"},
    )
    assert reg.status_code == 200
    token = reg.json()["token"]
    headers = {"X-Device-Token": token}

    act = await client.post(
        "/api/v1/licenses/activate",
        headers=headers,
        json={"license_key": "DEMO-KEY-001"},
    )
    assert act.status_code == 200
    assert act.json()["active"] is True

    # minimal fake png header bytes — worker won't run in test
    png = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
        b"\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    up = await client.post(
        "/api/v1/frames",
        headers=headers,
        files={"file": ("frame.png", png, "image/png")},
    )
    assert up.status_code == 202
    job_id = up.json()["id"]

    job = await client.get(f"/api/v1/frames/{job_id}", headers=headers)
    assert job.status_code == 200
    assert job.json()["status"] == "queued"


@pytest.mark.asyncio
async def test_metrics(client: AsyncClient):
    r = await client.get("/api/v1/metrics")
    assert r.status_code == 200
    assert "jobs_total" in r.json()
