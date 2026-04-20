# 🎵 Music Player — Terminal Playlist Manager

> A colourful, feature-rich music player that runs entirely in your terminal.  
> Built with pure Python — no external libraries needed.

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue?logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 📋 Table of Contents

- [What Does It Do?](#what-does-it-do)
- [Demo](#demo)
- [Getting Started](#getting-started)
- [How to Use](#how-to-use)
- [Data Structures Used](#data-structures-used)
- [Project Structure](#project-structure)
- [Team & Member Roles](#team--member-roles)
- [Features](#features)
- [Adding New Songs](#adding-new-songs)
- [Known Limitations](#known-limitations)

---

## What Does It Do?

This program simulates a music player in your terminal.  You can:

- Create multiple named playlists
- Add songs from a built-in library
- Play songs with full lyrics displayed
- Rate songs (1–5 stars), mark favourites, track play counts
- Shuffle your playlist randomly
- Delete songs and **undo** the deletion
- Search for songs by title or artist
- View playlist statistics
- Export your playlist to a `.txt` file

---

## Demo

```
╔════════════════════════════════════════════╗
║           ♪  MUSIC PLAYER  ♪              ║
╚════════════════════════════════════════════╝

  Active playlist: [My Playlist]

  ── Playlist ──
  1 Create Playlist        2 Select Playlist
  3 Show All Playlists

  ── Songs ──
  4 Add Song               5 Show Songs
  6 Search Songs           7 Undo Last Delete

  ── Playback ──
  8 Play Songs

  ── Stats & Export ──
  9 Playlist Statistics    T Top 5 Most Played
  E Export Playlist to File

  0 Exit
```

---

## Getting Started

### Requirements

- Python **3.7 or newer**
- A terminal that supports ANSI colours  
  *(Windows: use Windows Terminal or PowerShell; macOS/Linux: any terminal works)*

### Run It

```bash
# 1. Clone the repository
git clone https://github.com/drik12/Music-Player.git

# 2. Go into the project folder
cd Music-Player

# 3. Run the player
python music_player.py
```

That's it — no `pip install` needed!

---

## How to Use

### Step-by-step for first-time users

1. **Run the program** → you see the main menu.
2. **Press `1`** → type a name for your playlist (e.g. `My Vibes`) → press Enter.
3. **Press `2`** → type the same name → press Enter to select it.
4. **Press `4`** → pick a song number from the library → press Enter to add it.
5. Repeat step 4 to add more songs.
6. **Press `8`** → pick a song number to start playing.
7. Inside playback, use the on-screen controls (1–9, P, 0).

### Playback Controls

| Key | Action |
|-----|--------|
| `1` | Next song |
| `2` | Previous song |
| `3` | Add to favourites ♥️ |
| `4` | Remove from favourites |
| `5` | Rate this song (1–5 ★) |
| `6` | Delete this song |
| `7` | Undo last delete |
| `8` | Shuffle playlist |
| `9` | Toggle repeat on/off |
| `P` | Pause / Resume |
| `0` | Exit playback |

---

## Data Structures Used

### 1. Doubly Linked List (main structure)

Each song is a **node** in a doubly linked list.

```
None ← [Song A] ⇄ [Song B] ⇄ [Song C] → None
         head
```

- Every node has a `next` pointer (→ next song) and a `prev` pointer (← previous song).
- This lets you jump to the **next** or **previous** song in O(1) time during playback.
- Inserting a song at the end is O(n) — we walk to the tail first.

### 2. Stack (for Undo)

Deleted songs are saved in a Python `list` used as a **stack** (Last-In, First-Out).

```
Delete "Faded"    → stack: ["Faded"]
Delete "Believer" → stack: ["Faded", "Believer"]
Undo              → restores "Believer", stack: ["Faded"]
Undo              → restores "Faded",   stack: []
```

---

## Project Structure

```
Music-Player/
│
├── music_player.py          ← The entire program (single file)
│
├── docs/
│   ├── DATA_STRUCTURES.md   ← Detailed explanation of linked list & stack
│   ├── FEATURES.md          ← Full feature list with descriptions
│   └── FLOWCHART.md         ← How the program flows (text diagrams)
│
├── examples/
│   └── sample_session.txt   ← Example terminal session walkthrough
│
├── README.md                ← This file
├── HOW_TO_CONTRIBUTE.md     ← How to add songs, fix bugs, improve features
└── LICENSE                  ← MIT License
```

---

## Team & Member Roles

| Member | Section in Code | Responsibility |
|--------|----------------|----------------|
| Member 1 | `Song` class | Doubly linked list node — stores all song data |
| Member 2 | `Playlist` class | Linked list logic — add, delete, search, shuffle, stats, export |
| Member 3 | `Playback` class | "Now Playing" loop and all playback controls |
| Member 4 | `SONG_LIBRARY` | Pre-loaded song database (title → artist + lyrics) |
| Member 5 | `MusicPlayer` class + main loop | Top-level controller, menu, playlist management |

---

## Features

| Feature | Description |
|---------|-------------|
| Multiple Playlists | Create and switch between any number of named playlists |
| Add Songs | Pick from the built-in library; duplicates are blocked |
| Delete + Undo | Delete a song; undo restores the last deleted song |
| Shuffle | Randomly reorders the whole playlist |
| Repeat Mode | When on, playback loops back to the first song |
| Ratings | Give any song a 1–5 star rating during playback |
| Favourites | Mark/unmark songs as favourites |
| Play Count | Tracks how many times each song has been played |
| Search | Find songs by title or artist name (case-insensitive) |
| Statistics | See totals, averages, top-played, and highest-rated songs |
| Top 5 | Quick view of your 5 most-played songs |
| Export | Save the playlist to a `.txt` file with timestamp |
| Coloured UI | ANSI-coloured terminal interface with banners and icons |

---

## Adding New Songs

Open `music_player.py` and find the `SONG_LIBRARY` dictionary (Member 4 section).  
Add a new entry following this exact pattern:

```python
"Song Title": ("Artist Name", """Line one of lyrics
Line two of lyrics
Line three of lyrics"""),
```

Save the file and run the program — your song will appear in the "Add Song" menu automatically.

---

## Known Limitations

- Songs are not saved between sessions (no file storage — data lives only in memory while the program runs).
- Only songs in `SONG_LIBRARY` can be added; there is no "import your own MP3" feature.
- ANSI colours may not display correctly in very old terminals (e.g. the classic Windows Command Prompt).

---

## License

This project is released under the [MIT License](LICENSE).  
Feel free to use, modify, and share it.
