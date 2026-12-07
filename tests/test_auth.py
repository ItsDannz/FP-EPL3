import pytest
from flask import Flask
from flask import g
from flask import session
from flask.sessions import SecureCookieSessionInterface

from flaskr.db import get_db


def test_register(client, app):
    # test that viewing the page renders without template errors
    assert client.get("/auth/register").status_code == 200

    # test that successful registration redirects to the login page
    response = client.post(
        "/auth/register", data={"username": "newuser", "password": "password123"}
    )
    assert response.headers["Location"] == "/auth/login"

    # test that the user was inserted into the database
    with app.app_context():
        assert (
            get_db()
            .execute("SELECT id, username FROM user WHERE username = 'newuser'")
            .fetchone()
            is not None
        )


@pytest.mark.parametrize(
    ("username", "password", "message"),
    (
        ("", "", b"Username is required."),
        ("   ", "password123", b"Username is required."),
        ("ab", "", b"Password is required."),
        ("ab", "password123", b"Username must be between 3 and 32 characters."),
        ("u" * 33, "password123", b"Username must be between 3 and 32 characters."),
        ("validuser", "short", b"Password must be between 8 and 128 characters."),
        ("validuser", "p" * 129, b"Password must be between 8 and 128 characters."),
        ("test", "password123", b"already registered"),
    ),
)
def test_register_validate_input(client, username, password, message):
    response = client.post(
        "/auth/register", data={"username": username, "password": password}
    )
    assert message in response.data


def test_login(client, auth):
    # test that viewing the page renders without template errors
    assert client.get("/auth/login").status_code == 200

    # test that successful login redirects to the index page
    response = auth.login()
    assert response.headers["Location"] == "/"

    # login request set the user_id in the session
    # check that the user is loaded from the session without exposing password hash
    with client:
        client.get("/")
        assert session["user_id"] == 1
        assert g.user["id"] == 1
        assert g.user["username"] == "test"
        assert "password" not in g.user.keys()


@pytest.mark.parametrize(
    ("username", "password"),
    (("nonexistent", "test"), ("test", "wrongpassword")),
)
def test_login_validate_input(auth, username, password):
    response = auth.login(username, password)
    assert b"Incorrect username or password." in response.data
    assert b"Incorrect username." not in response.data
    assert b"Incorrect password." not in response.data


@pytest.mark.parametrize(
    ("path", "data", "message"),
    (
        ("/auth/register", {}, b"Username is required."),
        ("/auth/register", {"username": "newuser"}, b"Password is required."),
        ("/auth/login", {}, b"Incorrect username or password."),
        ("/auth/login", {"username": "test"}, b"Incorrect username or password."),
    ),
)
def test_missing_form_fields_validate_instead_of_400(client, path, data, message):
    response = client.post(path, data=data)
    assert response.status_code == 200
    assert message in response.data


def test_forged_dev_session_cookie_rejected(client):
    dummy_app = Flask("dummy")
    dummy_app.secret_key = "dev"
    serializer = SecureCookieSessionInterface().get_signing_serializer(dummy_app)
    forged_cookie = serializer.dumps({"user_id": 1})

    client.set_cookie("session", forged_cookie)
    response = client.get("/create")
    assert response.status_code == 302
    assert response.headers["Location"] == "/auth/login"


def test_logout(client, auth):
    auth.login()

    with client:
        assert client.get("/auth/logout").status_code == 405
        response = auth.logout()
        assert response.status_code == 302
        assert response.headers["Location"] == "/"
        assert "user_id" not in session
