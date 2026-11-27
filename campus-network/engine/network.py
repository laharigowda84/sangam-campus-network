# network.py
# ------------------------------------------------------------
# The CORE ENGINE. It holds every data structure in memory and offers
# one function per app feature. The Flask app (app.py) only calls these
# functions; storage.py only saves/loads the data. No web code and no
# file code lives here.
#
#   users          HashTable  username -> profile record      [Session 15]
#   graph          dict of lists (adjacency lists)            [Session 11]
#   incoming       username -> Queue of pending senders       [Session 7]
#   outgoing       username -> list of users I sent requests to
#   posts          post_id -> post (each post holds a comment TREE [Session 8]
#                  and a "likes" dictionary = hash table of likers [Session 15])
#   trending       built on demand with a MaxHeap                  [Session 15]
#   user_posts     username -> list of their post ids
#   notifications  username -> Queue of notifications         [Session 7]
#   search_index   sorted list of [key, username]             [Sessions 3, 12]
# ------------------------------------------------------------

import hashlib
import time

from engine.data_structures import HashTable, Queue, MaxHeap
from engine import graph as g
from engine.sort_search import merge_sort, insert_sorted, remove_from_index, prefix_search


def hash_password(password):
    # hashlib is Python's library for one-way hashing (recommended in the PDF).
    # sha256 turns any password into a fixed 64-character code; the original
    # password cannot be read back from it. It is NOT a DSA operation.
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class CampusNetwork:

    def __init__(self):
        self.users = HashTable(16)
        self.graph = {}
        self.incoming = {}
        self.outgoing = {}
        self.posts = {}
        self.user_posts = {}
        self.notifications = {}
        self.search_index = []
        self.next_post_id = 1
        self.next_comment_id = 1

    # ======================= Part 1: Accounts =======================

    def signup(self, username, password, name, programme, year, bio, skills):
        username = username.strip().lower()
        if username == "" or password == "" or name.strip() == "":
            return False, "Username, password and name are required."
        if " " in username:
            return False, "Username cannot contain spaces."
        if self.users.contains(username):
            return False, "That username is already taken."

        user = {
            "username": username,
            "password_hash": hash_password(password),   # never store plain text
            "name": name.strip(),
            "programme": programme.strip(),
            "year": year.strip(),
            "bio": bio.strip(),
            "skills": clean_skills(skills),
            "joined": time.time(),
        }
        self.users.put(username, user)                  # hash table insert O(1)
        self.setup_user_structures(username)
        self.index_user(user)
        return True, "Account created."

    def setup_user_structures(self, username):
        g.add_node(self.graph, username)
        self.incoming[username] = Queue()
        self.outgoing[username] = []
        self.user_posts[username] = []
        self.notifications[username] = Queue()

    def index_user(self, user):
        # Two search keys per user: their name and their username.
        insert_sorted(self.search_index, user["name"].lower(), user["username"])
        insert_sorted(self.search_index, user["username"], user["username"])

    def login(self, username, password):
        user = self.users.get(username.strip().lower())  # hash table lookup O(1)
        if user is None:
            return False
        return user["password_hash"] == hash_password(password)

    def get_user(self, username):
        return self.users.get(username)

    def update_profile(self, username, name, programme, year, bio, skills):
        user = self.users.get(username)
        if user is None or name.strip() == "":
            return False
        user["name"] = name.strip()
        user["programme"] = programme.strip()
        user["year"] = year.strip()
        user["bio"] = bio.strip()
        user["skills"] = clean_skills(skills)
        remove_from_index(self.search_index, username)   # name may have changed
        self.index_user(user)
        return True

    def all_users(self):
        return self.users.all_values()

    # ====================== Part 2: Connections ======================

    def relationship(self, me, other):
        """How 'me' relates to 'other': self / connected / sent / received / none."""
        if me == other:
            return "self"
        if g.are_connected(self.graph, me, other):
            return "connected"
        if other in self.outgoing[me]:
            return "sent"
        if self.incoming[me].contains(other):
            return "received"
        return "none"

    def send_request(self, sender, receiver):
        if not self.users.contains(receiver):
            return False
        if self.relationship(sender, receiver) != "none":
            return False                     # self, already connected or pending
        self.incoming[receiver].enqueue(sender)          # directed edge sender -> receiver
        self.outgoing[sender].append(receiver)
        self.notify(receiver, sender + " sent you a connection request.", "/network")
        return True

    def accept_request(self, receiver, sender):
        if not self.incoming[receiver].remove(sender):
            return False
        self.outgoing[sender].remove(receiver)
        g.add_edge(self.graph, receiver, sender)         # now an undirected edge
        self.notify(sender, receiver + " accepted your connection request.", "/profile/" + receiver)
        return True

    def reject_request(self, receiver, sender):
        if not self.incoming[receiver].remove(sender):
            return False
        self.outgoing[sender].remove(receiver)
        return True

    def cancel_request(self, sender, receiver):
        if receiver not in self.outgoing[sender]:
            return False
        self.outgoing[sender].remove(receiver)
        self.incoming[receiver].remove(sender)
        return True

    def remove_connection(self, a, b):
        return g.remove_edge(self.graph, a, b)

    def get_pending_requests(self, username):
        return self.incoming[username].to_list()        # oldest first (FIFO)

    def get_sent_requests(self, username):
        return self.outgoing[username]

    def get_connections(self, username):
        return self.graph[username]

    def get_mutual(self, a, b):
        return g.get_mutual(self.graph, a, b)

    def get_degree_and_path(self, me, other):
        path = g.bfs_path(self.graph, me, other)
        return g.degree_label(path), path

    def get_suggestions(self, username, limit=6):
        suggestions = g.suggest_people(self.graph, username, limit)
        # A brand-new student has no friends of friends yet, so fill the
        # remaining places with other students (0 mutual connections).
        if len(suggestions) < limit:
            already = {}
            for s in suggestions:
                already[s["username"]] = True
            for user in self.users.all_values():
                other = user["username"]
                if len(suggestions) >= limit:
                    break
                if other in already:
                    continue
                if self.relationship(username, other) == "none":
                    suggestions.append({"username": other, "mutual": 0})
        return suggestions

    def get_communities(self):
        return g.find_communities(self.graph)

    # ===================== Part 3: Posts and feed =====================

    def create_post(self, author, text, image=None):
        # 'image' is the file name of an uploaded picture, or None.
        text = text.strip()
        if text == "" and image is None:
            return None                      # a post needs text, a picture, or both
        post = {
            "id": self.next_post_id,
            "author": author,
            "text": text,
            "image": image,
            "time": time.time(),
            "likes": {},                     # username -> True (who liked it)
            "comments": [],                  # roots of this post's comment tree
        }
        self.posts[post["id"]] = post
        self.user_posts[author].append(post["id"])
        self.next_post_id = self.next_post_id + 1
        return post

    def delete_post(self, username, post_id):
        post = self.posts.get(post_id)
        if post is None or post["author"] != username:
            return False                     # only your own posts
        del self.posts[post_id]
        self.user_posts[username].remove(post_id)
        return True

    def get_user_posts(self, username):
        posts = []
        for post_id in self.user_posts[username]:
            posts.append(self.posts[post_id])
        return merge_sort(posts, "time", descending=True)

    def get_feed(self, username):
        """Posts from my connections (and my own), newest first."""
        authors = [username]
        for friend in self.graph[username]:
            authors.append(friend)

        feed = []
        for author in authors:
            for post_id in self.user_posts[author]:
                feed.append(self.posts[post_id])
        return merge_sort(feed, "time", descending=True)  # O(n log n)

    # ================= Extra: likes (hash table of likers) =================

    def toggle_like(self, username, post_id):
        """Like the post, or remove the like if already liked. O(1) on average,
        because 'likes' is a dictionary (a hash table)."""
        post = self.posts.get(post_id)
        if post is None:
            return False
        if username in post["likes"]:
            del post["likes"][username]     # unlike
        else:
            post["likes"][username] = True  # like
            if post["author"] != username:
                self.notify(post["author"], username + " liked your post.", "/post/" + str(post_id))
        return True

    def like_count(self, post_id):
        return len(self.posts[post_id]["likes"])

    # ============ Extra: trending posts among connections (Max-heap) ============

    def get_trending(self, username, limit=5):
        """The most popular posts written by my connections.
        score = likes + comments. Every post goes into a max-heap, then we
        take the top 'limit' posts out. Time O(n log n) to build, O(k log n) to take k."""
        heap = MaxHeap()
        for friend in self.graph[username]:
            for post_id in self.user_posts[friend]:
                post = self.posts[post_id]
                score = len(post["likes"]) + self.count_comments(post_id)
                if score > 0:
                    heap.insert({"score": score, "time": post["time"], "post": post})

        trending = []
        while not heap.is_empty() and len(trending) < limit:
            trending.append(heap.extract_max())   # biggest score first
        return trending

    # =============== Extra: comments with nested replies (Tree) ===============

    def add_comment(self, post_id, author, text, parent_id=None):
        post = self.posts.get(post_id)
        text = text.strip()
        if post is None or text == "":
            return False
        node = {
            "id": self.next_comment_id,
            "author": author,
            "text": text,
            "time": time.time(),
            "children": [],                  # replies to this comment
        }
        if parent_id is None:
            post["comments"].append(node)    # a new top-level comment (root)
            replied_to = post["author"]
        else:
            parent = find_comment(post["comments"], parent_id)
            if parent is None:
                return False
            parent["children"].append(node)  # a reply becomes a child node
            replied_to = parent["author"]
        self.next_comment_id = self.next_comment_id + 1

        if replied_to != author:
            self.notify(replied_to, author + " replied: \"" + short(text) + "\"", "/post/" + str(post_id))
        return True

    def get_comment_thread(self, post_id):
        """The whole comment tree as a flat list in PREORDER, each with its depth,
        so the page can indent replies under their parent."""
        post = self.posts.get(post_id)
        result = []
        if post is not None:
            for root in post["comments"]:
                preorder(root, 0, result)
        return result

    def count_comments(self, post_id):
        return len(self.get_comment_thread(post_id))

    # ================== Extra: notifications (Queue) ==================

    def notify(self, username, text, link):
        self.notifications[username].enqueue({"text": text, "link": link, "time": time.time()})

    def get_notifications(self, username):
        return self.notifications[username].to_list()    # oldest first

    def unread_count(self, username):
        return self.notifications[username].size()

    def clear_notifications(self, username):
        queue = self.notifications[username]
        while not queue.is_empty():
            queue.dequeue()                  # FIFO: oldest leaves first

    # ========================= Part 4: Search =========================

    def search(self, prefix, limit=8):
        return prefix_search(self.search_index, prefix, limit)


# ---------------- helper functions (no class needed) ----------------

def clean_skills(skills):
    # "Python, Flask ,  DSA" -> ["Python", "Flask", "DSA"]
    result = []
    for part in skills.split(","):
        part = part.strip()
        if part != "":
            result.append(part)
    return result


def short(text):
    if len(text) <= 40:
        return text
    return text[:40] + "..."


def find_comment(nodes, comment_id):
    """Depth-first search through the comment tree for one id. O(c)."""
    for node in nodes:
        if node["id"] == comment_id:
            return node
        found = find_comment(node["children"], comment_id)
        if found is not None:
            return found
    return None


def preorder(node, depth, result):
    """Preorder traversal: visit the node first, then its children."""
    result.append({"comment": node, "depth": depth})
    for child in node["children"]:
        preorder(child, depth + 1, result)
