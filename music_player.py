"""Music Player — Terminal-Based Playlist Manager

A terminal music player that lets you create playlists, add songs from a
built-in library, play them with lyrics, rate songs, mark favourites,
shuffle, undo deletes, view statistics, and export your playlist to a
text file.

Data Structure Used
-------------------
Doubly Linked List:
    Each song is a node (Song) with a `next` pointer to the following song
    and a `prev` pointer to the previous song.  This makes jumping to the
    next or previous track in O(1) time during playback.

Stack (Python list used as a stack):
    Deleted songs are pushed onto `_delete_stack` so the most recently
    deleted song can be restored in O(1) time (undo feature).

Classes
-------
Color
    ANSI escape-code constants for coloured terminal output.
Song
    A single node in the doubly linked list; holds all song data.
Playlist
    The doubly linked list itself; manages song nodes and provides all
    playlist-level operations (add, delete, search, shuffle, stats, export).
Playback
    Handles the interactive "Now Playing" loop including controls.
MusicPlayer
    Top-level controller that owns all Playlist objects and the main menu.

Global Variables
----------------
SONG_LIBRARY : dict
    A dictionary that maps song title (str) → (artist str, lyrics str).
    Acts as the pre-loaded song database the user picks from.

Usage
-----
Run the file directly::

    python music_player.py

No external dependencies are required; only the Python standard library
modules ``random``, ``os``, and ``datetime`` are used.

Authors
-------
Member 1  –  Song node (doubly linked list)
Member 2  –  Playlist core (linked list operations)
Member 3  –  Playback logic
Member 4  –  Predefined song data (SONG_LIBRARY)
Member 5  –  MusicPlayer controller and main loop
"""

import random
import os
import datetime


# =========================================================
# ANSI COLOUR CODES FOR BEAUTIFUL TERMINAL UI
# =========================================================
class Color:
    """ANSI escape-code constants for coloured terminal output.

    Use these with the ``clr()`` helper function.  Each attribute is a
    string that, when printed, changes the terminal text colour or style.
    ``RESET`` must be printed after every coloured segment so the style
    does not bleed into the next line.

    Attributes
    ----------
    RESET : str
        Resets all colour/style settings back to the terminal default.
    BOLD : str
        Makes text bold / brighter on most terminals.
    RED : str
        Bright red foreground.
    GREEN : str
        Bright green foreground.
    YELLOW : str
        Bright yellow foreground.
    BLUE : str
        Bright blue foreground.
    MAGENTA : str
        Bright magenta (pink-purple) foreground.
    CYAN : str
        Bright cyan (teal) foreground.
    WHITE : str
        Bright white foreground.
    BG_BLUE : str
        Blue background colour.
    BG_DARK : str
        Dark (black) background colour.
    """

    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BG_BLUE = "\033[44m"
    BG_DARK = "\033[40m"


def clr(text, *codes):
    """Wrap *text* in one or more ANSI colour/style codes.

    Parameters
    ----------
    text : object
        The value to display (converted to ``str`` if necessary).
    *codes : str
        One or more ``Color`` constants to apply, e.g.
        ``Color.BOLD, Color.GREEN``.

    Returns
    -------
    str
        The text string sandwiched between the escape codes and a reset.

    Examples
    --------
    >>> print(clr("Hello", Color.GREEN, Color.BOLD))
    # Prints "Hello" in bold green, then resets the terminal.
    """
    return "".join(codes) + str(text) + Color.RESET


def banner(text):
    """Print a decorative box banner centred in a 44-character width.

    Parameters
    ----------
    text : str
        The text to display inside the banner box.
    """
    width = 44
    print(clr("╔" + "═" * width + "╗", Color.CYAN, Color.BOLD))
    print(clr("║" + text.center(width) + "║", Color.CYAN, Color.BOLD))
    print(clr("╚" + "═" * width + "╝", Color.CYAN, Color.BOLD))


def section(text):
    """Print a labelled section header with a partial horizontal rule.

    Parameters
    ----------
    text : str
        The section title to display.
    """
    print(clr(f"\n  ┌─ {text} ", Color.BLUE, Color.BOLD) +
          clr("─" * max(0, 38 - len(text)) + "┐", Color.BLUE))


def divider():
    """Print a plain horizontal divider line (42 dashes)."""
    print(clr("  " + "─" * 42, Color.BLUE))


# =========================================================
# MEMBER 1 – SONG NODE (DOUBLY LINKED LIST)
# =========================================================
class Song:
    """A single node in the Playlist doubly linked list.

    Each Song object stores all the information about one track as well
    as the ``next`` and ``prev`` pointers that link it to its neighbours
    inside a Playlist.

    Parameters
    ----------
    title : str
        The display title of the song.
    artist : str
        The name of the artist or band.
    lyrics : str
        Full lyric text, with newlines separating each line.

    Attributes
    ----------
    title : str
        The display title of the song.
    artist : str
        The name of the artist or band.
    lyrics : str
        Full lyric text displayed during playback.
    is_favourite : bool
        ``True`` if the user has marked this song as a favourite.
        Defaults to ``False``.
    rating : int
        Star rating from 1 to 5.  ``0`` means the song has not been
        rated yet.
    play_count : int
        Number of times the song has been played (incremented each time
        playback starts and is not paused).
    next : Song or None
        Pointer to the next Song node in the playlist.
    prev : Song or None
        Pointer to the previous Song node in the playlist.

    Notes
    -----
    This is a pure data node.  All list-traversal logic lives in
    ``Playlist``.
    """

    def __init__(self, title, artist, lyrics):
        self.title        = title
        self.artist       = artist
        self.lyrics       = lyrics
        self.is_favourite = False
        self.rating       = 0   # ★ NEW: 1–5 stars (0 = unrated)
        self.play_count   = 0   # ★ NEW: how many times played
        self.next         = None
        self.prev         = None


