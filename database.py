"""SQLite persistence layer (ERD from Lab 9)."""
import hashlib
import os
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
    ("Inception", "film", 2010, "Sci-Fi", 148, 0,[(5, "Mind-blowing plot, I watched it twice."), (4, "Great visuals, a bit long in the middle.")]),
    ("Interstellar", "film", 2014, "Sci-Fi", 169, 0, [(5, "The soundtrack is incredible.")]),
    ("The Grand Budapest Hotel", "film", 2014, "Comedy", 99, 0, [(4, "Funny and beautiful.")]),
    ("Parasite", "film", 2019, "Thriller", 132, 0, [(5, "A masterpiece.")]),
    ("Dune", "film", 2021, "Sci-Fi", 155, 0, [(4, "Epic world-building.")]),
    ("Breaking Bad", "tv show", 2008, "Drama", 0, 5, [(5, "Best series ever made.")]),
    ("Stranger Things", "tv show", 2016, "Sci-Fi", 0, 4, [(4, "Great 80s vibe.")]),
    ("The Office", "tv show", 2005, "Comedy", 0, 9, [(4, "Always makes me laugh.")]),
    ("Dark", "tv show", 2017, "Mystery", 0, 3, [(5, "Complex but brilliant.")]),
    ("Sherlock", "tv show", 2010, "Crime", 0, 4, [(4, "Clever and fastpaced.")]),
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
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                         ("viewer", hash_password("streamy123")))
        if conn.execute("SELECT COUNT(*) FROM titles").fetchone()[0] == 0:
            for name, kind, year, genre, duration, seasons, reviews in DEMO_TITLES:

                title_id = _insert_title(conn, name, kind, year, genre, duration, "videos/trailer.mp4", poster_file(name))
                for s in range(1, seasons + 1):
                    cur = conn.execute("INSERT INTO seasons (title_id, season_number) VALUES (?, ?)", (title_id, s))
                    for e in range(1, 9):
                        conn.execute("INSERT INTO episodes (season_id, episode_title, duration_minutes) VALUES (?, ?, ?)", (cur.lastrowid, f"Episode {e}", 45))
                for rating, text in reviews:
                    conn.execute("INSERT INTO reviews (title_id, author, rating_stars, review_text) VALUES (?, ?, ?, ?)", (title_id, "viewer", rating, text))

def poster_file(name):
    """Default poster path of a demo title, e.g. 'The Office' -> posters/the_office.jpg"""
    slug = "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_")
    return f"posters/{slug}.jpg"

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

if __name__ == "__main__":
    init_db()
    for t in get_titles():
        print(f"{t.title_id:>2}. {t.name:<26} {t.summary():<45} avg {t.average_rating()}")
    print("Login viewer/streamy123 ->", check_login("viewer", "streamy123"))
    print("Login viewer/wrong      ->", check_login("viewer", "wrong"))