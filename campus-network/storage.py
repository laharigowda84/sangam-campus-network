# storage.py
# ------------------------------------------------------------
# PERSISTENCE ONLY. Saves the engine's data to data/network.json and
# loads it back when the app restarts. No graph calculation happens here:
# after loading, every feature runs on the in-memory structures.
# ------------------------------------------------------------

import json
import os

from engine.network import CampusNetwork
from engine.data_structures import Queue

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "network.json")


def save(network):
    # Turn our structures into plain lists/dicts that JSON understands.
    users = network.all_users()

    incoming = {}
    for username in network.incoming:
        incoming[username] = network.incoming[username].to_list()

    notifications = {}
    for username in network.notifications:
        notifications[username] = network.notifications[username].to_list()

    posts = []
    for post_id in network.posts:
        posts.append(network.posts[post_id])

    data = {
        "users": users,
        "graph": network.graph,
        "incoming": incoming,
        "outgoing": network.outgoing,
        "posts": posts,
        "notifications": notifications,
        "next_post_id": network.next_post_id,
        "next_comment_id": network.next_comment_id,
    }
    folder = os.path.dirname(DATA_FILE)
    if not os.path.exists(folder):
        os.makedirs(folder)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def load():
    # Build a fresh engine, then refill it from the JSON file (if any).
    network = CampusNetwork()
    if not os.path.exists(DATA_FILE):
        return network

    with open(DATA_FILE, "r") as f:
        data = json.load(f)

    for user in data["users"]:
        network.users.put(user["username"], user)       # rebuild hash table
        network.setup_user_structures(user["username"])
        network.index_user(user)                         # rebuild search index

    for username in data["graph"]:
        network.graph[username] = data["graph"][username]  # adjacency lists

    for username in data["incoming"]:
        queue = Queue()
        for sender in data["incoming"][username]:
            queue.enqueue(sender)                        # same FIFO order
        network.incoming[username] = queue

    for username in data["outgoing"]:
        network.outgoing[username] = data["outgoing"][username]

    for post in data["posts"]:
        # Posts saved by an older version may not have these keys yet.
        if "likes" not in post:
            post["likes"] = {}
        if "image" not in post:
            post["image"] = None
        network.posts[post["id"]] = post
        network.user_posts[post["author"]].append(post["id"])

    for username in data["notifications"]:
        queue = Queue()
        for item in data["notifications"][username]:
            queue.enqueue(item)
        network.notifications[username] = queue

    network.next_post_id = data["next_post_id"]
    network.next_comment_id = data["next_comment_id"]
    return network