# =========================================================
# MEMBER 2 – PLAYLIST CORE
# =========================================================
class Playlist:
    """A doubly linked list of Song nodes representing one playlist.

    The class manages the list structure and exposes all playlist-level
    operations: adding, deleting, searching, shuffling, undo, stats, and
    file export.

    Parameters
    ----------
    name : str
        The human-readable name for this playlist (e.g. ``"Chill Vibes"``).

    Attributes
    ----------
    name : str
        The playlist name.
    head : Song or None
        Pointer to the first Song node in the list.  ``None`` when the
        playlist is empty.
    repeat : bool
        When ``True``, playback wraps from the last song back to the first.
    _delete_stack : list of Song
        Internal stack (LIFO) used for the undo-delete feature.  Each
        ``delete_song`` call pushes the removed node here; ``undo_delete``
        pops it and re-appends it to the list.

    Data Structure — Doubly Linked List
    ------------------------------------
    Insertion  : O(n) — walk to the tail, append there.
    Deletion   : O(n) — search by title, then O(1) pointer surgery.
    Traversal  : O(n) — follow ``next`` pointers from ``head``.
    Reverse    : O(1) per step — follow ``prev`` pointers during playback.
    """

    def __init__(self, name):
        self.name          = name
        self.head          = None
        self.repeat        = False
        self._delete_stack = []  # ★ NEW: undo stack for deleted songs

    # ----------------------------------------------------------
    # ADD SONG
    # ----------------------------------------------------------
    def add_song_from_library(self):
        """Interactively add a song from SONG_LIBRARY to this playlist.

        Displays a numbered list of available songs, prompts the user
        to enter a number, validates the choice, and appends the selected
        song to the end of the linked list.

        Duplicate songs (same title) are rejected with a warning.

        Returns
        -------
        None
        """
        songs = list(SONG_LIBRARY.keys())
        section("Available Songs")
        for i, title in enumerate(songs, start=1):
            artist = SONG_LIBRARY[title][0]
            print(f"    {clr(str(i)+'.', Color.YELLOW)} {clr(title, Color.WHITE)} "
                  f"{clr('by '+artist, Color.CYAN)}")
        divider()
        try:
            choice = int(input(clr("  Enter song number: ", Color.GREEN))) - 1
        except ValueError:
            print(clr("  ✗ Invalid input.", Color.RED))
            return

        if choice < 0 or choice >= len(songs):
            print(clr("  ✗ Invalid choice.", Color.RED))
            return

        title = songs[choice]

        # Check for duplicates by walking the entire linked list
        temp = self.head
        while temp:
            if temp.title == title:
                print(clr(f"  ⚠ '{title}' is already in the playlist.", Color.YELLOW))
                return
            temp = temp.next

        artist, lyrics = SONG_LIBRARY[title]
        new_song = Song(title, artist, lyrics)

        # Append to the end of the doubly linked list
        if not self.head:
            self.head = new_song          # First song: becomes the head
        else:
            temp = self.head
            while temp.next:              # Walk to the last node
                temp = temp.next
            temp.next    = new_song       # Link old tail → new node
            new_song.prev = temp          # Link new node → old tail

        print(clr(f"\n  ✔ '{title}' by {artist} added to '{self.name}'.", Color.GREEN))

    # ----------------------------------------------------------
    # DELETE SONG  (stores deleted node on undo stack)
    # ----------------------------------------------------------
    def delete_song(self, title):
        """Remove a song from the playlist by title.

        Searches the list for the first Song whose ``title`` matches the
        given string, unlinks it from the doubly linked list, and pushes
        it onto the internal ``_delete_stack`` for a possible undo.

        Parameters
        ----------
        title : str
            The exact title of the song to delete.

        Returns
        -------
        None

        Side Effects
        ------------
        The deleted Song node is isolated (``next`` and ``prev`` set to
        ``None``) and stored in ``_delete_stack``.
        """
        temp = self.head
        while temp:
            if temp.title == title:
                # Patch the neighbouring nodes' pointers around the removed node
                if temp.prev:
                    temp.prev.next = temp.next
                else:
                    self.head = temp.next   # Removed node was the head
                if temp.next:
                    temp.next.prev = temp.prev
                # Isolate the node so it does not keep references to the list
                temp.next = None
                temp.prev = None
                self._delete_stack.append(temp)   # Push to undo stack
                print(clr(f"  🗑  '{title}' deleted. (Undo available)", Color.YELLOW))
                return
            temp = temp.next
        print(clr("  ✗ Song not found.", Color.RED))

    # ----------------------------------------------------------
    # ★ NEW: UNDO LAST DELETE
    # ----------------------------------------------------------
    def undo_delete(self):
        """Restore the most recently deleted song to the end of the playlist.

        Pops one Song node off ``_delete_stack`` and appends it to the
        tail of the linked list.  If the stack is empty, prints an error.

        Returns
        -------
        None

        Notes
        -----
        This is a stack-based undo: Last-In, First-Out (LIFO).  Only the
        single most recent delete can be reversed in one call; repeated
        calls restore earlier deletes one by one.
        """
        if not self._delete_stack:
            print(clr("  ✗ Nothing to undo.", Color.RED))
            return
        song = self._delete_stack.pop()   # Pop most-recently-deleted song
        # Re-append to the tail of the list
        if not self.head:
            self.head = song
        else:
            temp = self.head
            while temp.next:
                temp = temp.next
            temp.next  = song
            song.prev  = temp
        song.next = None
        print(clr(f"  ↩  '{song.title}' restored to playlist.", Color.GREEN))

    # ----------------------------------------------------------
    # SHUFFLE
    # ----------------------------------------------------------
    def shuffle(self):
        """Randomly reorder all songs in the playlist in-place.

        Collects all Song nodes into a Python list, calls
        ``random.shuffle``, then re-wires all ``next`` / ``prev`` pointers
        and updates ``self.head`` to reflect the new order.

        Returns
        -------
        None
        """
        songs = []
        temp = self.head
        while temp:
            songs.append(temp)
            temp = temp.next
        if not songs:
            print(clr("  Playlist is empty.", Color.RED))
            return
        random.shuffle(songs)
        # Re-wire the doubly linked list in the new shuffled order
        for i in range(len(songs)):
            songs[i].prev = songs[i - 1] if i > 0 else None
            songs[i].next = songs[i + 1] if i < len(songs) - 1 else None
        self.head = songs[0]
        print(clr("  🔀 Playlist shuffled!", Color.MAGENTA))

    # ----------------------------------------------------------
    # TOGGLE REPEAT
    # ----------------------------------------------------------
    def toggle_repeat(self):
        """Flip the repeat flag on or off and print the new state.

        When repeat is ``True``, playback continues from the first song
        after the last song finishes instead of stopping.

        Returns
        -------
        None
        """
        self.repeat = not self.repeat
        state = clr("ON 🔁", Color.GREEN) if self.repeat else clr("OFF", Color.RED)
        print(f"  Repeat: {state}")

    # ----------------------------------------------------------
    # LIST SONGS
    # ----------------------------------------------------------
    def list_songs(self):
        """Print a formatted table of all songs and return them as a list.

        Displays song number, title, artist, star rating, play count, and
        whether the song is a favourite.

        Returns
        -------
        list of Song
            All Song nodes in playlist order.  Returns an empty list if
            the playlist is empty.
        """
        if not self.head:
            print(clr("  Playlist is empty.", Color.RED))
            return []
        songs = []
        temp = self.head
        index = 1
        section(f"Songs in '{self.name}'")
        print(f"  {'#':<4} {'Title':<28} {'Artist':<22} {'★':>3}  {'Plays':>5}  {'Fav'}")
        divider()
        while temp:
            stars = ("★" * temp.rating + "☆" * (5 - temp.rating)) if temp.rating else "☆☆☆☆☆"
            fav   = clr("♥️", Color.RED) if temp.is_favourite else " "
            star_clr = clr(stars, Color.YELLOW)
            print(f"  {clr(str(index)+'.',Color.YELLOW):<13} "
                  f"{clr(temp.title,Color.WHITE):<36} "
                  f"{clr(temp.artist,Color.CYAN):<30} "
                  f"{star_clr}  "
                  f"{clr(str(temp.play_count),Color.MAGENTA):>5}   {fav}")
            songs.append(temp)
            temp = temp.next
            index += 1
        divider()
        return songs

    # ----------------------------------------------------------
    # ★ NEW: SEARCH SONGS
    # ----------------------------------------------------------
    def search(self, query):
        """Return all songs whose title or artist contains *query*.

        The comparison is case-insensitive.

        Parameters
        ----------
        query : str
            The substring to look for in ``title`` or ``artist``.

        Returns
        -------
        list of Song
            All matching Song nodes.  Empty list if nothing matches.
        """
        query   = query.lower()
        results = []
        temp    = self.head
        while temp:
            if query in temp.title.lower() or query in temp.artist.lower():
                results.append(temp)
            temp = temp.next
        return results

    # ----------------------------------------------------------
    # ★ NEW: PLAYLIST STATISTICS
    # ----------------------------------------------------------
    def show_stats(self):
        """Print a statistics summary for the current playlist.

        Reports total songs, total plays, number of favourites, average
        rating, most-played song, highest-rated song, and repeat mode.

        Returns
        -------
        None
        """
        songs = []
        temp  = self.head
        while temp:
            songs.append(temp)
            temp = temp.next

        if not songs:
            print(clr("  Playlist is empty.", Color.RED))
            return

        total_plays = sum(s.play_count for s in songs)
        favourites  = sum(1 for s in songs if s.is_favourite)
        rated       = [s for s in songs if s.rating > 0]
        avg_rating  = round(sum(s.rating for s in rated) / len(rated), 1) if rated else 0
        top_played  = max(songs, key=lambda s: s.play_count)
        top_rated   = max(rated, key=lambda s: s.rating) if rated else None

        section(f"Playlist Stats — '{self.name}'")
        print(f"  Total songs    : {clr(len(songs), Color.CYAN, Color.BOLD)}")
        print(f"  Total plays    : {clr(total_plays, Color.MAGENTA, Color.BOLD)}")
        print(f"  Favourites     : {clr(favourites, Color.RED, Color.BOLD)} ♥️")
        print(f"  Avg rating     : {clr(str(avg_rating)+' / 5', Color.YELLOW, Color.BOLD)}")
        print(f"  Most played    : {clr(top_played.title, Color.GREEN)} "
              f"({clr(top_played.play_count, Color.MAGENTA)} plays)")
        if top_rated:
            print(f"  Highest rated  : {clr(top_rated.title, Color.GREEN)} "
                  f"({clr('★'*top_rated.rating, Color.YELLOW)})")
        print(f"  Repeat mode    : {clr('ON', Color.GREEN) if self.repeat else clr('OFF', Color.RED)}")
        divider()

    # ----------------------------------------------------------
    # ★ NEW: EXPORT PLAYLIST TO .TXT FILE
    # ----------------------------------------------------------
    def export_to_file(self):
        """Write the current playlist to a plain-text file.

        The file is named ``<playlist_name>_playlist.txt`` (spaces in the
        name are replaced with underscores) and is saved in the working
        directory.  Each song entry includes its title, artist, star
        rating, play count, and whether it is a favourite.

        Returns
        -------
        None

        Raises
        ------
        OSError
            If the file cannot be created (e.g. no write permission in
            the current directory).
        """
        if not self.head:
            print(clr("  Playlist is empty. Nothing to export.", Color.RED))
            return
        filename  = f"{self.name.replace(' ','_')}_playlist.txt"
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"{'='*50}\n")
            f.write(f"  Playlist: {self.name}\n")
            f.write(f"  Exported: {timestamp}\n")
            f.write(f"{'='*50}\n\n")
            temp  = self.head
            index = 1
            while temp:
                stars = "★" * temp.rating + "☆" * (5 - temp.rating)
                fav   = " [FAVOURITE]" if temp.is_favourite else ""
                f.write(f"{index}. {temp.title} - {temp.artist}{fav}\n")
                f.write(f"   Rating: {stars}  |  Plays: {temp.play_count}\n\n")
                temp = temp.next
        print(clr(f"  ✔ Exported to '{filename}'", Color.GREEN))


