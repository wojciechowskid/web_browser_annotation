"""API tests covering the full task lifecycle and edge cases."""
import pytest

from backend.services.annotations import _compute_scroll_position


# --- Pure function tests ---


@pytest.mark.parametrize("current,direction,expected", [
    (0, "scroll_down", 450),
    (450, "scroll_down", 900),
    (450, "scroll_up", 0),
    (0, "scroll_up", 0),
])
def test_compute_scroll_position(current, direction, expected):
    assert _compute_scroll_position(current, 900, 1800, direction) == expected


def test_compute_scroll_position_clamps_to_max():
    assert _compute_scroll_position(800, 900, 1000, "scroll_down") == 100


def test_compute_scroll_position_none_height():
    assert _compute_scroll_position(0, 900, None, "scroll_down") == 0


# --- API integration tests ---


@pytest.mark.asyncio
async def test_task_lifecycle(client):
    """Create -> start -> add annotations -> complete a task."""
    # Create
    r = await client.post("/api/tasks", json={"name": "Test Task"})
    assert r.status_code == 200
    task_id = r.json()["id"]

    # List
    r = await client.get("/api/tasks")
    assert any(t["id"] == task_id for t in r.json())

    # Get detail
    r = await client.get(f"/api/tasks/{task_id}")
    assert r.json()["status"] == "new"
    assert r.json()["annotations"] == []

    # Start
    r = await client.post(f"/api/tasks/{task_id}/start", json={
        "website": "example.com", "prompt": "Buy shoes", "plan": "Click buy"
    })
    assert r.status_code == 200

    # Cannot start again
    r = await client.post(f"/api/tasks/{task_id}/start", json={
        "website": "x", "prompt": "x", "plan": "x"
    })
    assert r.status_code == 400

    # Add click annotation
    r = await client.post(f"/api/tasks/{task_id}/annotations", json={
        "action_type": "click", "x": 100, "y": 200, "width": 50, "height": 30,
        "color": "#ff0000", "explanation": "Click the button"
    })
    assert r.status_code == 200
    assert r.json()["step_number"] == 1

    # Add scroll annotation
    r = await client.post(f"/api/tasks/{task_id}/annotations", json={
        "action_type": "scroll_down", "explanation": "Scroll to see more"
    })
    assert r.json()["step_number"] == 2

    # Verify annotations saved (scroll_position stays 0 — no screenshot_height)
    r = await client.get(f"/api/tasks/{task_id}")
    assert len(r.json()["annotations"]) == 2

    # Complete
    r = await client.post(f"/api/tasks/{task_id}/complete")
    assert r.status_code == 200

    # Cannot delete completed task
    r = await client.delete(f"/api/tasks/{task_id}")
    assert r.status_code == 400

    # Cannot complete again
    r = await client.post(f"/api/tasks/{task_id}/complete")
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_delete_task(client):
    r = await client.post("/api/tasks", json={"name": "To Delete"})
    task_id = r.json()["id"]

    r = await client.delete(f"/api/tasks/{task_id}")
    assert r.status_code == 200

    r = await client.get(f"/api/tasks/{task_id}")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_404_for_missing_task(client):
    r = await client.get("/api/tasks/nonexistent")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_annotation_requires_in_progress(client):
    r = await client.post("/api/tasks", json={"name": "New Task"})
    task_id = r.json()["id"]

    r = await client.post(f"/api/tasks/{task_id}/annotations", json={
        "action_type": "click", "x": 0, "y": 0, "width": 10, "height": 10,
        "color": "#000", "explanation": "test"
    })
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_screenshot_status(client):
    r = await client.post("/api/tasks", json={"name": "SS Task"})
    task_id = r.json()["id"]

    r = await client.get(f"/api/tasks/{task_id}/screenshot/status")
    assert r.json()["status"] == "none"
