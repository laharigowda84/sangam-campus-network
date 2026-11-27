# app.py
# ------------------------------------------------------------
# The Flask web app (the INTERFACE layer).
# Every route does the same three things:
#   1. read what the user typed or clicked,
#   2. call ONE function of the engine (engine/network.py),
#   3. show the result in an HTML template (templates/).
# All DSA work happens in engine/. All saving happens in storage.py.
# ------------------------------------------------------------

import os
import time

from flask import Flask, render_template, request, redirect, session, jsonify, flash

import storage
from engine.data_structures import Stack
from engine.sort_search import lower_bound

app = Flask(__name__)
app.secret_key = "change-this-secret-key"   # Flask needs this to sign the login cookie
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024   # refuse uploads bigger than 5 MB

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
ALLOWED_IMAGES = [".png", ".jpg", ".jpeg", ".gif", ".webp"]

network = storage.load()                    # load saved data into memory once, at start


# ======================= small helpers =======================

def current_user():
    # The logged-in username, or None.
    username = session.get("username")
    if username is not None and not network.users.contains(username):
        # The login cookie names an account that no longer exists
        # (for example, the data file was reset). Treat it as logged out.
        session.clear()
        return None
    return username


def save():
    # Write the in-memory data to the JSON file after every change.
    storage.save(network)


def go_back_to_same_page():
    # After a button press (POST), return to the page the user was on.
    return redirect(request.referrer or "/feed")


# ---------- Back button: a Stack of visited pages (kept in the session) ----------

def load_history():
    stack = Stack(limit=20)
    stack.items = session.get("history", [])
    return stack


@app.before_request
def remember_page():
    # Runs before every request. Only real page visits are pushed.
    if current_user() is None or request.method != "GET":
        return
    path = request.path
    if path.startswith("/static") or path.startswith("/api") or path == "/back":
        return
    stack = load_history()
    if stack.peek() != request.full_path.rstrip("?"):
        stack.push(request.full_path.rstrip("?"))
        session["history"] = stack.items


@app.route("/back")
def back():
    stack = load_history()
    stack.pop()                               # remove the page we are on now
    previous = stack.peek()                   # the page below it
    session["history"] = stack.items
    if previous is None:
        return redirect("/feed")
    return redirect(previous)


# ---------- values every template can use ----------

@app.context_processor
def add_common_values():
    me = current_user()
    values = {"me": None, "unread": 0, "pending_requests": 0, "history_size": 0,
              "user_of": network.get_user}       # lets templates turn a username into a profile
    if me is not None:
        values["me"] = network.get_user(me)
        values["unread"] = network.unread_count(me)
        values["pending_requests"] = network.incoming[me].size()   # length of my request queue
        values["history_size"] = load_history().size()
    return values


# ---------- template filters (formatting only) ----------