# =========================================================
# MEMBER 3 – PLAYBACK LOGIC
# =========================================================
class Playback:
    """Handles the interactive "Now Playing" screen and user controls.

    This class contains a single public method ``play_flow`` that drives
    the playback loop: it displays the current song, increments the play
    counter, shows lyrics, and processes keyboard controls.
    """

    def play_flow(self, playlist):
        """Run the interactive playback loop for *playlist*.

        The user first picks a song from the numbered list, then the
        "Now Playing" screen appears in a loop.  The loop advances or
        retreats through the doubly linked list (via ``Song.next`` /
        ``Song.prev``) in response to user input.

        Parameters
        ----------
        playlist : Playlist
            The playlist whose songs will be played.

        Returns
        -------
        None

        Controls Available During Playback
        ------------------------------------
        1  Next song            2  Previous song
        3  Add to favourites    4  Remove from favourites
        5  Rate this song       6  Delete this song
        7  Undo last delete     8  Shuffle playlist
        9  Toggle repeat        P  Pause / Resume
        0  Exit playback

        Notes
        -----
        ``play_count`` is incremented once per iteration of the loop
        **only when the song is not paused**.  Pausing and resuming does
        not add an extra count.
        """
        songs = playlist.list_songs()
        if not songs:
            return

        try:
            pos = int(input(clr("\n  Enter song number to play: ", Color.GREEN))) - 1
        except ValueError:
            print(clr("  ✗ Invalid input.", Color.RED))
            return

        if pos < 0 or pos >= len(songs):
            print(clr("  ✗ Invalid choice.", Color.RED))
            return

        current   = songs[pos]
        is_paused = False

        while current:
            os.system("cls" if os.name == "nt" else "clear")
            banner("♪  NOW PLAYING  ♪")

            if is_paused:
                status = clr("⏸  PAUSED", Color.YELLOW, Color.BOLD)
            else:
                status = clr("▶️  PLAYING", Color.GREEN, Color.BOLD)

            stars = clr("★" * current.rating + "☆" * (5 - current.rating), Color.YELLOW) \
                    if current.rating else clr("☆☆☆☆☆  (unrated)", Color.YELLOW)
            fav   = clr("  ♥️ FAVOURITE", Color.RED) if current.is_favourite else ""

            print(f"\n  {status}")
            print(f"  {clr(current.title, Color.WHITE, Color.BOLD)}")
            print(f"  {clr('by ' + current.artist, Color.CYAN)}")
            print(f"  Rating : {stars}{fav}")
            print(f"  Plays  : {clr(current.play_count, Color.MAGENTA)}\n")

            # Increment play count only when playing (not paused)
            if not is_paused:
                current.play_count += 1

            # Show lyrics
            section("Lyrics")
            for line in current.lyrics.strip().split("\n"):
                print(f"    {clr(line, Color.WHITE)}")
            divider()

            # Controls menu
            print(f"""
  {clr('Controls', Color.BOLD, Color.BLUE)}
  {clr('1', Color.YELLOW)} Next Song          {clr('2', Color.YELLOW)} Previous Song
  {clr('3', Color.YELLOW)} Add to Favourites  {clr('4', Color.YELLOW)} Remove from Fav
  {clr('5', Color.YELLOW)} Rate This Song     {clr('6', Color.YELLOW)} Delete This Song
  {clr('7', Color.YELLOW)} Undo Delete        {clr('8', Color.YELLOW)} Shuffle Playlist
  {clr('9', Color.YELLOW)} Toggle Repeat      {clr('P', Color.YELLOW)} Pause / Resume
  {clr('0', Color.YELLOW)} Exit Playback
""")

            choice = input(clr("  Enter choice: ", Color.GREEN)).strip().upper()

            if choice == "1":
                # Move forward in the doubly linked list
                if current.next:
                    current   = current.next
                    is_paused = False
                elif playlist.repeat:
                    current   = playlist.head   # Wrap around to the first song
                    is_paused = False
                else:
                    print(clr("\n  ⏹  End of playlist.", Color.YELLOW))
                    input(clr("  Press Enter to go back...", Color.CYAN))
                    break

            elif choice == "2":
                # Move backward in the doubly linked list
                if current.prev:
                    current   = current.prev
                    is_paused = False
                else:
                    print(clr("  ✗ This is the first song.", Color.RED))
                    input(clr("  Press Enter to continue...", Color.CYAN))

            elif choice == "3":
                current.is_favourite = True
                print(clr("  ♥️  Added to favourites!", Color.RED))
                input(clr("  Press Enter to continue...", Color.CYAN))

            elif choice == "4":
                current.is_favourite = False
                print(clr("  ♡  Removed from favourites.", Color.YELLOW))
                input(clr("  Press Enter to continue...", Color.CYAN))

            elif choice == "5":
                # ★ NEW: Rate the current song (1–5 stars)
                try:
                    r = int(input(clr("  Enter rating (1-5): ", Color.GREEN)))
                    if 1 <= r <= 5:
                        current.rating = r
                        print(clr(f"  ★  Rated {r}/5!", Color.YELLOW))
                    else:
                        print(clr("  ✗ Enter a number between 1 and 5.", Color.RED))
                except ValueError:
                    print(clr("  ✗ Invalid input.", Color.RED))
                input(clr("  Press Enter to continue...", Color.CYAN))

            elif choice == "6":
                playlist.delete_song(current.title)
                input(clr("  Press Enter to go back...", Color.CYAN))
                break

            elif choice == "7":
                # ★ NEW: Undo delete from within playback
                playlist.undo_delete()
                input(clr("  Press Enter to continue...", Color.CYAN))

            elif choice == "8":
                playlist.shuffle()
                input(clr("  Press Enter to go back...", Color.CYAN))
                break

            elif choice == "9":
                playlist.toggle_repeat()
                input(clr("  Press Enter to continue...", Color.CYAN))

            elif choice == "P":
                is_paused = not is_paused
                print(clr("  ⏸  Paused.", Color.YELLOW) if is_paused
                      else clr("  ▶️  Resumed.", Color.GREEN))
                input(clr("  Press Enter to continue...", Color.CYAN))

            elif choice == "0":
                break
            else:
                print(clr("  ✗ Invalid choice.", Color.RED))
                input(clr("  Press Enter to continue...", Color.CYAN))


