-- 1. Catalog size and format share
SELECT type, COUNT(*) AS title_count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM titles), 1) AS pct_of_catalog
FROM titles
GROUP BY type
ORDER BY title_count DESC;

-- 2. Movie vs TV Show counts by release year
SELECT release_year, type, COUNT(*) AS title_count
FROM titles
WHERE release_year IS NOT NULL
GROUP BY release_year, type
ORDER BY release_year, type;

-- 3. Most common maturity ratings, split by format
SELECT type, COALESCE(NULLIF(rating, ''), 'Unknown') AS rating,
       COUNT(*) AS title_count
FROM titles
GROUP BY type, COALESCE(NULLIF(rating, ''), 'Unknown')
ORDER BY type, title_count DESC;

-- 4. Top 10 production countries (one title may count for multiple countries)
SELECT country, COUNT(DISTINCT show_id) AS title_count
FROM title_country
WHERE country <> 'Unknown' AND country <> ''
GROUP BY country
ORDER BY title_count DESC
LIMIT 10;

-- 5. Top 10 genres (one title may count for multiple genres)
SELECT genre, COUNT(DISTINCT show_id) AS title_count
FROM title_genre
WHERE genre <> 'Unknown' AND genre <> ''
GROUP BY genre
ORDER BY title_count DESC
LIMIT 10;

-- 6. Catalog additions by year and format. This is source metadata, not release year.
SELECT added_year, type, COUNT(*) AS title_count
FROM titles
WHERE added_year IS NOT NULL
GROUP BY added_year, type
ORDER BY added_year, type;

-- 7. Typical duration values; compare within format because Movies use minutes
-- while TV Shows use seasons.
SELECT type, duration_unit, ROUND(AVG(duration_value), 1) AS avg_duration_value,
       COUNT(duration_value) AS titles_with_duration
FROM titles
WHERE duration_value IS NOT NULL
GROUP BY type, duration_unit
ORDER BY type, duration_unit;
