"""SQLite persistence layer (ERD from Lab 9)."""
import hashlib
import os
import re
import sqlite3
import sys
from models import Film, Review, TVShow

def app_folder():

    """Folder of the app: next to Streamy.exe when packaged, else next to this file."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(app_folder(), "streamy.db")
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS titles (
    title_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('film', 'tv show')),
    release_year INTEGER,
    duration_minutes INTEGER DEFAULT 0,
    trailer TEXT DEFAULT '',
    poster TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS genres (
    genre_id INTEGER PRIMARY KEY AUTOINCREMENT,
    genre_name TEXT UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS title_genres (
    title_id INTEGER REFERENCES titles(title_id) ON DELETE CASCADE,
    genre_id INTEGER REFERENCES genres(genre_id),
    PRIMARY KEY (title_id, genre_id)
);
CREATE TABLE IF NOT EXISTS seasons (
    season_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title_id INTEGER REFERENCES titles(title_id) ON DELETE CASCADE,
    season_number INTEGER
);
CREATE TABLE IF NOT EXISTS episodes (
    episode_id INTEGER PRIMARY KEY AUTOINCREMENT,
    season_id INTEGER REFERENCES seasons(season_id) ON DELETE CASCADE,
    episode_title TEXT,
    duration_minutes INTEGER
);
CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title_id INTEGER REFERENCES titles(title_id) ON DELETE CASCADE,
    author TEXT,
    rating_stars INTEGER CHECK (rating_stars BETWEEN 1 AND 5),
    review_text TEXT
);
"""
DEMO_TITLES = [
    # (name, kind, year, genre, duration, seasons, reviews)
    ("Inception", "film", 2010, "Sci-Fi", 148, 0,[(5, "Mind-blowing plot, I watched it twice.", "lea_cinephile"), (4, "Great visuals, a bit long in the middle.", "tomis_r")]),
    ("Interstellar", "film", 2014, "Sci-Fi", 169, 0, [(5, "The soundtrack is incredible.", "Joska")]),
    ("The Grand Budapest Hotel", "film", 2014, "Comedy", 99, 0, [(4, "Funny and beautiful.", "Punkinox")]),
    ("Parasite", "film", 2019, "Thriller", 132, 0, [(5, "A masterpiece.", "Wisdon N")]),
    ("Dune", "film", 2021, "Sci-Fi", 155, 0, [(4, "Epic world-building.", "Hairycrackers")]),
    ("Breaking Bad", "tv show", 2008, "Drama", 0, 5, [(5, "Best series ever made.", "Pretty 31")]),
    ("Stranger Things", "tv show", 2016, "Sci-Fi", 0, 4, [(4, "Great 80s vibe.", "kcorreia04")]),
    ("The Office", "tv show", 2005, "Comedy", 0, 9, [(4, "Always makes me laugh.", "code_cousins")]),
    ("Dark", "tv show", 2017, "Mystery", 0, 3, [(5, "Complex but brilliant.", "Hardisk")]),
    ("Sherlock", "tv show", 2010, "Crime", 0, 4, [(4, "Clever and fastpaced.", "Minipouss")]),
    ("The Room", "film", 2003, "Drama", 99, 0, [(1, "So bad it's almost funny.", "maxime.drn"), (2, "Terrible acting, iconic lines.", "sarahh_33")]),
    ("Cats", "film", 2019, "Musical", 110, 0, [(1, "The CGI gave me nightmares.", "juju_lmt"), (1, "Why does this exist?", "kevin.prt")]),
    ("Catwoman", "film", 2004, "Action", 104, 0, [(1, "Nothing to do with the comics.", "nathan_bzh"), (2, "Halle Berry deserved better.", "ines.mrc")]),
    ("Batman & Robin", "film", 1997, "Action", 125, 0, [(2, "Too many ice puns.", "thomas_rvl"), (1, "Nipples on the batsuit. Enough said.", "loulou_92")]),
    ("Dragonball Evolution", "film", 2009, "Action", 85, 0, [(1, "Fans deserved better.", "hugo.dbz"), (1, "Goku in high school?? No.", "yanis_77")]),
    ("Morbius", "film", 2022, "Action", 104, 0, [(2, "It's Morbin' time... sadly.", "clem.vdl"), (1, "Forgot it the next day.", "antoine_gtr")]),
    ("Inhumans", "tv show", 2017, "Sci-Fi", 0, 1, [(1, "Cancelled for a reason.", "lea.fnt"), (2, "The dog was the best actor.", "mehdi_31")]),
    ("Iron Fist", "tv show", 2017, "Action", 0, 2, [(2, "Weakest Marvel Netflix show.", "quentin.lbr"), (2, "The fights are so slow.", "emma_gss")]),
    ("Velma", "tv show", 2023, "Comedy", 0, 2, [(1, "Not the Scooby-Doo I grew up with.", "pauline.cht"), (1, "Not funny at all.", "romain_dlc")]),
    ("The Idol", "tv show", 2023, "Drama", 0, 1, [(1, "Uncomfortable and empty.", "chloe.brd"), (2, "Great music, awful story.", "lucas_mtn")]),
    ("Oppenheimer", "film", 2023, "Thriller", 180, 0, [(5, "Stunning and intense.", "lea_cinephile"), (4, "Long but powerful.", "tomis_r")]),
]

