# Sangam: a campus network built on hand-written DSA

DSA Mini Project, III Semester B.Tech, Chanakya University (2026-27).

## Run it

```bash
pip install -r requirements.txt
python seed_data.py      # first time only: 8 sample students (password: pass123)
python app.py            # open http://127.0.0.1:5000
```

With uv, run these from inside the `campus-network` folder:

```bash
uv run --with flask python seed_data.py
uv run --with flask python app.py
```

`seed_data.py` will not overwrite existing data. Add `--reset` to wipe it and start again from the sample students.

Run the engine checks with `python test_engine.py`.

`data/network.json` and uploaded pictures are not stored in the repository (see `.gitignore`). Running `seed_data.py` creates fresh sample data.

## Folder layout

| Path | Layer | What it does |
| --- | --- | --- |
| `engine/data_structures.py` | Core engine | HashTable (chaining), Queue (FIFO), Stack (LIFO), MaxHeap |
| `engine/graph.py` | Core engine | Adjacency lists, mutual connections, BFS chain and degree, DFS communities, suggestions |
| `engine/sort_search.py` | Core engine | Merge sort, binary-search prefix search |
| `engine/network.py` | Core engine | One function per app feature; holds all data in memory |
| `storage.py` | Persistence | Saves and loads `data/network.json`. It does no calculations. |
| `app.py` | Interface | Flask routes. Each one calls one engine function. |
| `templates/`, `static/` | Interface | HTML pages, CSS, and a little JavaScript |

## DSA used

| Concept | Feature |
| --- | --- |
| Graph (adjacency lists) | Connections |
| BFS + Queue | Degree of connection (1st, 2nd, 3rd) and shortest chain |
| DFS | Communities (connected groups) |
| Hash table | User accounts and login |
| Queue | Pending requests and notifications |
| Merge sort | Home feed (newest first) and people you may know (most mutual first) |
| Max-heap | Trending posts among your connections |
| Hash table (dict of likers) | Likes |
| Binary search on a sorted array | Prefix search as you type |
| Tree + preorder traversal | Comments with nested replies |
| Stack | Back button |