# =========================================================
# MEMBER 4 – PREDEFINED SONG DATA (LIBRARY)
# =========================================================
# SONG_LIBRARY is a module-level dictionary that acts as the song database.
# Format:
#   key   : str  — Song title (must be unique)
#   value : tuple(str, str)
#             [0] = artist name
#             [1] = lyrics string  (use \n to separate lines)
#
# To add a new song simply add a new key-value entry following the
# same pattern.  The song will automatically appear in the "Add Song"
# menu without any other code changes.
SONG_LIBRARY = {
    "Vaathi Coming": ("Anirudh Ravichander", """Haaan…
Haan haan haan haan
Hak haan hak haan
Aeii enna da idhu
Sappa beatu – koluthungadaa
Aaaah maja pa maja pa
Idhan idhan idhan idhaan
Aei idi daa vaanga daa
Eh vaathi coming oththu
Aah aah
Aei oththu
Dhakka dhunna
Dompaa dompaa
Hoi…..
Annaa vandhaa atom bombuu
Dummuu
Pilu pilu pilu pillaami
Pilu pilu pilu aaai..
Pilu pilu pilu pillaami
Pilu pilu pilu eeey…
Pilu pilu pilu pilammi
Pilu pilu pilu pilammi
Pilu pilu pilu pilu pilu pilu
Vaathi coming oththu…..
Oorragara katte…
Aei tarukkula triple-u vutta
Salipila silpi thotta
Thogurula thagara vutta
Paguru aguruthaan
Silkila silki vutta
Kilpula salttu thotta
Bijilila bilpi vutta
Jettak jarukkun thaan
Aiyooo
Peratti sollae peratti sollae
Dumukku dumaa dumukku dumaa
Annaa peratti vudu sedhara vudu
Oththae…
Aiyooo
Annaa vandhaa atom bombuu
Dummuu
Annaa peratti vudu sedhara vudu
Vaathi coming…oththae…
Pilu pilu pilu pilammi
Pilu pilu pilu pilammi
Pilu pilu pilu pilammi
Aai chee"""),

    "Believer": ("Imagine Dragons", """First things first
I'ma say all the words inside my head
I'm fired up and tired of the way that things have been, oh-ooh
The way that things have been, oh-ooh
Second thing second
Don't you tell me what you think that I could be
I'm the one at the sail, I'm the master of my sea, oh-ooh
The master of my sea, oh-ooh
I was broken from a young age
Taking my sulking to the masses
Writing my poems for the few
That look at me, took to me, shook to me, feeling me
Singing from heartache from the pain
Taking my message from the veins
Speaking my lesson from the brain
Seeing the beauty through the...
Pain!"""),

    "Butta Bomma": ("Armaan Malik", """Inthakanna Manchi Polikedhi
Naaku Thattaledhu Gaani Ammuu
Ee Love Anedhi Bubble-u Gum-muu
Antukunnadhante Podhu Nammu
Mundhu Nunchi Andharanna Maate Gaani
Malli Antannaane Ammu
Idhi Cheppakunda Vacche Thummu
Premanaapalevu Nannu Nammu
Ettagaa Anaee Yedhuru Choopuki
Thaginattugaa Nuvvu Buthulu Chebithivaee
Ori Devudaaa Idhendhanaentha Lopatae
Pilladaanta Deggarai Nunnu Cheradheesthivae
Buttabomma Buttabomma
Nannu Suttukuntive
Zindhagikey Attabommai
Janta Kattukuntivey
Buttabomma Buttabomma
Nannu Suttukuntive
Zindhagikey Attabommai
Janta Kattukuntivey
Multiplex Loni Audience Laaga
Mounangunna Gaani Ammuu
Lona Dandanaka Jarigindhe Nammu
Dhimma Dhiriginaadhe Mind Sim-mu
Raajula Kaalam Kaadhu
Rathamu Gurram Levuu
Addham Mundhara Naatho Nene
Yuddham Chesthante
Gaajula Chethulu Jaapi
Deggarakochchina Nuvvu
Chempallo Chitikesi
Chekkaravaddini Chesavey
Chinnagaa Chinuku Thumparadigithey
Kundapothagaa Thufaanu Thesthivey
Maatagaa O Mallepuvvunadigithey
Mootagaa Poola Thotagaa Pynocchi Padithivey
Buttabomma Buttabomma
Nannu Suttukuntive
Zindhagikey Attabommai
Janta Kattukuntivey
Veli Nindaa Nannu Theesi
Bottu Pettukuntivey
Kaali Kindhii Puvvu Nenu
Netthinettukuntivey
Inthakanna Manchi Polikedhi
Naaku Thattaledhu Gaani Ammuu
Ee Love Anedhi Bubble-u Gum-muu
Antukunnadhante Podhu Nammu
Mundhu Nunchi Andharanna Maate Gaani
Malli Antannaane Ammu
Idhi Cheppakunda Vacche Thummu
Premanaapalevu Nannu Nammu"""),

    "Thaensudare": ("sean Roldon", """En vazhiellam kanavaai nindraai uravae
Yen valiellam nooraai thandhaai uyirae
Nee kaatraai enai theenda iragaai midhandhen
Thee kanalaai urumaara muzhudhaai erindhen
Vidai naan puriyaaml thinarugiren
Vilagaaml vilagigiren
Pudhiraanaai sidharugiren
Dhinam dhinamae
En uyirai unnum thaen sudare
En urakkam kollum thaen sudare
En uyirai unnum thaen sudare
En urakkam kollum thaen sudare
Uyirai varudum paadal
Indru koochal aanathaeno
Alai nee per alaiyaai aanaal
Karaiyaai udaigirenae
Kaatril ilaiyai pola
Pidiyai thedi thavikkirenae
Oru nodi saralanaai
Maru nodi kaanalanaai
Enakku piditha unnai
Engu nee tholaithaai
Unakku piditha ennai
Yen kalanga veithaai
En uyirai unnum …
En urakkam kollum …
En uyirai unnum thaen sudare
En urakkam kollum thaen sudare
En uyirai unnum thaen sudare
En urakkam kollum thaen sudare
En uyirai unnum thaen sudare
En urakkam kollum thaen sudare"""),

    "Faded": ("Alan Walker", """You were the shadow to my light
Did you see us?
Another star, you fade away
Afraid our aim is out of sight
Wanna see us, alive
Where are you now?
Where are you now?
Where are you now?
Was it all in my fantasy?
Where are you now?"""),

    "Sirivennela": ("Anurag Kulakarni", """Nela raajuni ila raanini
Kalipindhikada siri vennela
Doorama doorama theeramai cheruma
Nadirathirilo theralu therachi
Nadhi nidduralo magatha marachi
Udayinchinadaa kuluku loluku
Cheli modati kala
Thana navvulalo thaluku thaluku
Thana champalalo chamaku chamaku
Thana muvvalalo jhanaku jhanakuSari koththa kalaa
Oh chaangure inthatidaa naa siri
Annadhi ii sharada raathiri
Milamilaa cheli kannula thana
Kalalanu kanugoni
Accheruvuna murisi
Ayyaho enthatidi sundari
Evvaru raaru kada thana sari
Srushtike addamu choopaga
Puttinademo naari sukumari
Idhi ningiki nelaki
Jarigina parichayame
Theradati cheradati
Velugu chustunna bhamani
Sarisaati yedha meethi
Palakaristunna shyamuni
Priyamara gamanistu
Pulakaristondi yamini
Kalabose oosule viraboose aashalai
Navarathiri poosina
Vekuva rekhalu rasindhi navalaa
Mounaale mamathalai
Madhuraala kavithalai
Thudhicherani kaburula
Kathakali kadhilenu
Repati kadhalaku munnudilaa
Thana navvulalo thaluku thaluku
Thana champalalo chamaku chamaku
Thana muvvalalo jhanaku jhanaku
Sari koththa kalaa
Idilaa ani evaraina
Choopane ledu kantiki
Adelago thanakaina
Thochane ledu maataki
Ipudipude manasaina
Repu dorikindi choopuki
Santhosham sarasana sankocham merisina
Aa rentiki minchina paravasha leelanu
Kaadani anagalamaa
Katha kadile varusana
Thama yedhalem thadisinaa
Gatha janmala podavuna
Dachina dahaamu
Ipude veeriki parichayamaa
Thana navvulalo taluku taluku
Thana champalalo chamaku chamaku
Thana muvvalalo jhanaku jhanaku
Sari koththa kala
Thana navvulalo taluku taluku
Thana champalalo chamaku chamaku
Thana muvvalalo jhanaku jhanaku
Sari koththa kala"""),

    "Naan Un" : ("Argit Singh" , """Naan Un Azhaginile
Deivam Unarugiren
Undhan Aruginile
Ennai Unarugiren

Un Mugam Thaandi Manam Sendru
Unai Paarthadhaal
Un Idhayathin Niram paarthadhaal


Naan Un Azhaginile
Deivam Unarugiren
Undhan Aruginile
Ennai Unarugiren


Ennil Inaya Unnai Adaya
Enna Thavangal Seidheno..

Nenjam irandum Korthu Nadandhu
Konjum Ulagai Kanbom
Kaadhal Oliyil Kaala Veliyil
Kaalgal Padhithu Povom


Idhuvarai Yaarum Kandadhillai
Naan Unarndha Kaadhalai
Uyire Athaiye Nee Unarnthadhaale..Naan


Naan Un Azhaginile
Deivam Unarugiren
Undhan Aruginile
Ennai Unarugiren

Vaanam Kanavu Boomi kanavu
Neeyum Naanum Nijam Thaane..

Poigal Karaya Unmai Niraya
Yaavum Maraivadheno
Yendhan Idhazhai Neeyum Kudikka
Andam karaivadheno


Ulagame Agachivappil Aandhe
Unadhu Naanam Sindhiye
Urave Adhile Naan Vasippadhaal..Naan


Naan Un Azhaginile
Deivam Unarugiren
Undhan Aruginile
Ennai Unarugiren

Un Mugam Thaandi Manam Sendru
Unai Paarthadhaal
Un Idhayathin Niram paarthadhaal

Naan Un Azhaginile
Deivam Unarugiren
Undhan Aruginile
Ennai Unarugiren


Un Mugam Thaandi Manam Sendru
Unai Paarthadhaal
Un Idhayathin Niram paarthadhaal

Naan Un Azhaginile
Deivam Unarugiren""") ,

    "Nillayo" : ("Haricharan" ,"""Manjal Megam
Oru Manjal Megam
Siru Pennagi Munne Pogum
Patharum Udalum
En Kadharum Uyirum
Aval Per Kettu Pinne Pogum..

Chella Poove..
Naan Unnai Kanden...
Chillu Chilla..
Uyir Sidhara Kanden..


Nillayo.. Nillayo..
Un Per Enna
Unnale Marandhene
En Per Enna...


2nd Part>>>>
Kanava .Kanava..
Naan Kanbathu Kanava
En Kan Munne Kadavul Thugala
Kaatrin Udala
Kamban Kavidhai Madala
Ival Thennaatin Naangam Kadala
Silicon Silayo...
Siruvaai Malaro..
Vellai Nadhiyo...
Veliyoor Nilavo..


Nillayo.. Nillayo
Un Per Enna...
Unnale Marandhene
En Per Enna""" ), 

    "Nallaru Po" : ("Sai Abhyankar" , """Nee Ketaa Unna Kooda Un Kaiyil Vittu Poguren
Aasa Pola Vaazhndhukkoyen Po
Un Mela Kaadhal Vachene
Thothadhaalum Theerala
Ponadhaalum Maarala
Nee Ketaa Unna Kooda Un Kaiyil Vittu Poguren
Aasa Pola Vaazhndhukko Di Po
Ennalum Kaadhal Kuthadhu
Parvayal Yenga Vechaale
Paakaama Pesaama Seraama Ponaalum
Ennaalum Nallaru Po
Hey Thaangaama Thoongaama Naan Inga Vaazhndhaalum
Neeyaachum Nallaaru Po
Kaadhalaa En Nenjam
Yekkamaa Aanan Naane
Kaayamaa Nee Senjum
Sirikkirene
Yaaradi Kutham Solla
En Vidhi Enna Kolla
Nee Vantha Nenjukkulla
Ippothu Onnumilla
Veroru Kayyoda Un Veral Paathen Naane
Vegura Nenjoda Pogurene
Nethu Un Kannil Naane
Innaikku Yaaro Dhaane
Thindaadurene Maane
Thaa Po Nu Vittutene
Paakaama Pesaama Enkuda Seraama Ponaalum Nallaru Po
Hey Thaangaama Thoongaama Naan Inga Vaazhndhaalum
Neeyaachum Nallaarupo
Hey Innoruthanoda Nee Poga
Ullolachaloda Naan Poga
Enna Panna Poren Thikku Theriyaadhe
Aanaa Neeyum Po
Hey Ennapanna Poren Kekaadha
Indha Pakkam Neeyum Paakaadha
Michamulla Kaadhal Atchadhaya Podum
Nallaa Vaazhu Po""") ,

    "Vachindamma" : ( "Sid Sriram" , """Tella tella vaare velugu rekhala
Pacha pacha pachi matti bommala
Alli billi vennapala nurugala
Achcha telugu inti pulakommala

Deva devude pampaga
Ila devathe maa inta aduge petenanta
Brahma kallalo kanthule
Ma amma la ma kosam
malli lalli padenanta,


Vachindamma vachindamma
edo ruthuvai bomma
Haratipallem haayiga navve vadinamma
Vachindamma vachindamma
ningina chukkala remma
Nattintlona nelavanka ika nuvvamma,

Tella tella vaare velugu rekhala
Pacha pacha pachi matti bommala,

(Instrumental Music)

Sampradayani sudhapadmini

prema sravani sarvani, (X2)

Yedha cheppudu kadire medaalo talaavana
Prathi nimisham aayuvune pencheyana
Kunukappudu kudire nee kannulalona
kalalani kattukaalayi chadivena
Chinni navvu chale nanga nachikuna
Mullokallu minge muthi mudupu dana
Indradanasu daachi rendu kallalonna
Nidra cheripestavve ardha ratiri aynaa,


Ee rakashi raaso needi ee
gadiyalo puttavve nayana

Vachindamma vachindamma
edo ruthuvai bomma,

Naa oohallonna ooregindhi nuvvamma,

Vachindamma vachindamma
ningina chukkala remma,

Naa brahmacharyam baaki
cheripesindhamma,


Eekanthalanni eekantham leka,
Eekaruve pettaye ekanga,
Santhoshalanni selavanadhi leka,
Manathone koluvayye mothanga,
Swaghatalu leni vontlo unda leka,
Viraham kanumerugu aye manatho vegaleka,
Kastham nastham ane sontha valu raka,
Kannirontaraaye niluva needa leka,

Entha adrustham nadhenantu,
Pagabathinde napai jagamantha,


Nachindamma nachindamma
nachindamma janma,
Neelo sagamai brathike bhagyam nadamma,
Mechindhamma mechindhamma
nodhutuna kunkuma bomma,
O veyyala ayushu antu deevichindammaa,

Tella tella vaare velugu rekhala,
Pacha pacha pachi matti bommala,
Alli billi vennapala nurugala,
Achcha telugu inti pula kommala""")
}


