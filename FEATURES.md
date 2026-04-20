# Features Reference

A complete description of every feature in the Music Player.

---

## Playlist Management

### Create Playlist (Menu: `1`)
Creates a new, empty playlist with the name you type.  
- Rejects empty names.  
- Rejects duplicate names (two playlists cannot have the same name).

### Select Playlist (Menu: `2`)
Switches the "active" playlist.  
All song operations (Add, Play, Search, etc.) act on the active playlist.

### Show All Playlists (Menu: `3`)
Displays every playlist you have created, along with how many songs are in each one.  
The currently active playlist is marked with a `◀️ active` label.

---

## Song Operations

### Add Song (Menu: `4`)
Shows the full list of songs from the built-in `SONG_LIBRARY`.  
You pick a number to add that song to the end of the active playlist.  
- Prevents adding a song that is already in the playlist.

### Show Songs (Menu: `5`)
Prints a table of all songs in the active playlist, showing:
- Song number, title, artist
- Star rating (☆☆☆☆☆ if unrated)
- Play count
- Favourite indicator ♥️

### Search Songs (Menu: `6`)
Type any word — the player searches all song titles and artist names (case-insensitive).  
Returns a list of matching songs.

### Undo Last Delete (Menu: `7`)
Restores the most recently deleted song, appending it to the end of the playlist.  
Can be called repeatedly to restore multiple deleted songs (one at a time).

---

## Playback

### Play Songs (Menu: `8`)
Shows the song list, asks you to pick one, then enters the "Now Playing" screen.

**"Now Playing" screen shows:**
- Play/Pause status
- Song title and artist
- Star rating and favourite status
- Play count (updates live)
- Full lyrics

**Controls inside playback:**

| Key | What it does |
|-----|-------------|
| `1` | Move to the next song in the list |
| `2` | Move to the previous song in the list |
| `3` | Mark current song as a favourite |
| `4` | Remove favourite mark |
| `5` | Set a star rating (1–5) for the current song |
| `6` | Delete the current song from the playlist |
| `7` | Undo the last deletion |
| `8` | Shuffle the playlist (exits playback, returns to menu) |
| `9` | Toggle repeat mode on/off |
| `P` | Pause or resume (paused songs do not increment play count) |
| `0` | Exit back to the main menu |

**Repeat mode:**  
When ON (`🔁`), pressing Next on the last song wraps back to the first song instead of stopping.

---

## Statistics & Export

### Playlist Statistics (Menu: `9`)
Prints a summary of the active playlist:
- Total number of songs
- Total play count across all songs
- Number of favourites
- Average star rating
- Most-played song (with play count)
- Highest-rated song (with stars)
- Whether repeat mode is on or off

### Top 5 Most Played (Menu: `T`)
Sorts songs by play count and shows the top 5, with how many times each has been played.

### Export Playlist to File (Menu: `E`)
Saves the current playlist to a `.txt` file in the same folder as the program.  
Filename format: `PlaylistName_playlist.txt`  
Each song entry includes title, artist, favourite status, star rating, and play count.  
The file also includes the date and time of export.

---

## UI & Utility

### Coloured Terminal Interface
Uses ANSI escape codes to display:
- **Cyan** banners and borders
- **Yellow** menu option numbers
- **Green** success messages
- **Red** error messages and favourites
- **Magenta** play counts
- **White** song titles

Works on Windows Terminal, PowerShell, macOS Terminal, and Linux terminals.  
The old Windows Command Prompt (`cmd.exe`) may not display colours correctly.

### Screen Clear
Every major screen (main menu, Now Playing) clears the terminal for a clean look.  
Uses `cls` on Windows and `clear` on macOS/Linux automatically.
