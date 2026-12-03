# Power BI report guide

## Load the model
1. Run `python python/analyze_netflix.py` from the project root.
2. In Power BI Desktop choose **Get data → Text/CSV** and load:
   - `data/processed/netflix_titles_clean.csv` as `Titles`
   - `data/processed/title_genre.csv` as `TitleGenre`
   - `data/processed/title_country.csv` as `TitleCountry`
3. In Power Query set `release_year`, `duration_value`, and `added_year` to Whole number; `date_added` to Date; and keep `show_id` as Text.
4. In Model view create one-to-many relationships from `Titles[show_id]` to each bridge's `[show_id]`, with single-direction filtering from Titles to bridge tables.

## Suggested measures (DAX)

```DAX
Title Count = DISTINCTCOUNT(Titles[show_id])
Movie Count = CALCULATE([Title Count], Titles[type] = "Movie")
TV Show Count = CALCULATE([Title Count], Titles[type] = "TV Show")
Movie Share = DIVIDE([Movie Count], [Title Count])
TV Show Share = DIVIDE([TV Show Count], [Title Count])
```

Format shares as percentages. Use distinct title count for genre and country charts so titles with multiple tags aren't double-counted within a category.

## Page layout
- **Top cards:** Title Count, Movie Count, TV Show Count, Movie Share.
- **Format mix:** clustered bar by `type` with title count and share.
- **Release trend:** line chart with `release_year` on the axis, `type` as legend, and distinct title count as values. Exclude null years; consider focusing the axis from 1980 onward for readability.
- **Genres:** bar chart using `TitleGenre[genre]`, distinct title count; sort descending and show top 10.
- **Countries:** bar chart using `TitleCountry[country]`, distinct title count; sort descending and show top 10.
- **Ratings:** stacked bar by `rating` and `type`.
- **Slicers:** `type`, `release_year`, `rating`, plus genre and country as needed.

## Modeling notes
- A title can belong to multiple countries and genres. Bridge-table visuals count a title once in each matching category, so category totals can exceed total titles.
- `release_year` means release year. `added_year` comes from `date_added`, the catalog addition date.
- Do not label catalog counts as popularity or demand. The dataset has no viewing, completion, subscriber, or revenue measures.
- The included PNG is a preview of a report layout; recreate it in Power BI Desktop to produce an interactive `.pbix`.
