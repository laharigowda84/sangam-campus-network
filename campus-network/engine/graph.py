# graph.py
# ------------------------------------------------------------
# The student network as an UNDIRECTED GRAPH stored in ADJACENCY LISTS.
#   graph = {"amit": ["riya", "karan"], "riya": ["amit"], "karan": ["amit"]}
# Each key is a node (a student); its list holds their neighbours
# (accepted connections).                                         [Session 11]
#
# Algorithms on the graph:
#   get_mutual()        - mutual connections (friend-list intersection)
#   bfs_path()          - degree of connection + shortest chain (BFS)
#   find_communities()  - connected groups of students (DFS)
#   suggest_people()    - "people you may know" (friends of friends,
#                         ranked by mutual count with merge sort)
# ------------------------------------------------------------

from engine.data_structures import Queue
from engine.sort_search import merge_sort


def add_node(graph, user):
    if user not in graph:
        graph[user] = []


def add_edge(graph, a, b):
    """Connect a and b. Refuses self edges and duplicate edges. O(d)."""
    if a == b:
        return False                    # no self edges
    if b in graph[a]:
        return False                    # no multiple edges
    graph[a].append(b)                  # undirected: add both directions
    graph[b].append(a)
    return True


def remove_edge(graph, a, b):
    if b in graph[a]:
        graph[a].remove(b)
        graph[b].remove(a)
        return True
    return False


def are_connected(graph, a, b):
    return b in graph[a]


def get_mutual(graph, a, b):
    """Users connected to BOTH a and b. O(d_a + d_b)."""
    # Put b's friends into a dictionary (a hash table) so each
    # 'is X a friend of b?' check is O(1) instead of scanning a list.
    friends_of_b = {}
    for friend in graph[b]:
        friends_of_b[friend] = True

    mutual = []
    for friend in graph[a]:
        if friend in friends_of_b:
            mutual.append(friend)
    return mutual


def bfs_path(graph, start, target):
    """Breadth First Search from start until target is found.

    Returns the shortest chain as a list, e.g. ["amit", "riya", "karan"],
    or an empty list if target cannot be reached.
    Degree of connection = len(chain) - 1.
    Time O(V + E), space O(V).
    """
    if start == target:
        return [start]

    visited = {start: True}             # hash table of visited users
    parent = {start: None}              # who discovered each user
    queue = Queue()
    queue.enqueue(start)

    while not queue.is_empty():
        current = queue.dequeue()
        for friend in graph[current]:
            if friend not in visited:
                visited[friend] = True
                parent[friend] = current
                if friend == target:
                    return build_path(parent, target)
                queue.enqueue(friend)
    return []                           # not reachable


def build_path(parent, target):
    # Walk backwards target -> parent -> parent ... -> start,
    # then reverse so the chain reads start -> target.
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def degree_label(path):
    """Turn a BFS chain into '1st', '2nd', '3rd', '3rd+' or ''."""
    if len(path) < 2:
        return ""                       # yourself, or not reachable
    degree = len(path) - 1
    if degree == 1:
        return "1st"
    if degree == 2:
        return "2nd"
    if degree == 3:
        return "3rd"
    return "3rd+"


def dfs(graph, user, visited, group):
    """Depth First Search: visit user, then go deep into each unvisited friend."""
    visited[user] = True
    group.append(user)
    for friend in graph[user]:
        if friend not in visited:
            dfs(graph, friend, visited, group)   # recursion


def find_communities(graph):
    """Connected components: each group is students linked by some chain.
    Only groups with 2 or more students are returned. Time O(V + E)."""
    visited = {}
    communities = []
    for user in graph:
        if user not in visited:
            group = []
            dfs(graph, user, visited, group)
            if len(group) >= 2:
                communities.append(group)
    return communities


def suggest_people(graph, user, limit=6):
    """People you may know: friends of friends who are not already
    connected to 'user', ranked by number of mutual connections."""
    mutual_count = {}                   # candidate -> how many mutual friends
    for friend in graph[user]:                  # level 1
        for candidate in graph[friend]:         # level 2
            if candidate == user:
                continue
            if candidate in graph[user]:
                continue                        # already connected
            if candidate in mutual_count:
                mutual_count[candidate] = mutual_count[candidate] + 1
            else:
                mutual_count[candidate] = 1

    suggestions = []
    for candidate in mutual_count:
        suggestions.append({"username": candidate, "mutual": mutual_count[candidate]})

    suggestions = merge_sort(suggestions, "mutual", descending=True)
    return suggestions[:limit]
