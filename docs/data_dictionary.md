
# Data Dictionary

## 1. Project Overview

This project investigates artist representation across the
Metropolitan Museum of Art (Met) and Cleveland Museum of Art
collections by integrating artwork records with artist
biographical information from Wikidata.

This data dictionary documents the source datasets, integrated
data structure, analytical outputs, and data quality limitations.

## 2. Source Datasets

| Dataset | Format | Records | Approximate Size |
|---|---|---:|---:|
| Metropolitan Museum of Art | CSV | 503,378 artwork records | 325 MB |
| Cleveland Museum of Art | JSON | 68,819 artwork records | 330 MB |
| Wikidata | JSON | 25,679 query bindings | 17 MB |

The original datasets are stored in `data/raw/`.

The Met and Cleveland datasets are retrieved from Box using
[scripts/download_box.py](../scripts/download_box.py).

The Wikidata dataset is stored in the GitHub repository.

Record counts reflect the preliminary dataset snapshots.

## 3. Metropolitan Museum of Art

**File:** `data/raw/met_artworks.csv`

| Attribute | Data Type | Description |
|---|---|---|
| Object ID | Identifier | Unique identifier for an artwork |
| Title | String | Artwork title |
| Artist Display Name | String | Artist name recorded by the museum |
| Artist Nationality | String | Nationality information associated with the artist |
| Artist Begin Date | Year | Beginning year associated with the artist |
| Artist End Date | Year | Ending year associated with the artist |
| Artist Wikidata URL | URL | Link to the artist's Wikidata entity |
| Object Begin Date | Year | Beginning year associated with the artwork |
| Object End Date | Year | Ending year associated with the artwork |
| Classification | String | Museum artwork classification |

Some artwork records contain multiple creators.
Artist-related fields may contain multiple values.

Acquisition script:
[scripts/acquire_met.py](../scripts/acquire_met.py).

## 4. Cleveland Museum of Art

**File:** `data/raw/cleveland_artworks.json`

| Attribute | Data Type | Description |
|---|---|---|
| id | Identifier | Unique artwork identifier |
| creators | Array of objects | Creator information associated with an artwork |

Creator information is nested within artwork records.
An artwork may have multiple creators or no recorded creator.

Acquisition script:
[scripts/acquire_cleveland.py](../scripts/acquire_cleveland.py).

## 5. Wikidata

**File:** [data/raw/wikidata_artists.json](../data/raw/wikidata_artists.json)

Artist information is retrieved using SPARQL queries based on
Wikidata identifiers extracted from the Met dataset.

The preliminary integration identified 25,679 query bindings
and 19,665 distinct Wikidata identifiers.

The retrieved information supports artist identification
and biographical enrichment, including artist labels,
birth years, death years, and countries of citizenship.

Multiple values may exist for the same Wikidata entity.

Acquisition script:
[scripts/acquire_wikidata.py](../scripts/acquire_wikidata.py).

## 6. Integrated Dataset

**File:** `data/integrated/artwork_artist_integrated.csv`

**Format:** CSV

**Unit of observation:** An artwork-creator association.

The integrated dataset contains artwork and artist information
from both museums, together with available Wikidata attributes.

An artwork may appear in multiple rows when it has multiple
associated creators. Therefore, the number of rows should not
be interpreted as the number of distinct artworks.

The complete integrated dataset is generated locally and is
excluded from GitHub because of its file size.

Generation script:
[scripts/integrate.py](../scripts/integrate.py).

| Field | Logical Data Type | Description |
|---|---|---|
| museum | String | Source museum: met or cleveland |
| artwork_id | Identifier | Artwork identifier within its source museum |
| position | Integer | Creator position within the artwork record |
| n_creators_on_artwork | Integer | Number of creators associated with the artwork |
| role | String | Creator's recorded role in producing the artwork |
| qualifier | String | Additional attribution or creator qualification |
| artist_name | String | Artist name recorded in the integrated data |
| local_artist_id | String | Artist identifier used within the source dataset or processing system |
| unified_artist_id | String | Integrated artist identifier used for entity matching |
| match_status | String | Status of artist identification or matching |
| qid | String | Wikidata entity identifier |
| nationality_museum | String | Nationality recorded by the source museum |
| birth_year_museum | Numeric year | Artist birth year from museum records |
| death_year_museum | Numeric year | Artist death year from museum records |
| object_begin_date | Numeric year | Beginning year associated with artwork creation |
| object_end_date | Numeric year | Ending year associated with artwork creation |
| wd_label | String | Artist label retrieved from Wikidata |
| birth_year_wd | Numeric year | Artist birth year retrieved from Wikidata |
| death_year_wd | Numeric year | Artist death year retrieved from Wikidata |
| wd_countries | String | Country or countries of citizenship retrieved from Wikidata |
| birth_year | Numeric year | Integrated artist birth year |
| death_year | Numeric year | Integrated artist death year |

### 6.1 Identifiers

Artwork identifiers are museum-specific. The combination
of museum and artwork_id identifies an artwork across sources.

The unified_artist_id field supports artist-level aggregation
and cross-museum comparisons.

A Wikidata QID identifies a Wikidata entity. For example,
Q3806459 is an identifier appearing in the integrated data.

### 6.2 Missing Values

Missing attributes may appear as empty CSV cells and may be
interpreted as NaN when loaded into pandas.

Numeric year fields may be represented as floating-point
numbers because of missing values.

Missing values should not be interpreted as zero.

