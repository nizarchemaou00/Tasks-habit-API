from datetime import date, timedelta


def _create_habit(client, headers, **overrides):
    payload = {"name": "Exercise", **overrides}
    return client.post("/habits/", json=payload, headers=headers)


class TestCreateHabit:
    def test_create_success(self, client, auth_headers):
        resp = _create_habit(client, auth_headers, description="30min daily", category="health")
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Exercise"
        assert data["frequency"] == "daily"
        assert data["is_active"] is True
        assert data["current_streak"] == 0

    def test_create_unauthenticated(self, client):
        resp = client.post("/habits/", json={"name": "Read"})
        assert resp.status_code == 401


class TestListHabits:
    def test_list_empty(self, client, auth_headers):
        resp = client.get("/habits/", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_filter_by_frequency(self, client, auth_headers):
        _create_habit(client, auth_headers, name="Daily", frequency="daily")
        _create_habit(client, auth_headers, name="Weekly", frequency="weekly")
        resp = client.get("/habits/?frequency=daily", headers=auth_headers)
        assert resp.json()["total"] == 1

    def test_filter_by_category(self, client, auth_headers):
        _create_habit(client, auth_headers, name="Run", category="fitness")
        _create_habit(client, auth_headers, name="Read", category="learning")
        resp = client.get("/habits/?category=fitness", headers=auth_headers)
        assert resp.json()["total"] == 1

    def test_filter_active(self, client, auth_headers):
        resp = _create_habit(client, auth_headers, name="Old Habit")
        habit_id = resp.json()["id"]
        client.put(f"/habits/{habit_id}", json={"is_active": False}, headers=auth_headers)
        _create_habit(client, auth_headers, name="Active Habit")

        resp = client.get("/habits/?is_active=true", headers=auth_headers)
        assert resp.json()["total"] == 1
        assert resp.json()["habits"][0]["name"] == "Active Habit"

    def test_search(self, client, auth_headers):
        _create_habit(client, auth_headers, name="Meditation")
        _create_habit(client, auth_headers, name="Running")
        resp = client.get("/habits/?search=meditat", headers=auth_headers)
        assert resp.json()["total"] == 1

    def test_pagination(self, client, auth_headers):
        for i in range(15):
            _create_habit(client, auth_headers, name=f"Habit {i}")
        resp = client.get("/habits/?page=1&per_page=10", headers=auth_headers)
        data = resp.json()
        assert len(data["habits"]) == 10
        assert data["total"] == 15
        assert data["pages"] == 2

    def test_isolation_between_users(self, client, auth_headers, second_auth_headers):
        _create_habit(client, auth_headers, name="User1 Habit")
        _create_habit(client, second_auth_headers, name="User2 Habit")

        resp = client.get("/habits/", headers=auth_headers)
        assert resp.json()["total"] == 1
        assert resp.json()["habits"][0]["name"] == "User1 Habit"


class TestGetHabit:
    def test_get_success(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        resp = client.get(f"/habits/{habit_id}", headers=auth_headers)
        assert resp.status_code == 200

    def test_get_not_found(self, client, auth_headers):
        resp = client.get("/habits/9999", headers=auth_headers)
        assert resp.status_code == 404

    def test_get_other_users_habit(self, client, auth_headers, second_auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        resp = client.get(f"/habits/{habit_id}", headers=second_auth_headers)
        assert resp.status_code == 404


class TestUpdateHabit:
    def test_update_name(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        resp = client.put(f"/habits/{habit_id}", json={"name": "Yoga"}, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "Yoga"

    def test_deactivate(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        resp = client.put(f"/habits/{habit_id}", json={"is_active": False}, headers=auth_headers)
        assert resp.json()["is_active"] is False

    def test_update_nonexistent(self, client, auth_headers):
        resp = client.put("/habits/9999", json={"name": "X"}, headers=auth_headers)
        assert resp.status_code == 404


class TestDeleteHabit:
    def test_delete_success(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        resp = client.delete(f"/habits/{habit_id}", headers=auth_headers)
        assert resp.status_code == 204
        assert client.get(f"/habits/{habit_id}", headers=auth_headers).status_code == 404

    def test_delete_not_found(self, client, auth_headers):
        resp = client.delete("/habits/9999", headers=auth_headers)
        assert resp.status_code == 404


class TestHabitLogging:
    def test_log_completion(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        today = date.today().isoformat()
        resp = client.post(
            f"/habits/{habit_id}/log",
            json={"completed_date": today, "note": "Great session"},
            headers=auth_headers,
        )
        assert resp.status_code == 201
        assert resp.json()["completed_date"] == today
        assert resp.json()["note"] == "Great session"

    def test_log_same_day_adds_count(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        today = date.today().isoformat()
        client.post(f"/habits/{habit_id}/log", json={"completed_date": today}, headers=auth_headers)
        resp = client.post(f"/habits/{habit_id}/log", json={"completed_date": today, "count": 2}, headers=auth_headers)
        assert resp.json()["count"] == 3

    def test_log_nonexistent_habit(self, client, auth_headers):
        resp = client.post("/habits/9999/log", json={}, headers=auth_headers)
        assert resp.status_code == 404

    def test_get_logs(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        today = date.today()
        for i in range(3):
            d = (today - timedelta(days=i)).isoformat()
            client.post(f"/habits/{habit_id}/log", json={"completed_date": d}, headers=auth_headers)

        resp = client.get(f"/habits/{habit_id}/logs", headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.json()) == 3

    def test_get_logs_date_filter(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        today = date.today()
        for i in range(5):
            d = (today - timedelta(days=i)).isoformat()
            client.post(f"/habits/{habit_id}/log", json={"completed_date": d}, headers=auth_headers)

        start = (today - timedelta(days=2)).isoformat()
        resp = client.get(f"/habits/{habit_id}/logs?start_date={start}", headers=auth_headers)
        assert len(resp.json()) == 3

    def test_streak_calculation(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        today = date.today()
        for i in range(5):
            d = (today - timedelta(days=i)).isoformat()
            client.post(f"/habits/{habit_id}/log", json={"completed_date": d}, headers=auth_headers)

        resp = client.get(f"/habits/{habit_id}", headers=auth_headers)
        assert resp.json()["current_streak"] == 5

    def test_broken_streak(self, client, auth_headers):
        habit_id = _create_habit(client, auth_headers).json()["id"]
        today = date.today()
        client.post(
            f"/habits/{habit_id}/log",
            json={"completed_date": today.isoformat()},
            headers=auth_headers,
        )
        far_back = (today - timedelta(days=5)).isoformat()
        client.post(
            f"/habits/{habit_id}/log",
            json={"completed_date": far_back},
            headers=auth_headers,
        )

        resp = client.get(f"/habits/{habit_id}", headers=auth_headers)
        assert resp.json()["current_streak"] == 1


class TestRootEndpoint:
    def test_root(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "Task & Habit Tracker API" in resp.json()["message"]
