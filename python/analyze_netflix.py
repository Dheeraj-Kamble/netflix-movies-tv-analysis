from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "netflix_titles.csv"
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "powerbi" / "netflix_dashboard.png"
PROCESSED.mkdir(parents=True, exist_ok=True)

# Load and normalize the historical Netflix catalog snapshot.
df = pd.read_csv(RAW)
df.columns = [c.strip().lower() for c in df.columns]
for col in ["type", "title", "country", "rating", "duration", "listed_in"]:
    if col in df:
        df[col] = df[col].astype("string").str.strip()
df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").astype("Int64")
df["duration_value"] = pd.to_numeric(df["duration"].str.extract(r"(\d+)")[0], errors="coerce")
df["duration_unit"] = df["duration"].str.extract(r"(min|Seasons?)", expand=False).str.lower()
df["added_year"] = df["date_added"].dt.year.astype("Int64")
# Preserve raw descriptive columns; provide explicit missing labels for analysis fields.
for col in ["country", "rating", "listed_in"]:
    df[col] = df[col].fillna("Unknown")
df.to_csv(PROCESSED / "netflix_titles_clean.csv", index=False)

# Bridge tables: one row per title-country / title-genre to support correct slicing in BI.
def bridge(field, out_name, output_col):
    rows = df[["show_id", field]].copy()
    rows[output_col] = rows[field].fillna("Unknown").str.split(",")
    rows = rows.explode(output_col)
    rows[output_col] = rows[output_col].astype("string").str.strip()
    rows = rows[rows[output_col].notna() & (rows[output_col] != "")]
    rows[["show_id", output_col]].drop_duplicates().to_csv(PROCESSED / out_name, index=False)

bridge("country", "title_country.csv", "country")
bridge("listed_in", "title_genre.csv", "genre")

# Dashboard image
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": "#F4F4F5", "axes.labelcolor": "#A1A1AA", "xtick.color": "#A1A1AA", "ytick.color": "#A1A1AA"})
fig = plt.figure(figsize=(16, 10), facecolor="#111114", dpi=150)
fig.text(.045, .945, "NETFLIX  /  CONTENT LIBRARY", color="#E50914", fontsize=11, weight="bold")
fig.text(.045, .895, "Movies & TV Shows | catalog snapshot", color="#FAFAFA", fontsize=25, weight="bold")
fig.text(.955, .92, "ANALYSIS OVERVIEW", color="#A1A1AA", fontsize=9, ha="right", weight="bold")

red, panel, grid, muted = "#E50914", "#1B1B20", "#323239", "#A1A1AA"
# KPI cards
metrics = [
    ("TOTAL TITLES", f"{len(df):,}"),
    ("MOVIES", f"{(df.type == 'Movie').sum():,}"),
    ("TV SHOWS", f"{(df.type == 'TV Show').sum():,}"),
    ("COUNTRIES", f"{df['country'].str.split(',').explode().str.strip().replace('Unknown', pd.NA).nunique():,}"),
]
for i, (label, value) in enumerate(metrics):
    x = .045 + i * .235
    box = FancyBboxPatch((x, .765), .215, .09, boxstyle="round,pad=0.012,rounding_size=0.012", transform=fig.transFigure, fc=panel, ec=panel)
    fig.add_artist(box)
    fig.text(x + .018, .818, label, color=muted, fontsize=8, weight="bold")
    fig.text(x + .018, .778, value, color="#FAFAFA", fontsize=22, weight="bold")

# chart axes helper
def ax(pos, title):
    a = fig.add_axes(pos, facecolor=panel)
    a.set_title(title, loc="left", pad=12, fontsize=11, weight="bold", color="#FAFAFA")
    for spine in a.spines.values(): spine.set_visible(False)
    a.grid(axis="x", color=grid, linewidth=.6, alpha=.7)
    a.set_axisbelow(True)
    return a

# content mix
mix = df["type"].value_counts().reindex(["Movie", "TV Show"], fill_value=0)
a = ax([.055, .49, .27, .22], "CONTENT MIX")
a.barh(["Movies", "TV Shows"], mix.values, color=[red, "#777780"], height=.55)
a.invert_yaxis(); a.set_xlim(0, max(mix.values)*1.18); a.set_xticks([]); a.grid(False)
for y, v in enumerate(mix.values): a.text(v + max(mix.values)*.02, y, f"{v:,}  ·  {v/mix.sum():.0%}", va="center", fontsize=9, color="#E4E4E7")

# Ratings
rating_counts = df["rating"].value_counts().head(8).sort_values()
a = ax([.37, .49, .27, .22], "TOP MATURITY RATINGS")
a.barh(rating_counts.index, rating_counts.values, color="#777780", height=.62)
a.set_xlim(0, rating_counts.max()*1.2); a.set_xlabel("Titles", fontsize=8); a.tick_params(axis="y", labelsize=8); a.tick_params(axis="x", labelsize=7)

# release years
by_year = df.dropna(subset=["release_year"]).groupby(["release_year", "type"]).size().unstack(fill_value=0)
by_year = by_year.loc[(by_year.index >= 1980) & (by_year.index <= 2020)]
a = ax([.685, .49, .26, .22], "TITLES BY RELEASE YEAR")
for t, color in [("Movie", red), ("TV Show", "#777780")]:
    if t in by_year: a.plot(by_year.index, by_year[t], color=color, linewidth=1.8, label=t)
a.legend(frameon=False, fontsize=8, labelcolor="#D4D4D8", loc="upper left"); a.set_xlabel("Release year", fontsize=8); a.tick_params(labelsize=7)

# Genre
# split comma-separated genre labels into bridge rows
genres = df["listed_in"].str.split(",").explode().str.strip()
genre_counts = genres[genres != "Unknown"].value_counts().head(8).sort_values()
a = ax([.055, .14, .43, .27], "MOST COMMON GENRES")
a.barh(genre_counts.index, genre_counts.values, color=red, height=.62)
a.set_xlim(0, genre_counts.max()*1.18); a.set_xlabel("Title-genre assignments", fontsize=8); a.tick_params(axis="y", labelsize=8); a.tick_params(axis="x", labelsize=7)

# Country
countries = df["country"].str.split(",").explode().str.strip()
country_counts = countries[(countries != "Unknown") & (countries != "")].value_counts().head(8).sort_values()
a = ax([.53, .14, .415, .27], "TOP COUNTRIES OF PRODUCTION")
a.barh(country_counts.index, country_counts.values, color="#777780", height=.62)
a.set_xlim(0, country_counts.max()*1.18); a.set_xlabel("Title-country assignments", fontsize=8); a.tick_params(axis="y", labelsize=8); a.tick_params(axis="x", labelsize=7)

fig.text(.045, .055, "Source: TidyTuesday / Kaggle (Flixable collection; catalog described as of 2019). Counts may exceed titles in genre and country charts because titles can have multiple values.", fontsize=7.5, color=muted)
fig.text(.955, .055, "TITLE COUNTS ≠ VIEWING / PERFORMANCE", fontsize=7.5, color=red, ha="right", weight="bold")
fig.savefig(OUT, facecolor=fig.get_facecolor(), bbox_inches="tight")
print(f"Rows: {len(df):,}")
print(f"Movies: {(df.type == 'Movie').sum():,}; TV Shows: {(df.type == 'TV Show').sum():,}")
print(f"Dashboard: {OUT}")
print(f"Clean data: {PROCESSED / 'netflix_titles_clean.csv'}")
