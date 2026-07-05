"""Integration tests — real HTTP calls through the FastAPI app.

Uses FAKE_VISION=1 (set in conftest) so /scan never touches the Groq API:
every scan deterministically returns the Test Mart fixture (total 200.0).
"""

import pytest


def register(client, email="user@example.com", password="password123"):
    return client.post("/auth/register", json={"email": email, "password": password})


def headers_for(client, email):
    res = register(client, email=email)
    return {"Authorization": f"Bearer {res.json()['token']}"}


# ── Auth endpoints ───────────────────────────────────────────────

class TestAuthEndpoints:
    def test_register_returns_token(self, client):
        res = register(client)
        assert res.status_code == 201
        body = res.json()
        assert body["token"] and body["email"] == "user@example.com"

    def test_duplicate_email_conflict(self, client):
        register(client)
        assert register(client).status_code == 409

    def test_login_success(self, client):
        register(client)
        res = client.post("/auth/login", json={"email": "user@example.com", "password": "password123"})
        assert res.status_code == 200

    def test_login_wrong_password(self, client):
        register(client)
        res = client.post("/auth/login", json={"email": "user@example.com", "password": "wrong-pass"})
        assert res.status_code == 401

    @pytest.mark.parametrize("email,password", [
        ("not-an-email", "password123"),   # invalid email
        ("ok@example.com", "short"),       # password too short
    ])
    def test_register_validation(self, client, email, password):
        res = client.post("/auth/register", json={"email": email, "password": password})
        assert res.status_code == 400


# ── Access control ───────────────────────────────────────────────

class TestProtection:
    @pytest.mark.parametrize("method,path", [
        ("get", "/expenses"),
        ("get", "/summary"),
        ("get", "/analytics"),
        ("post", "/insights"),
        ("delete", "/expenses/1"),
    ])
    def test_endpoints_require_auth(self, client, method, path):
        assert getattr(client, method)(path).status_code == 401

    def test_health_is_public(self, client):
        assert client.get("/health").status_code == 200


# ── Scan → store → retrieve flow ─────────────────────────────────

class TestScanFlow:
    def test_scan_saves_expense_with_image(self, client, auth_headers, receipt_file):
        res = client.post("/scan", files={"file": receipt_file}, headers=auth_headers)
        assert res.status_code == 200
        body = res.json()
        assert body["merchant"] == "Test Mart"     # fake-vision fixture
        assert body["total"] == 200.0
        assert body["has_image"] is True

    def test_scan_rejects_non_image(self, client, auth_headers):
        res = client.post(
            "/scan",
            files={"file": ("notes.txt", b"hello", "text/plain")},
            headers=auth_headers,
        )
        assert res.status_code == 400

    def test_image_retrievable_by_owner(self, client, auth_headers, receipt_file):
        exp = client.post("/scan", files={"file": receipt_file}, headers=auth_headers).json()
        res = client.get(f"/expenses/{exp['id']}/image", headers=auth_headers)
        assert res.status_code == 200
        assert res.headers["content-type"] == "image/jpeg"

    def test_delete_removes_expense_and_image(self, client, auth_headers, receipt_file):
        exp = client.post("/scan", files={"file": receipt_file}, headers=auth_headers).json()
        assert client.delete(f"/expenses/{exp['id']}", headers=auth_headers).status_code == 200
        assert client.get("/expenses", headers=auth_headers).json() == []
        assert client.get(f"/expenses/{exp['id']}/image", headers=auth_headers).status_code == 404


# ── User isolation (the security-critical behavior) ─────────────

class TestUserIsolation:
    def test_users_cannot_see_each_others_data(self, client, receipt_file):
        ha = headers_for(client, "alice@example.com")
        hb = headers_for(client, "bob@example.com")

        exp = client.post("/scan", files={"file": receipt_file}, headers=ha).json()

        assert len(client.get("/expenses", headers=ha).json()) == 1
        assert client.get("/expenses", headers=hb).json() == []
        assert client.get(f"/expenses/{exp['id']}/image", headers=hb).status_code == 404
        assert client.delete(f"/expenses/{exp['id']}", headers=hb).status_code == 404


# ── Analytics math ───────────────────────────────────────────────

class TestAnalytics:
    def test_analytics_totals(self, client, auth_headers, receipt_file):
        for _ in range(3):  # three fake scans at 200.0 each
            client.post("/scan", files={"file": receipt_file}, headers=auth_headers)

        snap = client.get("/analytics", headers=auth_headers).json()
        assert snap["overview"]["receipts"] == 3
        assert snap["overview"]["total_spend"] == pytest.approx(600.0)
        assert snap["overview"]["avg_receipt"] == pytest.approx(200.0)

        cats = {c["category"]: c for c in snap["categories"]}
        assert cats["Shopping"]["count"] == 3

    def test_insights_guard_with_little_data(self, client, auth_headers, receipt_file):
        # Fewer than 2 receipts -> friendly message, no LLM call.
        client.post("/scan", files={"file": receipt_file}, headers=auth_headers)
        res = client.post("/insights", headers=auth_headers)
        assert res.status_code == 200
        assert res.json()["generated"] is False
