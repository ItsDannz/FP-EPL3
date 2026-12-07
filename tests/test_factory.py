import pytest

from flaskr import create_app


def test_config(monkeypatch):
    """Test create_app secret key validation, env config, and cookie flags."""
    monkeypatch.delenv("SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError):
        create_app()

    monkeypatch.setenv("SECRET_KEY", "dev")
    with pytest.raises(RuntimeError):
        create_app()

    monkeypatch.setenv("SECRET_KEY", "   ")
    with pytest.raises(RuntimeError):
        create_app()

    monkeypatch.setenv("SECRET_KEY", "prod-secret-value-123")
    prod_app = create_app()
    assert not prod_app.testing
    assert prod_app.config["SECRET_KEY"] == "prod-secret-value-123"
    assert prod_app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert prod_app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert prod_app.config["SESSION_COOKIE_SECURE"] is True

    monkeypatch.delenv("SECRET_KEY", raising=False)
    test_app = create_app({"TESTING": True})
    assert test_app.testing
    assert test_app.config["SECRET_KEY"]
    assert test_app.config["SECRET_KEY"] != "dev"
    assert test_app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert test_app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert test_app.config["SESSION_COOKIE_SECURE"] is False


def test_removed_hello_and_index_alias(client, app):
    assert client.get("/hello").status_code == 404
    assert "index" not in app.view_functions
    assert "blog.index" in app.view_functions