@app.template_filter("ago")
def time_ago(timestamp):
    seconds = int(time.time() - timestamp)
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        return str(seconds // 60) + "m ago"
    if seconds < 86400:
        return str(seconds // 3600) + "h ago"
    return str(seconds // 86400) + "d ago"


@app.template_filter("initials")
def initials(name):
    parts = name.split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    return name[:2].upper()


@app.template_filter("tone")
def avatar_tone(username):
    # Reuse our own hash function to give each user a fixed avatar colour (0-4).
    return network.users.hash_function(username) % 5


# ======================= Part 1: Accounts =======================

@app.route("/")
def home():
    # The site opens like a normal app: the feed if you are logged in,
    # otherwise the login page. (The project blueprint is now a slide.)
    if current_user() is None:
        return redirect("/login")
    return redirect("/feed")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        f = request.form
        ok, message = network.signup(f["username"], f["password"], f["name"],
                                     f["programme"], f["year"], f["bio"], f["skills"])
        if ok:
            save()
            session["username"] = f["username"].strip().lower()
            session["history"] = []
            return redirect("/feed")
        flash(message)
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip().lower()
        if network.login(username, request.form["password"]):
            session["username"] = username
            session["history"] = []
            return redirect("/feed")
        flash("Wrong username or password.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/profile/<username>")
def profile(username):
    me = current_user()
    if me is None:
        return redirect("/login")
    person = network.get_user(username)
    if person is None:
        return render_template("message.html", title="Student not found"), 404

    degree, path = network.get_degree_and_path(me, username)   # BFS
    chain = []
    for u in path:
        chain.append(network.get_user(u))

    mutual = []
    for u in network.get_mutual(me, username):
        mutual.append(network.get_user(u))

    return render_template("profile.html",
                           person=person,
                           relation=network.relationship(me, username),
                           degree=degree,
                           chain=chain,
                           mutual=mutual,
                           connection_count=len(network.get_connections(username)),
                           posts=network.get_user_posts(username),
                           comment_counts=comment_counts(network.get_user_posts(username)))


@app.route("/profile/edit", methods=["GET", "POST"])
def edit_profile():
    me = current_user()
    if me is None:
        return redirect("/login")
    if request.method == "POST":
        f = request.form
        if network.update_profile(me, f["name"], f["programme"], f["year"], f["bio"], f["skills"]):
            save()
            return redirect("/profile/" + me)
        flash("Name cannot be empty.")
    return render_template("edit_profile.html")


# ======================= Part 2: Connections =======================

@app.route("/connect/<username>", methods=["POST"])
def connect(username):
    me = current_user()
    if me is not None and network.send_request(me, username):
        save()
    return go_back_to_same_page()


@app.route("/accept/<username>", methods=["POST"])
def accept(username):
    me = current_user()
    if me is not None and network.accept_request(me, username):
        save()
    return go_back_to_same_page()


@app.route("/reject/<username>", methods=["POST"])
def reject(username):
    me = current_user()
    if me is not None and network.reject_request(me, username):
        save()
    return go_back_to_same_page()


@app.route("/cancel/<username>", methods=["POST"])
def cancel(username):
    me = current_user()
    if me is not None and network.cancel_request(me, username):
        save()
    return go_back_to_same_page()


@app.route("/remove/<username>", methods=["POST"])
def remove(username):
    me = current_user()
    if me is not None and network.remove_connection(me, username):
        save()
    return go_back_to_same_page()


@app.route("/network")
def my_network():
    me = current_user()
    if me is None:
        return redirect("/login")
    return render_template("network.html",
                           pending=users_from(network.get_pending_requests(me)),
                           sent=users_from(network.get_sent_requests(me)),
                           connections=users_from(network.get_connections(me)),
                           suggestions=suggestion_cards(me, 9))


@app.route("/requests")
def requests_page():
    # Older saved notifications link here; requests are shown on /network.
    return redirect("/network")


@app.route("/communities")
def communities():
    me = current_user()
    if me is None:
        return redirect("/login")
    groups = network.get_communities()         # DFS

    # Data for the network map drawn by static/js/graph-map.js
    group_of = {}
    for i in range(len(groups)):
        for u in groups[i]:
            group_of[u] = i
    nodes = []
    edges = []
    for u in network.graph:
        nodes.append({"id": u, "name": network.get_user(u)["name"],
                      "group": group_of.get(u, -1)})
        for v in network.graph[u]:
            if u < v:                          # each undirected edge once
                edges.append([u, v])

    cards = []
    for i in range(len(groups)):
        members = users_from(groups[i])
        cards.append({"number": i + 1, "members": members,
                      "mine": me in groups[i]})
    return render_template("communities.html", cards=cards,
                           map_data={"nodes": nodes, "edges": edges, "me": me})


# ======================= Part 3: Posts and feed =======================

@app.route("/feed")
def feed():
    me = current_user()
    if me is None:
        return redirect("/login")
    posts = network.get_feed(me)                # merge sort, newest first
    trending = network.get_trending(me, 5)      # max-heap, highest score first
    trending_posts = []
    for t in trending:
        trending_posts.append(t["post"])
    return render_template("feed.html",
                           posts=posts,
                           comment_counts=comment_counts(posts),
                           suggestions=suggestion_cards(me, 4),
                           trending=trending,
                           comment_counts_all=comment_counts(trending_posts),
                           pending_count=len(network.get_pending_requests(me)),
                           connections=users_from(network.get_connections(me)))


@app.route("/post", methods=["POST"])
def create_post():
    me = current_user()
    if me is None:
        return redirect("/login")
    image_name = save_uploaded_image(request.files.get("image"))
    if image_name == "bad":
        flash("Please choose a PNG, JPG, GIF or WEBP picture.")
        return go_back_to_same_page()
    if network.create_post(me, request.form.get("text", ""), image_name) is not None:
        save()
    return go_back_to_same_page()


def save_uploaded_image(file):
    """Save an uploaded picture into static/uploads and return its new file name.
    Returns None if no picture was chosen, or "bad" if it is not an image.
    (This is file handling, not DSA: the post only stores the file NAME.)"""
    if file is None or file.filename == "":
        return None
    extension = os.path.splitext(file.filename)[1].lower()   # "photo.JPG" -> ".jpg"
    if extension not in ALLOWED_IMAGES:
        return "bad"
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    # Our own name (time in milliseconds) so two uploads never clash and
    # nobody can choose a dangerous file name.
    new_name = "img_" + str(int(time.time() * 1000)) + extension
    file.save(os.path.join(UPLOAD_FOLDER, new_name))
    return new_name


@app.route("/post/<int:post_id>/like", methods=["POST"])
def like(post_id):
    me = current_user()
    if me is not None and network.toggle_like(me, post_id):
        save()
    return redirect((request.referrer or "/feed").split("#")[0] + "#post-" + str(post_id))


@app.route("/post/<int:post_id>")
def view_post(post_id):
    me = current_user()
    if me is None:
        return redirect("/login")
    post = network.posts.get(post_id)
    if post is None:
        return render_template("message.html", title="Post not found"), 404
    return render_template("post.html", post=post,
                           thread=network.get_comment_thread(post_id))   # preorder


@app.route("/post/<int:post_id>/delete", methods=["POST"])
def delete_post(post_id):
    me = current_user()
    post = network.posts.get(post_id)
    if me is not None and network.delete_post(me, post_id):
        if post["image"]:                       # remove the picture file too
            path = os.path.join(UPLOAD_FOLDER, post["image"])
            if os.path.exists(path):
                os.remove(path)
        save()
    if request.referrer and "/post/" in request.referrer:
        return redirect("/feed")               # the post page no longer exists
    return go_back_to_same_page()


@app.route("/post/<int:post_id>/comment", methods=["POST"])
def comment(post_id):
    me = current_user()
    parent = request.form.get("parent_id")
    parent_id = None
    if parent:
        parent_id = int(parent)
    if me is not None and network.add_comment(post_id, me, request.form["text"], parent_id):
        save()
    return redirect("/post/" + str(post_id))


# ======================= Part 4: Search =======================

@app.route("/search")
def search():
    me = current_user()
    if me is None:
        return redirect("/login")
    query = request.args.get("q", "")
    results = []
    for u in network.search(query, 20):         # binary search on sorted names
        person = network.get_user(u)
        degree, path = network.get_degree_and_path(me, u)
        results.append({"user": person, "degree": degree,
                        "relation": network.relationship(me, u)})
    # For the "how it worked" box: where binary search landed in the sorted index.
    position = lower_bound(network.search_index, query.strip().lower())
    return render_template("search.html", query=query, results=results,
                           position=position, index_size=len(network.search_index))


@app.route("/api/search")
def api_search():
    # Called by static/js/search.js while the user types.
    results = []
    for u in network.search(request.args.get("q", ""), 6):
        person = network.get_user(u)
        results.append({"username": u, "name": person["name"],
                        "programme": person["programme"]})
    return jsonify(results)


# ======================= Extra: notifications =======================

@app.route("/notifications")
def notifications():
    me = current_user()
    if me is None:
        return redirect("/login")
    return render_template("notifications.html", items=network.get_notifications(me))


@app.route("/notifications/clear", methods=["POST"])
def clear_notifications():
    me = current_user()
    if me is not None:
        network.clear_notifications(me)        # dequeue everything, oldest first
        save()
    return redirect("/notifications")


# ======================= helpers used by several routes =======================

def users_from(usernames):
    # Turn a list of usernames into a list of full user records.
    result = []
    for u in usernames:
        result.append(network.get_user(u))
    return result


def suggestion_cards(me, limit):
    cards = []
    for s in network.get_suggestions(me, limit):
        cards.append({"user": network.get_user(s["username"]), "mutual": s["mutual"],
                      "relation": network.relationship(me, s["username"])})
    return cards


def comment_counts(posts):
    counts = {}
    for post in posts:
        counts[post["id"]] = network.count_comments(post["id"])
    return counts


if __name__ == "__main__":
    app.run(debug=True)