# =========================================================
# MEMBER 5 – CONTROLLER
# =========================================================
class MusicPlayer:
    """Top-level controller that owns all playlists and drives the main menu.

    ``MusicPlayer`` ties together all the other classes.  It maintains a
    dictionary of ``Playlist`` objects, tracks which playlist is currently
    active, and dispatches menu choices to the appropriate methods.

    Attributes
    ----------
    playlists : dict of {str: Playlist}
        All created playlists, keyed by their name.
    current_playlist : Playlist or None
        The playlist that is currently selected.  Operations like "Add
        Song" or "Play Songs" act on this playlist.  ``None`` until the
        user creates and selects one.
    playback : Playback
        The playback engine used for the "Now Playing" loop.
    """

    def __init__(self):
        self.playlists        = {}
        self.current_playlist = None
        self.playback         = Playback()

    def create_playlist(self):
        """Prompt the user for a name and create a new, empty Playlist.

        Rejects empty names and duplicate names.

        Returns
        -------
        None
        """
        name = input(clr("  Playlist name: ", Color.GREEN)).strip()
        if not name:
            print(clr("  ✗ Name cannot be empty.", Color.RED))
            return
        if name in self.playlists:
            print(clr(f"  ✗ Playlist '{name}' already exists.", Color.RED))
            return
        self.playlists[name] = Playlist(name)
        print(clr(f"  ✔ Playlist '{name}' created!", Color.GREEN))

    def select_playlist(self):
        """Display existing playlists and switch the active playlist.

        The user types the exact playlist name.  The matching ``Playlist``
        object is assigned to ``self.current_playlist``.

        Returns
        -------
        None
        """
        if not self.playlists:
            print(clr("  ✗ No playlists exist. Create one first.", Color.RED))
            return
        self.show_playlists()
        name = input(clr("  Enter playlist name: ", Color.GREEN)).strip()
        if name in self.playlists:
            self.current_playlist = self.playlists[name]
            print(clr(f"  ✔ Switched to playlist '{name}'.", Color.GREEN))
        else:
            print(clr("  ✗ Playlist not found.", Color.RED))

    def show_playlists(self):
        """Print a summary of all playlists, including song count and active state.

        Returns
        -------
        None
        """
        section("Your Playlists")
        if not self.playlists:
            print(clr("  No playlists yet.", Color.RED))
        for name, pl in self.playlists.items():
            # Count songs by walking the linked list
            count = 0
            temp  = pl.head
            while temp:
                count += 1
                temp = temp.next
            active = clr(" ◀️ active", Color.GREEN) if pl == self.current_playlist else ""
            print(f"  {clr('♫', Color.CYAN)} {clr(name, Color.WHITE)}  "
                  f"{clr(f'[{count} songs]', Color.YELLOW)}{active}")
        divider()

    def search_in_playlist(self):
        """Prompt for a query and display matching songs in the active playlist.

        Delegates to ``Playlist.search`` and formats the results.

        Returns
        -------
        None
        """
        if not self.current_playlist:
            print(clr("  ✗ Select a playlist first.", Color.RED))
            return
        query   = input(clr("  Search by title or artist: ", Color.GREEN)).strip()
        results = self.current_playlist.search(query)
        if not results:
            print(clr(f"  ✗ No songs matching '{query}'.", Color.RED))
        else:
            section(f"Search results for '{query}'")
            for i, s in enumerate(results, 1):
                stars = clr("★" * s.rating + "☆" * (5 - s.rating), Color.YELLOW) if s.rating else ""
                print(f"  {clr(str(i)+'.', Color.YELLOW)} {clr(s.title, Color.WHITE)} "
                      f"— {clr(s.artist, Color.CYAN)} {stars}")
            divider()

    def top_played(self):
        """Print the top 5 most-played songs in the active playlist.

        Sorts all songs in the active playlist by ``play_count`` in
        descending order and displays the top five.

        Returns
        -------
        None
        """
        if not self.current_playlist:
            print(clr("  ✗ Select a playlist first.", Color.RED))
            return
        temp, songs = self.current_playlist.head, []
        while temp:
            songs.append(temp)
            temp = temp.next
        if not songs:
            print(clr("  Playlist is empty.", Color.RED))
            return
        top = sorted(songs, key=lambda s: s.play_count, reverse=True)[:5]
        section("Top 5 Most Played")
        for i, s in enumerate(top, 1):
            print(f"  {clr(str(i)+'.', Color.YELLOW)} {clr(s.title, Color.WHITE):<30} "
                  f"{clr(str(s.play_count)+' plays', Color.MAGENTA)}")
        divider()