### 6.3 Nationality and Citizenship

Museum-recorded nationality and Wikidata citizenship are
maintained as separate attributes.

These concepts are related but are not necessarily equivalent.
They should not be combined without an explicit mapping rule.

## 7. Analytical Outputs

Analysis script:
[scripts/analyze_data.py](../scripts/analyze_data.py).

### 7.1 Nationality Distribution

**File:** [nationality_distribution.csv](../results/analysis/nationality_distribution.csv)

| Field | Data Type | Description |
|---|---|---|
| museum | String | Source museum |
| nationality | String | Museum-recorded nationality category |
| artist_count | Integer | Number of distinct artist identifiers in the category |
| percentage | Float | Percentage of eligible distinct artists within the museum |

Missing nationality values are classified as Unknown.

Multiple non-missing nationality labels associated with the
same artist are retained as a combined category.

### 7.2 Historical Representation

**File:** [historical_representation.csv](../results/analysis/historical_representation.csv)

| Field | Data Type | Description |
|---|---|---|
| museum | String | Source museum |
| period | String | Historical period based on artwork beginning year |
| nationality | String | Museum-recorded nationality category |
| artist_count | Integer | Number of distinct artist identifiers within the period and category |
| percentage | Float | Percentage of eligible artists within the museum and period |

Historical periods are defined as:

- Before 1500
- 1500-1699
- 1700-1799
- 1800-1899
- 1900-1949
- 1950-1999
- 2000 and later

Records without a usable artwork beginning year are excluded
from this analysis.

An artist may appear in multiple historical periods.

### 7.3 Shared Artists

**File:** [shared_artists.csv](../results/analysis/shared_artists.csv)

| Field | Data Type | Description |
|---|---|---|
| unified_artist_id | String | Integrated artist identifier |
| met | Integer | Number of distinct Met artworks associated with the artist |
| cleveland | Integer | Number of distinct Cleveland artworks associated with the artist |
| artist_name | String | Representative artist name |
| total_artworks | Integer | Combined artwork count across both museums |
| difference_met_minus_cleveland | Integer | Met artwork count minus Cleveland artwork count |

Only confirmed Cleveland matches are eligible for this
cross-museum comparison.

### 7.4 Biographical Completeness

**File:** [biographical_completeness.csv](../results/analysis/biographical_completeness.csv)

| Field | Data Type | Description |
|---|---|---|
| museum | String | Source museum |
| field | String | Biographical attribute being evaluated |
| distinct_artists | Integer | Number of eligible distinct artist identifiers |
| before_pct | Float | Percentage with available museum-recorded values |
| after_pct | Float | Percentage with available integrated values |
| improvement_pp | Float | Change in completeness measured in percentage points |

The evaluated attributes are birth year and death year.

An attribute is considered available for an artist if at least
one associated record contains a non-missing value.

## 8. Visualizations

Visualization script:
[scripts/visualize.py](../scripts/visualize.py).

| Visualization | Description |
|---|---|
| [Nationality Distribution](../results/figures/nationality_distribution.png) | Comparison of the ten largest known nationality categories |
| [Historical Representation](../results/figures/historical_representation.png) | Nationality composition across historical periods |
| [Shared Artists](../results/figures/shared_artists.png) | Artwork counts for the ten shared artists with the largest combined counts |
| [Biographical Completeness](../results/figures/biographical_completeness.png) | Comparison of completeness before and after Wikidata integration |

## 9. Data Quality and Limitations

The project evaluates four dimensions of data quality:

- Accuracy
- Completeness
- Consistency
- Timeliness

Quality assessment script:
[scripts/assess_quality.py](../scripts/assess_quality.py).

Preliminary quality results:
[results/preliminary_quality.csv](../results/preliminary_quality.csv).

Known limitations include:

- Missing artist names and biographical information.
- Inconsistent nationality labels across museum records.
- Non-nationality values, such as Active, appearing in
  nationality-related fields.
- Multiple or conflicting Wikidata biographical values.
- Ambiguous artist matches.
- Potential duplicate creator records.
- Differences between nationality and citizenship.
- Incomplete coverage of museum collections and artists.

Anonymous creator records and records without a usable
unified artist identifier are excluded from the current
analytical workflow.

The current analysis uses preliminary integrated data.
Final cleaning operations and their effects must be confirmed
before the results are treated as final.

## 10. Data Integrity

SHA-256 checksums are used to detect changes to source files.

| Dataset | Verification Status |
|---|---|
| Met | Verified |
| Cleveland | Verified |
| Wikidata | Checksum mismatch under investigation |

The Met and Cleveland datasets have been successfully
downloaded from Box and verified against their recorded
SHA-256 checksums.

The Wikidata discrepancy remains unresolved.

The preliminary workflow can be executed using an explicit
checksum-mismatch override for development purposes.
This does not constitute successful integrity verification.

## 11. Data Provenance and Reproducibility

The workflow connects data retrieval, integrity verification,
quality assessment, integration, analysis, and visualization.

Relevant project documentation:

- [Workflow Orchestrator](../run_all.py)
- [Workflow Documentation](workflow.md)
- [Integration Plan](integration_plan.md)
- [Machine-readable Metadata](../metadata.json)
- [Software Dependencies](../requirements.txt)
- [Project Report](../README.md)

The tested Python version is 3.10.11.

The final workflow must be rerun after the Wikidata integrity
issue and final data cleaning procedures are resolved.
