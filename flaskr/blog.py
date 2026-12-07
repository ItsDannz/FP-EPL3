from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db

bp = Blueprint("blog", __name__)

# Refactor4
POSTS_PER_PAGE = 50
# Refactor5
TITLE_MAX_LENGTH = 200
BODY_MAX_LENGTH = 10_000


# Refactor4
@bp.route("/")
def index():
    """Show posts page by page, most recent first."""
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM post").fetchone()[0]
    pages = max(1, (total + POSTS_PER_PAGE - 1) // POSTS_PER_PAGE)
    page = request.args.get("page", 1, type=int)
    page = min(max(page, 1), pages)
    posts = db.execute(
        "SELECT p.id, title, body, created, author_id, username"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " ORDER BY p.created DESC, p.id DESC"
        " LIMIT ? OFFSET ?",
        (POSTS_PER_PAGE, (page - 1) * POSTS_PER_PAGE),
    ).fetchall()
    return render_template(
        "blog/index.html",
        posts=posts,
        page=page,
        pages=pages,
        has_prev=page > 1,
        has_next=page < pages,
    )


# Refactor6
def get_post(post_id, check_author=True):
    """Get a post and its author by id.

    Checks that the id exists and optionally that the current user is
    the author.

    :param post_id: id of post to get
    :param check_author: require the current user to be the author
    :return: the post with author information
    :raise 404: if a post with the given id doesn't exist
    :raise 403: if the current user isn't the author
    """
    post = (
        get_db()
        .execute(
            "SELECT p.id, title, body, created, author_id, username"
            " FROM post p JOIN user u ON p.author_id = u.id"
            " WHERE p.id = ?",
            (post_id,),
        )
        .fetchone()
    )

    if post is None:
        abort(404, f"Post id {post_id} doesn't exist.")

    if check_author and post["author_id"] != g.user["id"]:
        abort(403)

    return post


# Refactor5
def validate_post(title, body):
    """Return a validation error for the post fields, or None if valid."""
    if not title:
        return "Title is required."

    if len(title) > TITLE_MAX_LENGTH:
        return f"Title must be at most {TITLE_MAX_LENGTH} characters."

    if len(body) > BODY_MAX_LENGTH:
        return f"Body must be at most {BODY_MAX_LENGTH} characters."

    return None


@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    """Create a new post for the current user."""
    if request.method == "POST":
        # Refactor5
        title = request.form.get("title", "")
        body = request.form.get("body", "")
        error = validate_post(title, body)

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                (title, body, g.user["id"]),
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/create.html")


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    """Update a post if the current user is the author."""
    post = get_post(id)

    if request.method == "POST":
        # Refactor5
        title = request.form.get("title", "")
        body = request.form.get("body", "")
        error = validate_post(title, body)

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE post SET title = ?, body = ? WHERE id = ?", (title, body, id)
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/update.html", post=post)


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    """Delete a post.

    Ensures that the post exists and that the logged in user is the
    author of the post.
    """
    get_post(id)
    db = get_db()
    db.execute("DELETE FROM post WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("blog.index"))
