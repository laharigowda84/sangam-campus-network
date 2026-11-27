# sort_search.py
# ------------------------------------------------------------
# 1. merge_sort         - orders the home feed (newest first) and
#                         "people you may know" (most mutual first) [Session 14]
# 2. binary search      - prefix search while the user types       [Session 12]
#    on a sorted array                                             [Session 3]
# ------------------------------------------------------------


def merge_sort(items, key, descending=True):
    """Sort a list of dictionaries by items[i][key] using merge sort.

    Divide: split the list into two halves.
    Conquer: sort each half recursively.
    Combine: merge the two sorted halves.
    Time O(n log n), extra space O(n). Stable (equal items keep their order).
    """
    if len(items) <= 1:                 # base case: 0 or 1 item is sorted
        return items

    middle = len(items) // 2
    left_half = merge_sort(items[:middle], key, descending)
    right_half = merge_sort(items[middle:], key, descending)
    return merge(left_half, right_half, key, descending)


def merge(left, right, key, descending):
    result = []
    i = 0                               # position in left
    j = 0                               # position in right

    while i < len(left) and j < len(right):
        if descending:
            take_left = left[i][key] >= right[j][key]
        else:
            take_left = left[i][key] <= right[j][key]

        if take_left:
            result.append(left[i])
            i = i + 1
        else:
            result.append(right[j])
            j = j + 1

    # One half is finished; copy whatever is left of the other half.
    while i < len(left):
        result.append(left[i])
        i = i + 1
    while j < len(right):
        result.append(right[j])
        j = j + 1
    return result


# ---------------- Prefix search ----------------
# The search index is a list of [key, username] pairs kept in sorted
# order of key. Each user has two keys: their lowercase name and their
# username, so typing either one finds them.
# Example index: [["amit", "amit"], ["amit sharma", "amit"],
#                 ["karan", "karan"], ["karan mehta", "karan"]]


def lower_bound(index, text):
    """Binary search: return the first position whose key is >= text."""
    low = 0
    high = len(index)                   # search inside index[low:high]
    while low < high:
        mid = (low + high) // 2
        if index[mid][0] < text:
            low = mid + 1               # answer is to the right of mid
        else:
            high = mid                  # mid could be the answer
    return low


def insert_sorted(index, key, username):
    """Put a new [key, username] pair at its correct sorted position."""
    position = lower_bound(index, key)
    index.insert(position, [key, username])


def remove_from_index(index, username):
    """Remove every entry that belongs to 'username' (used on name change)."""
    i = 0
    while i < len(index):
        if index[i][1] == username:
            index.pop(i)
        else:
            i = i + 1


def prefix_search(index, prefix, limit=8):
    """Return up to 'limit' usernames whose name or username starts with prefix."""
    prefix = prefix.strip().lower()
    if prefix == "":
        return []

    start = lower_bound(index, prefix)  # O(log n) jump to first candidate
    results = []
    i = start
    # All matches sit next to each other, so walk forward until a key
    # no longer starts with the prefix.
    while i < len(index) and index[i][0].startswith(prefix):
        username = index[i][1]
        if username not in results:     # a user can match by name AND username
            results.append(username)
        if len(results) == limit:
            break
        i = i + 1
    return results
