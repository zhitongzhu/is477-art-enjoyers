# Data Dictionary: Integrated Outputs

Produced by [`scripts/integrate.py`](../scripts/integrate.py). Missing values are empty cells. Years are integers, and BCE years are negative.

## `data/integrated/artwork_artist_integrated.csv`

One row per museum × artwork × creator (536,240 rows). This file is git-ignored; run `scripts/integrate.py` to regenerate it. A 2,000-row sample is in [`results/integration/integrated_sample_2000.csv`](../results/integration/integrated_sample_2000.csv).

| Column | Type | Description |
|---|---|---|
| museum | string | `met` or `cleveland` |
| artwork_id | string | Met `Object ID` or Cleveland artwork `id` |
| position | int | Order of the creator on the artwork (0 = first) |
| n_creators_on_artwork | int | Number of creators listed on the artwork |
| role | string | Creator role as given by the museum (e.g. Artist, Designer, printer) |
| qualifier | string | Cleveland attribution qualifier (`after`, `attributed to`, `workshop of`, …); empty for Met |
| artist_name | string | Creator name as published (Cleveland: name parsed from `description`) |
| local_artist_id | string | Source-specific artist key (`wd:Q…`, `met:<name>\|<birth>\|<death>`, `cle:<creator id>`) |
| unified_artist_id | string | Cross-source artist ID; the same person has the same value in both museums |
| match_status | string | Met: `met_qid`, `met_no_qid`, `excluded_anonymous`. Cleveland: `confirmed`, `probable_fuzzy`, `ambiguous`, `unmatched`, `excluded_anonymous` |
| qid | string | Wikidata QID of the artist, if known |
| nationality_museum | string | Nationality as recorded by the museum |
| birth_year_museum / death_year_museum | int | Life years as recorded by the museum (Met `9999` → empty) |
| object_begin_date / object_end_date | int | Artwork date range |
| wd_label | string | English Wikidata label |
| birth_year_wd / death_year_wd | int | Wikidata life years (empty when Wikidata has conflicting values) |
| wd_countries | string | Wikidata countries of citizenship, joined with `; ` |
| birth_year / death_year | int | Enriched value: museum value, or the Wikidata value when the museum value is missing |

## `results/integration/artists_integrated.csv`

One row per unified artist; anonymous creators are excluded.

| Column | Description |
|---|---|
| unified_artist_id, artist_name, qid, wd_label | Identity |
| birth_year, death_year, wd_countries | Enriched biography |
| nationality_met, nationality_cleveland | Nationality as recorded by each museum |
| met_artwork_count, cleveland_artwork_count | **Distinct** artworks per museum |
| cleveland_match_status | How the Cleveland record was linked |
| in_met, in_cleveland, in_both | Presence flags |

## Other files in `results/integration/`

| File | Content |
|---|---|
| `match_summary.json` | All counts from the run |
| `met_artists.csv` | One row per Met artist key, with name variants and life years |
| `met_wikidata_links.csv` | Met ↔ Wikidata links with `link_status` |
| `met_duplicate_records_merged.csv` | Met no-QID records merged into a QID record |
| `cleveland_artists.csv` | One row per Cleveland creator ID, with `internal_date_conflict` |
| `cleveland_matches.csv` | One row per Cleveland creator: `match_status`, `reason`, `matched_entity_id`, `fuzzy_score` |
| `cleveland_{confirmed,probable_fuzzy,ambiguous,unmatched}.csv` | The same rows, split by status |
| `cleveland_match_candidates.csv` | Every candidate considered, with its evidence (`birth_agree`, `death_agree`, `verdict`) |
| `cleveland_possible_duplicate_creators.csv` | Cleveland creator IDs linked to the same person |
| `manual_review_sample.csv` | Fixed review sample with blank verdict columns |
| `post_integration_quality.csv` | Post-integration quality metrics (from `assess_integration.py`) |