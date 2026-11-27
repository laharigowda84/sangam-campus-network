# data_structures.py
# ------------------------------------------------------------
# Four basic data structures written by hand (no library does the work):
#   1. HashTable - stores user accounts (username -> user record)   [Session 15]
#   2. Queue     - FIFO, used for connection requests,
#                  notifications and BFS                            [Session 7]
#   3. Stack     - LIFO, used for the Back button                   [Session 6]
#   4. MaxHeap   - trending posts (highest score on top)            [Session 15]
# ------------------------------------------------------------


class HashTable:
    """A hash table that handles collisions by CHAINING.

    The table is a list of 'buckets'. Each bucket is a normal Python list
    that holds [key, value] pairs. Two keys that land in the same bucket
    simply sit next to each other inside that bucket's list.
    """

    def __init__(self, size=16):
        self.size = size              # number of buckets
        self.count = 0                # number of keys stored
        self.buckets = []
        for i in range(size):         # create 'size' empty buckets
            self.buckets.append([])

    def hash_function(self, key):
        # Add up the character codes of the key, then take the remainder
        # after dividing by the number of buckets.
        # Example: "amit" -> 97+109+105+116 = 427 -> 427 % 16 = 11
        total = 0
        for ch in key:
            total = total + ord(ch)   # ord('a') gives 97
        return total % self.size

    def put(self, key, value):
        # Insert a new key, or update the value if the key already exists.
        index = self.hash_function(key)
        bucket = self.buckets[index]
        for pair in bucket:
            if pair[0] == key:        # key already present -> update
                pair[1] = value
                return
        bucket.append([key, value])   # new key -> add to the chain
        self.count = self.count + 1

    def get(self, key):
        # Return the value for 'key', or None if it is not stored.
        index = self.hash_function(key)
        bucket = self.buckets[index]
        for pair in bucket:
            if pair[0] == key:
                return pair[1]
        return None

    def contains(self, key):
        return self.get(key) is not None

    def remove(self, key):
        index = self.hash_function(key)
        bucket = self.buckets[index]
        for i in range(len(bucket)):
            if bucket[i][0] == key:
                bucket.pop(i)
                self.count = self.count - 1
                return True
        return False

    def all_values(self):
        # Walk through every bucket and collect every value.
        values = []
        for bucket in self.buckets:
            for pair in bucket:
                values.append(pair[1])
        return values


class Queue:
    """First In, First Out.

    We keep a list plus a 'front' index. Dequeue just moves 'front' forward,
    so it is O(1) (list.pop(0) would shift every item and be O(n)).
    """

    def __init__(self):
        self.items = []
        self.front = 0                # index of the first item still waiting

    def enqueue(self, item):
        self.items.append(item)       # join at the rear

    def dequeue(self):
        if self.is_empty():
            return None
        item = self.items[self.front] # leave from the front
        self.front = self.front + 1
        return item

    def peek(self):
        if self.is_empty():
            return None
        return self.items[self.front]

    def is_empty(self):
        return self.front >= len(self.items)

    def size(self):
        return len(self.items) - self.front

    def to_list(self):
        # The waiting items, oldest first (used for display and saving).
        waiting = []
        for i in range(self.front, len(self.items)):
            waiting.append(self.items[i])
        return waiting

    def remove(self, item):
        # Remove one particular waiting item (needed when a request is
        # accepted, rejected or cancelled out of order). O(k).
        waiting = self.to_list()
        found = False
        new_items = []
        for x in waiting:
            if x == item and not found:
                found = True          # skip only the first match
            else:
                new_items.append(x)
        self.items = new_items
        self.front = 0
        return found

    def contains(self, item):
        for x in self.to_list():
            if x == item:
                return True
        return False


class Stack:
    """Last In, First Out. Used for the Back button."""

    def __init__(self, limit=20):
        self.items = []
        self.limit = limit            # keep at most 'limit' pages

    def push(self, item):
        self.items.append(item)       # put on top
        if len(self.items) > self.limit:
            self.items.pop(0)         # forget the oldest page

    def pop(self):
        if self.is_empty():
            return None
        return self.items.pop()       # take from top

    def peek(self):
        if self.is_empty():
            return None
        return self.items[len(self.items) - 1]

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)


class MaxHeap:
    """A max-heap stored in a Python list.                         [Session 15]

    For the item at index i:
        parent      is at (i - 1) // 2
        left child  is at 2 * i + 1
        right child is at 2 * i + 2
    The largest item is always at index 0 (the root).
    Each item is a dictionary with a "score" and a "time"; a higher score
    wins, and if two scores are equal the newer item (bigger time) wins.
    """

    def __init__(self):
        self.items = []

    def is_higher(self, a, b):
        # True if item a should sit ABOVE item b in the heap.
        if a["score"] != b["score"]:
            return a["score"] > b["score"]
        return a["time"] > b["time"]

    def insert(self, item):
        # 1. Put the new item at the end (bottom of the tree).
        # 2. "Bubble up": swap it with its parent while it is higher.  O(log n)
        self.items.append(item)
        i = len(self.items) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self.is_higher(self.items[i], self.items[parent]):
                self.swap(i, parent)
                i = parent
            else:
                break

    def extract_max(self):
        # 1. The root is the largest item: remember it.
        # 2. Move the last item to the root.
        # 3. "Bubble down": swap it with its higher child until it is
        #    higher than both children.                                O(log n)
        if self.is_empty():
            return None
        top = self.items[0]
        last = self.items.pop()
        if not self.is_empty():
            self.items[0] = last
            self.bubble_down(0)
        return top

    def bubble_down(self, i):
        size = len(self.items)
        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            highest = i
            if left < size and self.is_higher(self.items[left], self.items[highest]):
                highest = left
            if right < size and self.is_higher(self.items[right], self.items[highest]):
                highest = right
            if highest == i:
                break                     # heap property restored
            self.swap(i, highest)
            i = highest

    def swap(self, i, j):
        temp = self.items[i]
        self.items[i] = self.items[j]
        self.items[j] = temp

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)
