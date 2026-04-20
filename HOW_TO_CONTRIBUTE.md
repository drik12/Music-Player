# How to Contribute

Thank you for wanting to improve the Music Player!  
This guide explains everything you need to know to contribute, even if you are new to GitHub.

---

## Ways You Can Contribute

- **Add new songs** to the library
- **Fix bugs** (wrong behaviour, crashes, typos in lyrics)
- **Improve the UI** (new colour schemes, better menus)
- **Add new features** (playlists saved to a file, sorting, etc.)
- **Improve documentation** (clearer explanations, fix typos)

---

## Step-by-Step: Your First Contribution

### 1. Fork the repository

Go to https://github.com/drik12/Music-Player and click the **Fork** button in the top-right corner.  
This creates your own personal copy of the project.

### 2. Clone your fork

```bash
git clone https://github.com/<your-username>/Music-Player.git
cd Music-Player
```

### 3. Create a new branch

Always work on a new branch, not directly on `main`:

```bash
git checkout -b add-new-songs
```

Name your branch something descriptive like `add-new-songs`, `fix-undo-bug`, or `improve-stats`.

### 4. Make your changes

Open `music_player.py` in any text editor (VS Code is recommended) and make your changes.

### 5. Test your changes

Run the program and check that it still works correctly:

```bash
python music_player.py
```

Walk through the features you changed to confirm nothing is broken.

### 6. Commit your changes

```bash
git add music_player.py
git commit -m "Add 3 new Tamil songs to SONG_LIBRARY"
```

Write a short, clear commit message that describes **what** you changed.

### 7. Push and open a Pull Request

```bash
git push origin add-new-songs
```

Then go to your fork on GitHub and click **"Compare & Pull Request"**.  
Write a short description of what you changed and why.

---

## Adding a New Song (Quick Guide)

Find the `SONG_LIBRARY` dictionary in `music_player.py` (look for the `# MEMBER 4` comment).

Add your song at the bottom of the dictionary, before the closing `}`:

```python
"Your Song Title": ("Artist Name", """First line of lyrics
Second line of lyrics
Third line of lyrics"""),
```

Rules:
- The title must be **unique** (no two songs with the same name).
- Keep the `"""triple quote"""` format for lyrics — it preserves line breaks.
- Use a comma `,` after the closing `"""` and `)`.

---

## Code Style Guidelines

- Keep all code in the **single file** `music_player.py` — do not split into multiple files.
- Keep the **Member 1–5 section comments** (`# MEMBER 1 – SONG NODE` etc.) intact.
- Add a docstring to any new function or method you write (see existing docstrings as examples).
- Keep lines under **100 characters** wide where possible.
- Use **4 spaces** for indentation (not tabs).

---

## Reporting a Bug

Open an **Issue** on GitHub:  
https://github.com/drik12/Music-Player/issues

Include:
1. What you were doing when the bug happened.
2. What you expected to happen.
3. What actually happened (paste the error message if there is one).
4. Your Python version (`python --version`).
