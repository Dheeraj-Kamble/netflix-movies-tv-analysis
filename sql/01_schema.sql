-- SQLite-compatible analytical model.
-- Import data/processed/netflix_titles_clean.csv into `titles` and the bridge
-- CSVs into `title_country` and `title_genre` after running analyze_netflix.py.

CREATE TABLE IF NOT EXISTS titles (
    show_id TEXT PRIMARY KEY,
    type TEXT NOT NULL,
    title TEXT NOT NULL,
    director TEXT,
    cast TEXT,
    country TEXT,
    date_added TEXT,
    release_year INTEGER,
    rating TEXT,
    duration TEXT,
    duration_value INTEGER,
    duration_unit TEXT,
    listed_in TEXT,
    description TEXT,
    added_year INTEGER
);

CREATE TABLE IF NOT EXISTS title_country (
    show_id TEXT NOT NULL,
    country TEXT NOT NULL,
    FOREIGN KEY (show_id) REFERENCES titles(show_id)
);

CREATE TABLE IF NOT EXISTS title_genre (
    show_id TEXT NOT NULL,
    genre TEXT NOT NULL,
    FOREIGN KEY (show_id) REFERENCES titles(show_id)
);

CREATE INDEX IF NOT EXISTS idx_titles_type ON titles(type);
CREATE INDEX IF NOT EXISTS idx_titles_release_year ON titles(release_year);
CREATE INDEX IF NOT EXISTS idx_titles_rating ON titles(rating);
CREATE INDEX IF NOT EXISTS idx_title_country_country ON title_country(country);
CREATE INDEX IF NOT EXISTS idx_title_genre_genre ON title_genre(genre);
