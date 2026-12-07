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
    response = client.post("/auth/register", data={"username": "a", "password": "a"})
    assert response.headers["Location"] == "/auth/login"

    # test that the user was inserted into the database
    with app.app_context():
        assert (
            get_db().execute("SELECT * FROM user WHERE username = 'a'").fetchone()
            is not None
        )


@pytest.mark.parametrize(
    ("username", "password", "message"),
    (
        ("", "", b"Username is required."),
        ("a", "", b"Password is required."),
        ("test", "test", b"already registered"),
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
    ("username", "password", "message"),
    (("a", "test", b"Incorrect username."), ("test", "a", b"Incorrect password.")),
)
def test_login_validate_input(auth, username, password, message):
    response = auth.login(username, password)
    assert message in response.data


@pytest.mark.parametrize(
    ("path", "data", "message"),
    (
        ("/auth/register", {}, b"Username is required."),
        ("/auth/register", {"username": "newuser"}, b"Password is required."),
        ("/auth/login", {}, b"Incorrect username."),
        ("/auth/login", {"username": "test"}, b"Incorrect password."),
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
        auth.logout()
        assert "user_id" not in session
