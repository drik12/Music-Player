# Data Structures Used in This Project

This document explains **how** and **why** we used specific data structures in the Music Player.

---

## 1. Doubly Linked List — The Playlist

### What is a Linked List?

A **linked list** is a chain of objects where each object (called a **node**) holds:
1. Some data
2. A pointer to the **next** node in the chain

A **doubly** linked list adds a second pointer:  
3. A pointer to the **previous** node

### How We Use It

Each `Song` object is one node.  
A `Playlist` holds a reference to the **head** (first node).

```
Playlist.head
    │
    ▼
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  Song: Believer  │ ──▶ │  Song: Faded     │ ──▶ │  Song: Nillayo  │ ──▶ None
│  prev = None     │     │  prev ──────────▶│     │  prev ──────────▶│
└──────────────────┘     └──────────────────┘     └──────────────────┘
```

### Why a Doubly Linked List?

| Operation | How it works | Speed |
|-----------|-------------|-------|
| **Next song** (press 1) | Follow `current.next` | O(1) — instant |
| **Previous song** (press 2) | Follow `current.prev` | O(1) — instant |
| **Add a song** | Walk to the tail, append | O(n) — proportional to playlist size |
| **Delete a song** | Find it, then fix neighbour pointers | O(n) find + O(1) delete |

Without the `prev` pointer (a singly linked list), pressing "Previous Song" would require walking from the very beginning of the list every time — which is slow.

### The Code

```python
class Song:
    def __init__(self, title, artist, lyrics):
        self.title  = title
        self.artist = artist
        self.lyrics = lyrics
        self.next   = None   # → points to the next song
        self.prev   = None   # ← points to the previous song
```

When we add a song to the end of the list:

```python
# Walk to the last node
temp = self.head
while temp.next:
    temp = temp.next

# Link the new song in
temp.next     = new_song   # Old tail now points forward to the new song
new_song.prev = temp       # New song points back to the old tail
```

When we delete a song (remove it from the middle):

```python
# Before: A ⇄ B ⇄ C
# We want to delete B

B.prev.next = B.next   # A now points forward to C
B.next.prev = B.prev   # C now points backward to A
# Result: A ⇄ C   (B is detached)
```

---

## 2. Stack — The Undo Feature

### What is a Stack?

A **stack** is a collection that works like a pile of plates:
- You can only **add** to the top (`push`).
- You can only **remove** from the top (`pop`).
- This is called **Last-In, First-Out (LIFO)**.

### How We Use It

We use a Python `list` as our stack.  
Every time a song is deleted, it is **pushed** onto the stack.  
When the user presses "Undo", the most recently deleted song is **popped** off and restored.

```
Delete "Faded"    → stack becomes: [ Song("Faded") ]
Delete "Believer" → stack becomes: [ Song("Faded"), Song("Believer") ]

Press Undo        → pops Song("Believer"), adds it back to the playlist
                    stack is now: [ Song("Faded") ]

Press Undo again  → pops Song("Faded"), adds it back
                    stack is now: []
```

### The Code

```python
# In Playlist.__init__:
self._delete_stack = []   # Our stack (empty at start)

# In Playlist.delete_song:
self._delete_stack.append(song)   # PUSH (append adds to the end = top of stack)

# In Playlist.undo_delete:
song = self._delete_stack.pop()   # POP (pop() removes from the end = top of stack)
```

### Why a Stack?

A stack is the natural choice for undo operations because you always want to undo the **most recent** action first — which is exactly what LIFO gives you.

---

## Summary

| Structure | Where | Why |
|-----------|-------|-----|
| Doubly Linked List | `Song` + `Playlist` | O(1) next/previous during playback |
| Stack (list) | `Playlist._delete_stack` | LIFO undo for deleted songs |
