# Program Flow

This document shows how the Music Player program flows from start to finish using simple text diagrams.

---

## Overall Program Flow

```
Start
  │
  ▼
Create MusicPlayer object
  │
  ▼
┌─────────────────────────────┐
│        MAIN MENU LOOP       │◄──────────────────┐
└─────────────────────────────┘                   │
  │                                               │
  ├─── 1: Create Playlist ──► ask name ──► save   │
  │                                               │
  ├─── 2: Select Playlist ──► ask name ──► set    │
  │         current_playlist                      │
  ├─── 3: Show Playlists ──► print list           │
  │                                               │
  ├─── 4: Add Song ──► show library ──► append    │
  │         to linked list                        │
  ├─── 5: Show Songs ──► print table              │
  │                                               │
  ├─── 6: Search ──► print matches                │
  │                                               │
  ├─── 7: Undo Delete ──► pop stack ──► append    │
  │                                               │
  ├─── 8: Play ──► enter Playback loop            │
  │                                               │
  ├─── 9: Stats ──► print summary                 │
  ├─── T: Top 5 ──► sort + print                  │
  ├─── E: Export ──► write .txt file              │
  │                                               │
  ├─── 0: Exit ──► print goodbye ──► STOP         │
  │                                               │
  └─── (any other) ──► "Invalid choice" ──────────┘
```

---

## Add Song Flow

```
User presses 4
  │
  ▼
Is a playlist selected?
  ├── No  ──► "Select a playlist first" ──► back to menu
  └── Yes ──► show numbered list of songs in SONG_LIBRARY
                │
                ▼
              User enters a number
                │
                ├── Invalid number / not a number ──► error message
                │
                └── Valid number
                      │
                      ▼
                    Is the song already in the playlist?
                      ├── Yes ──► "Already in playlist" warning
                      └── No  ──► create Song node
                                    │
                                    ▼
                                  Is list empty?
                                    ├── Yes ──► set as head
                                    └── No  ──► walk to tail, append
                                                  (update next/prev pointers)
```

---

## Playback Loop Flow

```
User presses 8
  │
  ▼
Show song list → user picks a song number
  │
  ▼
Set current = chosen Song node
Set is_paused = False
  │
  ▼
┌──────────────────────────────────────┐
│           NOW PLAYING LOOP           │◄──────────┐
└──────────────────────────────────────┘           │
  │                                                │
  │  Clear screen, show song info + lyrics         │
  │  If not paused → increment play_count          │
  │  Show controls menu                            │
  │  Wait for user input                           │
  │                                                │
  ├─ 1 (Next) ──► current = current.next           │
  │               (or head if repeat ON)           │
  │               If no next and no repeat ──► end │
  │                                                │
  ├─ 2 (Prev) ──► current = current.prev           │
  │               If no prev ──► "First song" msg  │
  │                                                │
  ├─ 3 ──► is_favourite = True ───────────────────►│
  ├─ 4 ──► is_favourite = False ──────────────────►│
  ├─ 5 ──► ask rating (1-5) → set rating ─────────►│
  │                                                │
  ├─ 6 ──► delete_song() ──► break (exit loop)     │
  ├─ 7 ──► undo_delete() ─────────────────────────►│
  ├─ 8 ──► shuffle() ──► break (exit loop)         │
  ├─ 9 ──► toggle_repeat() ──────────────────────►│
  ├─ P ──► flip is_paused ────────────────────────►│
  │                                                │
  └─ 0 ──► break (exit loop) ──► back to main menu │
```

---

## Delete + Undo Flow

```
User deletes Song B from:   A ⇄ B ⇄ C

Step 1: Find B by walking the list
Step 2: Patch pointers:
          A.next = C
          C.prev = A
Step 3: Isolate B:
          B.next = None
          B.prev = None
Step 4: Push B onto _delete_stack

Result:  A ⇄ C     _delete_stack: [B]

─────────────────────────────────────

User presses Undo:

Step 1: Pop B from _delete_stack
Step 2: Walk to the tail of the list (currently C)
Step 3: Append B:
          C.next = B
          B.prev = C

Result:  A ⇄ C ⇄ B    _delete_stack: []
```

---

## Class Relationships

```
MusicPlayer
  │
  ├── playlists: dict { name → Playlist }
  │                          │
  │                          ├── head → Song ⇄ Song ⇄ Song → None
  │                          ├── repeat: bool
  │                          └── _delete_stack: [Song, Song, ...]
  │
  ├── current_playlist → (one of the Playlists above)
  │
  └── playback: Playback
                  └── play_flow(playlist) ─── drives the Now Playing loop
```