# =========================================================
# MAIN PROGRAM
# =========================================================
# Entry point: create a MusicPlayer instance and run the menu loop.
# The loop clears the screen, shows the banner and main menu, then
# dispatches to the appropriate method based on the user's input.
player = MusicPlayer()

while True:
    os.system("cls" if os.name == "nt" else "clear")
    banner("  ♪  MUSIC PLAYER  ♪  ")

    active = (clr(f" [{player.current_playlist.name}]", Color.GREEN)
              if player.current_playlist else clr(" [no playlist selected]", Color.RED))
    print(f"\n  Active playlist:{active}\n")

    print(f"  {clr('── Playlist ──', Color.BLUE, Color.BOLD)}")
    print(f"  {clr('1', Color.YELLOW)} Create Playlist        {clr('2', Color.YELLOW)} Select Playlist")
    print(f"  {clr('3', Color.YELLOW)} Show All Playlists")
    print(f"\n  {clr('── Songs ──', Color.BLUE, Color.BOLD)}")
    print(f"  {clr('4', Color.YELLOW)} Add Song               {clr('5', Color.YELLOW)} Show Songs")
    print(f"  {clr('6', Color.YELLOW)} Search Songs           {clr('7', Color.YELLOW)} Undo Last Delete")
    print(f"\n  {clr('── Playback ──', Color.BLUE, Color.BOLD)}")
    print(f"  {clr('8', Color.YELLOW)} Play Songs")
    print(f"\n  {clr('── Stats & Export ──', Color.BLUE, Color.BOLD)}")
    print(f"  {clr('9', Color.YELLOW)} Playlist Statistics    {clr('T', Color.YELLOW)} Top 5 Most Played")
    print(f"  {clr('E', Color.YELLOW)} Export Playlist to File")
    print(f"\n  {clr('0', Color.YELLOW)} Exit")
    divider()

    ch = input(clr("  Enter choice: ", Color.GREEN)).strip().upper()

    if ch == "1":
        player.create_playlist()

    elif ch == "2":
        player.select_playlist()

    elif ch == "3":
        player.show_playlists()

    elif ch == "4":
        if player.current_playlist:
            player.current_playlist.add_song_from_library()
        else:
            print(clr("  ✗ Select a playlist first.", Color.RED))

    elif ch == "5":
        if player.current_playlist:
            player.current_playlist.list_songs()
        else:
            print(clr("  ✗ Select a playlist first.", Color.RED))

    elif ch == "6":
        player.search_in_playlist()

    elif ch == "7":
        if player.current_playlist:
            player.current_playlist.undo_delete()
        else:
            print(clr("  ✗ Select a playlist first.", Color.RED))

    elif ch == "8":
        if player.current_playlist:
            player.playback.play_flow(player.current_playlist)
        else:
            print(clr("  ✗ Select a playlist first.", Color.RED))

    elif ch == "9":
        if player.current_playlist:
            player.current_playlist.show_stats()
        else:
            print(clr("  ✗ Select a playlist first.", Color.RED))

    elif ch == "T":
        player.top_played()

    elif ch == "E":
        if player.current_playlist:
            player.current_playlist.export_to_file()
        else:
            print(clr("  ✗ Select a playlist first.", Color.RED))

    elif ch == "0":
        banner("  Goodbye! Keep the music playing ♪  ")
        break

    else:
        print(clr("  ✗ Invalid choice.", Color.RED))

    if ch != "0":
        input(clr("\n  Press Enter to continue...", Color.CYAN))
