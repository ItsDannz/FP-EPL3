import sqlite3

import pytest

from flaskr.db import get_db
from flaskr.db import init_db


def test_get_close_db(app):
    with app.app_context():
        db = get_db()
        assert db is get_db()

    with pytest.raises(sqlite3.ProgrammingError) as e:
        db.execute("SELECT 1")

    assert "closed" in str(e.value)


def test_init_db_command(runner, monkeypatch):
    class Recorder:
        called = False

    def fake_init_db():
        Recorder.called = True

    monkeypatch.setattr("flaskr.db.init_db", fake_init_db)
    result = runner.invoke(args=["init-db"])
    assert "Initialized" in result.output
    assert Recorder.called


def test_foreign_keys_are_enforced(app):
    with app.app_context():
        db = get_db()
        with pytest.raises(sqlite3.IntegrityError):
            db.execute(
                "INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                ("orphan", "body", 999),
            )


def test_post_indexes_exist(app):
    with app.app_context():
        db = get_db()
        names = {row["name"] for row in db.execute("PRAGMA index_list(post)")}
        assert {"idx_post_created", "idx_post_author"} <= names


def test_init_db_resets_existing_rows_with_foreign_keys_on(app):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO post (title, body, author_id) VALUES (?, ?, 1)",
            ("temporary", "body"),
        )
        db.commit()

        init_db()

        assert db.execute("SELECT COUNT(*) FROM post").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM user").fetchone()[0] == 0
