# test_engine.py
# ------------------------------------------------------------
# Checks every engine feature with small examples (the same ones used
# in the explanations). Run:   python test_engine.py
# ------------------------------------------------------------

from engine.data_structures import HashTable, Queue, Stack, MaxHeap
from engine.sort_search import merge_sort, prefix_search, insert_sorted
from engine.network import CampusNetwork
from engine import graph as g


def test_data_structures():
    t = HashTable(16)
    assert t.hash_function("amit") == 11
    t.put("amit", 1)
    t.put("tima", 2)                  # same letters -> same bucket (collision)
    assert t.get("amit") == 1 and t.get("tima") == 2
    assert t.get("nobody") is None

    q = Queue()
    q.enqueue("riya")
    q.enqueue("karan")
    assert q.dequeue() == "riya"      # first in, first out
    assert q.size() == 1

    s = Stack()
    s.push("/feed")
    s.push("/profile")
    assert s.pop() == "/profile"      # last in, first out

    h = MaxHeap()
    for score in [3, 9, 1, 7, 5]:
        h.insert({"score": score, "time": 0})
    order = []
    while not h.is_empty():
        order.append(h.extract_max()["score"])
    assert order == [9, 7, 5, 3, 1]   # largest always comes out first


def test_sort_search():
    posts = [{"time": 5}, {"time": 2}, {"time": 9}, {"time": 1}]
    times = []
    for p in merge_sort(posts, "time"):
        times.append(p["time"])
    assert times == [9, 5, 2, 1]

    index = []
    for name in ["neha", "karan", "kavya", "amit"]:
        insert_sorted(index, name, name)
    assert prefix_search(index, "ka") == ["karan", "kavya"]


def build():
    net = CampusNetwork()
    for u in ["amit", "riya", "karan", "neha", "arjun"]:
        net.signup(u, "pw", u.title(), "CSE", "3", "", "Python")
    for a, b in [["amit", "riya"], ["riya", "karan"], ["karan", "neha"]]:
        net.send_request(a, b)
        net.accept_request(b, a)
    return net


def test_network():
    net = build()
    assert net.login("amit", "pw") and not net.login("amit", "wrong")
    assert net.get_user("amit")["password_hash"] != "pw"      # hashed

    degree, path = net.get_degree_and_path("amit", "neha")
    assert degree == "3rd" and path == ["amit", "riya", "karan", "neha"]
    assert net.get_degree_and_path("amit", "arjun")[0] == ""  # not reachable

    assert net.get_mutual("amit", "karan") == ["riya"]
    assert net.get_suggestions("amit")[0] == {"username": "karan", "mutual": 1}

    groups = net.get_communities()
    assert len(groups) == 1 and len(groups[0]) == 4           # arjun is alone

    # request lifecycle
    assert net.send_request("arjun", "amit")
    assert not net.send_request("arjun", "amit")              # no duplicates
    assert net.get_pending_requests("amit") == ["arjun"]
    assert net.cancel_request("arjun", "amit")
    assert net.get_pending_requests("amit") == []
    assert not net.send_request("amit", "amit")               # no self edge

    # posts, feed and comment tree
    net.create_post("riya", "first")
    net.create_post("amit", "second")
    net.create_post("neha", "not a connection")
    feed = net.get_feed("amit")
    assert len(feed) == 2 and feed[0]["text"] == "second"
    net.add_comment(1, "amit", "nice")
    net.add_comment(1, "riya", "thanks", 1)
    net.add_comment(1, "amit", "welcome", 2)
    depths = []
    for item in net.get_comment_thread(1):
        depths.append(item["depth"])
    assert depths == [0, 1, 2]
    assert net.unread_count("riya") >= 2
    net.clear_notifications("riya")
    assert net.unread_count("riya") == 0

    # likes, like notifications and trending (riya is amit's connection)
    p2 = net.create_post("riya", "second riya post")
    net.toggle_like("amit", p2["id"])
    net.toggle_like("karan", p2["id"])
    assert net.like_count(p2["id"]) == 2 and net.unread_count("riya") == 2
    net.toggle_like("karan", p2["id"])                        # unlike
    assert net.like_count(p2["id"]) == 1
    top = net.get_trending("amit")
    assert top[0]["post"]["id"] == 1 and top[0]["score"] == 3  # 3 comments
    assert top[1]["post"]["id"] == p2["id"] and top[1]["score"] == 1
    assert net.create_post("amit", "", "pic.png")["image"] == "pic.png"   # image-only post
    assert net.create_post("amit", "  ") is None

    assert net.search("ka") == ["karan"]
    assert net.remove_connection("amit", "riya")
    assert net.get_degree_and_path("amit", "neha")[0] == ""


test_data_structures()
test_sort_search()
test_network()
print("All engine tests passed.")