def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Create the tables and insert demo data the first time."""
    with connect() as conn:
        conn.executescript(SCHEMA)
        # Add the poster column to databases created before this feature
        columns = [row[1] for row in conn.execute("PRAGMA table_info(titles)")]
        if "poster" not in columns: 
            conn.execute("ALTER TABLE titles ADD COLUMN poster TEXT DEFAULT ''")
            for name, *_ in DEMO_TITLES:
                conn.execute("UPDATE titles SET poster = ? WHERE name = ?", (poster_file(name), name))
        conn.execute("UPDATE titles SET trailer = '' WHERE trailer = 'videos/trailer.mp4'")
        # Give the demo reviews of older databases their real authors
        for *_, demo_reviews in DEMO_TITLES:
            for rating, text, author in demo_reviews:
                conn.execute("UPDATE reviews SET author = ? WHERE author = 'viewer' AND review_text = ?", (author, text))
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                         ("viewer", hash_password("streamy123")))
        if conn.execute("SELECT COUNT(*) FROM titles").fetchone()[0] == 0:
            for name, kind, year, genre, duration, seasons, reviews in DEMO_TITLES:

                title_id = _insert_title(conn, name, kind, year, genre, duration, "", poster_file(name))
                for s in range(1, seasons + 1):
                    cur = conn.execute("INSERT INTO seasons (title_id, season_number) VALUES (?, ?)", (title_id, s))
                    for e in range(1, 9):
                        conn.execute("INSERT INTO episodes (season_id, episode_title, duration_minutes) VALUES (?, ?, ?)", (cur.lastrowid, f"Episode {e}", 45))
                for rating, text, author in reviews:
                    conn.execute("INSERT INTO reviews (title_id, author, rating_stars, review_text) VALUES (?, ?, ?, ?)", (title_id, author, rating, text))

def slugify(name):
    """'The Office' -> 'the_office', 'Batman & Robin' -> 'batman_robin'"""
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")

def poster_file(name):
    """Default poster path of a demo title, e.g. 'The Office' -> posters/the_office.jpg"""
    return f"posters/{slugify(name)}.jpg"

def video_folders():
    """Folders searched for trailers: videos/ next to the app, plus dist/videos/
    when running from source (so the videos are not duplicated)."""
    folders = [os.path.join(app_folder(), "videos")]
    if not getattr(sys, "frozen", False):
        folders.append(os.path.join(app_folder(), "dist", "videos"))
    return folders

def find_trailer(title):
    """Trailer of a title: the file chosen when it was added, else videos/<name>.mp4"""
    if title.trailer:
        full = title.trailer if os.path.isabs(title.trailer) else os.path.join(app_folder(), title.trailer)
        if os.path.exists(full):
            return full
    for folder in video_folders():
        for ext in (".mp4", ".mov", ".mkv", ".avi"):
            full = os.path.join(folder, slugify(title.name) + ext)
            if os.path.exists(full):
                return full
    return None

def _insert_title(conn, name, kind, year, genre, duration, trailer, poster=""):
    cur = conn.execute(
        "INSERT INTO titles (name, kind, release_year, duration_minutes, trailer, poster) VALUES (?, ?, ?, ?, ?, ?)", (name, kind, year, duration, trailer, poster))
    title_id = cur.lastrowid
    conn.execute("INSERT OR IGNORE INTO genres (genre_name) VALUES (?)", 
(genre,))
    genre_id = conn.execute("SELECT genre_id FROM genres WHERE genre_name = ?", (genre,)).fetchone()[0]
    conn.execute("INSERT INTO title_genres (title_id, genre_id) VALUES (?, ?)", (title_id, genre_id))
    return title_id

# ---------- Users ----------
def check_login(username, password):

    """Return True if the username/password pair is valid."""
    with connect() as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE username = ?", (username,)).fetchone()
    return row is not None and row[0] == hash_password(password)

# ---------- Titles ----------
def get_titles():
    """Load every title as Film / TVShow objects, with their reviews and seasons."""
    query = """
        SELECT t.title_id, t.name, t.kind, t.release_year, t.duration_minutes, t.trailer, COALESCE(g.genre_name, ''), t.poster
        FROM titles t
        LEFT JOIN title_genres tg ON tg.title_id = t.title_id
        LEFT JOIN genres g ON g.genre_id = tg.genre_id
        ORDER BY t.title_id
    """
    titles = []
    with connect() as conn:
        for tid, name, kind, year, duration, trailer, genre, poster in conn.execute(query).fetchall():
            if kind == "film":
                title = Film(name, year, genre, duration, trailer, tid)
            else:

                title = TVShow(name, year, genre, trailer, tid)
                for (season_id,) in conn.execute("SELECT season_id FROM seasons WHERE title_id = ? ORDER BY season_number", (tid,)):
                    season = title.add_season()
                    for ep_title, ep_duration in conn.execute("SELECT episode_title, duration_minutes FROM episodes WHERE season_id = ?", (season_id,)):
                        season.add_episode(ep_title, ep_duration)
            title.poster = poster or ""
            for rid, author, rating, text in conn.execute("SELECT review_id, author, rating_stars, review_text FROM reviews WHERE title_id = ? ORDER BY review_id DESC", (tid,)):
                title.add_review(Review(rating, text, author, rid))
            titles.append(title)
    return titles

def add_title(name, kind, year, genre, duration=0, seasons=0, trailer="", poster=""):
    with connect() as conn:
        title_id = _insert_title(conn, name, kind, year, genre, duration, trailer, poster)
        for s in range(1, seasons + 1):
            conn.execute("INSERT INTO seasons (title_id, season_number) VALUES (?, ?)", (title_id, s))
    return title_id

def delete_title(title_id):

    with connect() as conn:
        conn.execute("DELETE FROM titles WHERE title_id = ?", (title_id,))

# ---------- Reviews ----------
def add_review(title_id, rating, text, author="viewer"):
    with connect() as conn:
        conn.execute("INSERT INTO reviews (title_id, author, rating_stars, review_text) VALUES (?, ?, ?, ?)", (title_id, author, rating, text))

def delete_review(review_id):
    with connect() as conn:
        conn.execute("DELETE FROM reviews WHERE review_id = ?", (review_id,))

def create_user(username, password):
    if len(username) < 3:
        return "Pseudo: 3 characters min."
    if len(password) < 4:
        return "Password: 4 characters min."
    try:
        with connect() as conn:
            conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, hash_password(password)))
    except sqlite3.IntegrityError:
        return "This pseudo is already taken."
    return None

if __name__ == "__main__":
    init_db()
    for t in get_titles():
        print(f"{t.title_id:>2}. {t.name:<26} {t.summary():<45} avg {t.average_rating()}")
    print("Login viewer/streamy123 ->", check_login("viewer", "streamy123"))
    print("Login viewer/wrong      ->", check_login("viewer", "wrong"))