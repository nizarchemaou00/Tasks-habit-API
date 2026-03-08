import pytest
from datetime import date, timedelta


def _create_task(client, headers, **overrides):
    payload = {"title": "Test Task", **overrides}
    return client.post("/tasks/", json=payload, headers=headers)


class TestCreateTask:
    def test_create_success(self, client, auth_headers):
        resp = _create_task(client, auth_headers, description="A test task", category="work")
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == "Test Task"
        assert data["status"] == "todo"
        assert data["priority"] == "medium"
        assert data["category"] == "work"

    def test_create_with_due_date(self, client, auth_headers):
        due = (date.today() + timedelta(days=7)).isoformat()
        resp = _create_task(client, auth_headers, due_date=due)
        assert resp.status_code == 201
        assert resp.json()["due_date"] == due

    def test_create_unauthenticated(self, client):
        resp = client.post("/tasks/", json={"title": "No auth"})
        assert resp.status_code == 401

    def test_create_empty_title(self, client, auth_headers):
        resp = _create_task(client, auth_headers, title="")
        assert resp.status_code == 422


class TestListTasks:
    def test_list_empty(self, client, auth_headers):
        resp = client.get("/tasks/", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["tasks"] == []
        assert data["total"] == 0

    def test_list_with_tasks(self, client, auth_headers):
        for i in range(3):
            _create_task(client, auth_headers, title=f"Task {i}")
        resp = client.get("/tasks/", headers=auth_headers)
        assert resp.json()["total"] == 3

    def test_filter_by_status(self, client, auth_headers):
        resp1 = _create_task(client, auth_headers, title="Task A")
        task_id = resp1.json()["id"]
        client.patch(f"/tasks/{task_id}/complete", headers=auth_headers)
        _create_task(client, auth_headers, title="Task B")

        resp = client.get("/tasks/?status=done", headers=auth_headers)
        assert resp.json()["total"] == 1
        assert resp.json()["tasks"][0]["title"] == "Task A"

    def test_filter_by_category(self, client, auth_headers):
        _create_task(client, auth_headers, title="Work", category="work")
        _create_task(client, auth_headers, title="Personal", category="personal")
        resp = client.get("/tasks/?category=work", headers=auth_headers)
        assert resp.json()["total"] == 1

    def test_filter_by_priority(self, client, auth_headers):
        _create_task(client, auth_headers, title="Urgent", priority="high")
        _create_task(client, auth_headers, title="Low", priority="low")
        resp = client.get("/tasks/?priority=high", headers=auth_headers)
        assert resp.json()["total"] == 1

    def test_search(self, client, auth_headers):
        _create_task(client, auth_headers, title="Buy groceries")
        _create_task(client, auth_headers, title="Read book")
        resp = client.get("/tasks/?search=groceries", headers=auth_headers)
        assert resp.json()["total"] == 1

    def test_pagination(self, client, auth_headers):
        for i in range(15):
            _create_task(client, auth_headers, title=f"Task {i}")
        resp = client.get("/tasks/?page=1&per_page=10", headers=auth_headers)
        data = resp.json()
        assert len(data["tasks"]) == 10
        assert data["total"] == 15
        assert data["pages"] == 2

    def test_isolation_between_users(self, client, auth_headers, second_auth_headers):
        _create_task(client, auth_headers, title="User1 Task")
        _create_task(client, second_auth_headers, title="User2 Task")

        resp1 = client.get("/tasks/", headers=auth_headers)
        assert resp1.json()["total"] == 1
        assert resp1.json()["tasks"][0]["title"] == "User1 Task"

        resp2 = client.get("/tasks/", headers=second_auth_headers)
        assert resp2.json()["total"] == 1
        assert resp2.json()["tasks"][0]["title"] == "User2 Task"


class TestGetTask:
    def test_get_success(self, client, auth_headers):
        task_id = _create_task(client, auth_headers).json()["id"]
        resp = client.get(f"/tasks/{task_id}", headers=auth_headers)
        assert resp.status_code == 200

    def test_get_not_found(self, client, auth_headers):
        resp = client.get("/tasks/9999", headers=auth_headers)
        assert resp.status_code == 404

    def test_get_other_users_task(self, client, auth_headers, second_auth_headers):
        task_id = _create_task(client, auth_headers).json()["id"]
        resp = client.get(f"/tasks/{task_id}", headers=second_auth_headers)
        assert resp.status_code == 404


class TestUpdateTask:
    def test_update_title(self, client, auth_headers):
        task_id = _create_task(client, auth_headers).json()["id"]
        resp = client.put(f"/tasks/{task_id}", json={"title": "Updated"}, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["title"] == "Updated"

    def test_mark_done_via_update(self, client, auth_headers):
        task_id = _create_task(client, auth_headers).json()["id"]
        resp = client.put(f"/tasks/{task_id}", json={"status": "done"}, headers=auth_headers)
        assert resp.json()["status"] == "done"
        assert resp.json()["completed_at"] is not None

    def test_reopen_task(self, client, auth_headers):
        task_id = _create_task(client, auth_headers).json()["id"]
        client.patch(f"/tasks/{task_id}/complete", headers=auth_headers)
        resp = client.put(f"/tasks/{task_id}", json={"status": "todo"}, headers=auth_headers)
        assert resp.json()["status"] == "todo"
        assert resp.json()["completed_at"] is None

    def test_update_nonexistent(self, client, auth_headers):
        resp = client.put("/tasks/9999", json={"title": "X"}, headers=auth_headers)
        assert resp.status_code == 404


class TestCompleteTask:
    def test_complete_success(self, client, auth_headers):
        task_id = _create_task(client, auth_headers).json()["id"]
        resp = client.patch(f"/tasks/{task_id}/complete", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["status"] == "done"
        assert resp.json()["completed_at"] is not None

    def test_complete_not_found(self, client, auth_headers):
        resp = client.patch("/tasks/9999/complete", headers=auth_headers)
        assert resp.status_code == 404


class TestDeleteTask:
    def test_delete_success(self, client, auth_headers):
        task_id = _create_task(client, auth_headers).json()["id"]
        resp = client.delete(f"/tasks/{task_id}", headers=auth_headers)
        assert resp.status_code == 204
        assert client.get(f"/tasks/{task_id}", headers=auth_headers).status_code == 404

    def test_delete_not_found(self, client, auth_headers):
        resp = client.delete("/tasks/9999", headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_other_users_task(self, client, auth_headers, second_auth_headers):
        task_id = _create_task(client, auth_headers).json()["id"]
        resp = client.delete(f"/tasks/{task_id}", headers=second_auth_headers)
        assert resp.status_code == 404
