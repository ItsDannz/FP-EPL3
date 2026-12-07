import os
import re
import tempfile

import pytest

from flaskr import create_app
from flaskr.db import get_db
from flaskr.db import init_db

with open(os.path.join(os.path.dirname(__file__), "data.sql"), "rb") as f:
    _data_sql = f.read().decode("utf8")

_CSRF_RE = re.compile(rb'name="csrf_token"\s+value="([^"]+)"')


@pytest.fixture
def csrf_client():
    db_fd, db_path = tempfile.mkstemp()
    app = create_app(
        {"TESTING": True, "DATABASE": db_path, "WTF_CSRF_ENABLED": True}
    )

    with app.app_context():
        init_db()
        get_db().executescript(_data_sql)

    with app.test_client() as client:
        yield client

    os.close(db_fd)
    os.unlink(db_path)


def _extract_csrf_token(response_data):
    match = _CSRF_RE.search(response_data)
    assert match is not None, "csrf_token hidden input not found in HTML"
    return match.group(1).decode("utf-8")


@pytest.mark.parametrize(
    ("path", "data"),
    (
        ("/auth/register", {"username": "csrfuser", "password": "password123"}),
        ("/auth/login", {"username": "test", "password": "test"}),
        ("/auth/logout", {}),
        ("/create", {"title": "t", "body": "b"}),
        ("/1/update", {"title": "t", "body": "b"}),
        ("/1/delete", {}),
    ),
)
def test_post_without_csrf_token_rejected(csrf_client, path, data):
    response = csrf_client.post(path, data=data)
    assert response.status_code == 400


def test_forms_succeed_with_valid_csrf_token(csrf_client):
    # Register with valid token
    register_page = csrf_client.get("/auth/register")
    token = _extract_csrf_token(register_page.data)
    resp = csrf_client.post(
        "/auth/register",
        data={
            "csrf_token": token,
            "username": "csrfuser",
            "password": "password123",
        },
    )
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/auth/login"

    # Login with valid token
    login_page = csrf_client.get("/auth/login")
    token = _extract_csrf_token(login_page.data)
    resp = csrf_client.post(
        "/auth/login",
        data={"csrf_token": token, "username": "test", "password": "test"},
    )
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"

    # Create post with valid token
    create_page = csrf_client.get("/create")
    token = _extract_csrf_token(create_page.data)
    resp = csrf_client.post(
        "/create",
        data={"csrf_token": token, "title": "csrf post", "body": "hello"},
    )
    assert resp.status_code == 302

    # Update & delete post with valid token
    update_page = csrf_client.get("/1/update")
    token = _extract_csrf_token(update_page.data)
    resp = csrf_client.post(
        "/1/update",
        data={"csrf_token": token, "title": "updated", "body": "body"},
    )
    assert resp.status_code == 302

    resp = csrf_client.post("/1/delete", data={"csrf_token": token})
    assert resp.status_code == 302

    # Logout with valid token from navbar form
    index_page = csrf_client.get("/")
    token = _extract_csrf_token(index_page.data)
    resp = csrf_client.post("/auth/logout", data={"csrf_token": token})
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"
