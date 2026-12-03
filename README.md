# Netflix Movies & TV Shows Analysis

An end-to-end starter project to study the composition and release-era patterns in a historical Netflix catalog snapshot using Python, SQL, and Power BI.

## Business question
How is the catalog distributed across format, genre, country, maturity rating, and release year, and how do Movies compare with TV Shows?

## Dataset and scope
- Source: TidyTuesday's Netflix dataset, credited to Shivam Bansal / Kaggle and collected from Flixable.
- The source describes this snapshot as Netflix titles available **as of 2019**. It is historical and should not be read as the current Netflix catalog.
- The 7,787 row CSV is included at `data/raw/netflix_titles.csv`.
- This data contains catalog metadata, not viewership, revenue, customer behavior, or title performance. Catalog counts cannot answer which content audiences prefer.

## Project files

```text
data/
  raw/netflix_titles.csv
  processed/netflix_titles_clean.csv
  processed/title_country.csv
  processed/title_genre.csv
python/analyze_netflix.py
sql/01_schema.sql
sql/02_analysis_queries.sql
powerbi/POWERBI_GUIDE.md
powerbi/netflix_dashboard.png
requirements.txt
```

## Run the Python analysis

From this project folder:

```powershell
python -m pip install -r requirements.txt
python python/analyze_netflix.py
```

The script standardizes key text fields, parses `date_added`, extracts duration values and units, and generates clean title, country bridge, and genre bridge CSVs. It also renders the dashboard preview PNG.

## SQL

Use `sql/01_schema.sql` for a SQLite-compatible model and `sql/02_analysis_queries.sql` for analysis examples. Import the processed CSVs into `titles`, `title_country`, and `title_genre` using your SQL client's CSV import option. Queries cover type mix, title trends by release year, ratings by type, top countries, and top genres.

## Power BI

Follow `powerbi/POWERBI_GUIDE.md` to load the CSVs, create relationships, and assemble the report. `powerbi/netflix_dashboard.png` is a static preview image of the recommended dashboard layout; it is not a `.pbix` file.

## Suggested interpretation
- Compare counts and shares by `type` to see the catalog's format mix.
- Use the country and genre bridge tables for slicers and category breakdowns. Multi-country and multi-genre titles appear under each matching category, so those bars are title-category assignments and are not additive to the total title count.
- Separate `release_year` (when content was released) from `added_year` (when the source says Netflix added it). Missing `date_added` values remain blank.
- Treat trends as descriptive. The snapshot's collection method and age limit conclusions about Netflix's full historical strategy.
