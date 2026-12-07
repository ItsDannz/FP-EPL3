import pytest

from flaskr.db import get_db


def test_index(client, auth):
    response = client.get("/")
    assert b"Log In" in response.data
    assert b"Register" in response.data

    auth.login()
    response = client.get("/")
    assert b"test title" in response.data
    assert b"by test on 2018-01-01" in response.data
    assert b"test\nbody" in response.data
    assert b'href="/1/update"' in response.data


@pytest.mark.parametrize("path", ("/create", "/1/update", "/1/delete"))
def test_login_required(client, path):
    response = client.post(path)
    assert response.headers["Location"] == "/auth/login"


def test_author_required(app, client, auth):
    # change the post author to another user
    with app.app_context():
        db = get_db()
        db.execute("UPDATE post SET author_id = 2 WHERE id = 1")
        db.commit()

    auth.login()
    # current user can't modify other user's post
    blocked = client.post("/1/update")
    assert blocked.status_code == 403
    assert b"403 Forbidden" in blocked.data
    assert client.post("/1/delete").status_code == 403
    # current user doesn't see edit link
    assert b'href="/1/update"' not in client.get("/").data


@pytest.mark.parametrize("path", ("/2/update", "/2/delete"))
def test_exists_required(client, auth, path):
    auth.login()
    response = client.post(path)
    assert response.status_code == 404
    assert b"404 Not Found" in response.data


def test_create(client, auth, app):
    auth.login()
    assert client.get("/create").status_code == 200
    client.post("/create", data={"title": "created", "body": ""})

    with app.app_context():
        db = get_db()
        count = db.execute("SELECT COUNT(id) FROM post").fetchone()[0]
        assert count == 2


def test_update(client, auth, app):
    auth.login()
    assert client.get("/1/update").status_code == 200
    client.post("/1/update", data={"title": "updated", "body": ""})

    with app.app_context():
        db = get_db()
        post = db.execute("SELECT * FROM post WHERE id = 1").fetchone()
        assert post["title"] == "updated"


@pytest.mark.parametrize("path", ("/create", "/1/update"))
def test_create_update_validate(client, auth, path):
    auth.login()
    response = client.post(path, data={"title": "", "body": ""})
    assert b"Title is required." in response.data


def test_delete(client, auth, app):
    auth.login()
    response = client.post("/1/delete")
    assert response.headers["Location"] == "/"

    with app.app_context():
        db = get_db()
        post = db.execute("SELECT * FROM post WHERE id = 1").fetchone()
        assert post is None


@pytest.mark.parametrize("path", ("/create", "/1/update"))
def test_missing_form_fields_validate_instead_of_400(client, auth, path):
    auth.login()
    response = client.post(path, data={})
    assert response.status_code == 200
    assert b"Title is required." in response.data


@pytest.mark.parametrize(
    ("path", "field", "value", "message"),
    (
        ("/create", "title", "t" * 201, b"Title must be at most 200 characters."),
        ("/create", "body", "b" * 10001, b"Body must be at most 10000 characters."),
        ("/1/update", "title", "t" * 201, b"Title must be at most 200 characters."),
        ("/1/update", "body", "b" * 10001, b"Body must be at most 10000 characters."),
    ),
)
def test_post_length_limits(client, auth, path, field, value, message):
    auth.login()
    data = {"title": "valid title", "body": "valid body"}
    data[field] = value
    response = client.post(path, data=data)
    assert response.status_code == 200
    assert message in response.data


def test_index_paginates_posts(app, client, auth):
    with app.app_context():
        db = get_db()
        for number in range(55):
            db.execute(
                "INSERT INTO post (title, body, author_id) VALUES (?, ?, 1)",
                (f"pagepost-{number:02d}", "body"),
            )
        db.commit()

    auth.login()
    first = client.get("/")
    assert b"pagepost-54" in first.data
    assert b"pagepost-00" not in first.data
    assert b"Page 1 of 2" in first.data

    second = client.get("/?page=2")
    assert b"pagepost-00" in second.data
    assert b"pagepost-54" not in second.data
    assert b"Page 2 of 2" in second.data


@pytest.mark.parametrize("query", ("page=0", "page=-3", "page=abc", "page=999"))
def test_index_clamps_invalid_page(client, auth, query):
    auth.login()
    response = client.get(f"/?{query}")
    assert response.status_code == 200
    assert b"test title" in response.data
