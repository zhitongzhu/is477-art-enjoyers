# Exploring Artist Representation in Museum Collections

## Contributors
**Zhitong: Data integration and record linkage**

- Designed the integration schema and linkage keys.

- Wrote `scripts/integrate.py`, covering QID linkage, exact and fuzzy record linkage, duplicate handling, and the integrated tables.

- Wrote `scripts/assess_integration.py` for the post-integration quality assessment.

- Documented the matching rules and data dictionary.

**Jared: Data Profile**

- Acquired and organized datasets from the Metropolitan Museum of Art, Cleveland Museum of Art, and Wikidata.

- Developed scripts/acquire_met.py, scripts/acquire_cleveland.py, and scripts/acquire_wikidata.py to retrieve source data.

- Implemented automated Box downloads for large datasets and SHA-256 checksum verification to ensure data integrity.

- Documented dataset sources, formats, licensing, storage, and acquisition challenges in docs/data_sources.md.

- Tested the acquisition and verification processes alongside the integration and post-integration quality assessment scripts.
  
**Bernice: Data Quality Assessment and Cleaning:**

- Assessed all three datasets across accuracy, completeness, consistency, and timeliness.

- Developed scripts for data cleaning, quality reassessment, and before-and-after quality comparison.

- Updated `run_all.py` to incorporate source-level cleaning before integration and successfully tested the complete workflow.

- Documented quality findings, cleaning procedures, and remaining limitations in `README.md`, `docs/data_cleaning.md`, and `docs/workflow.md`.

**Tongxin: Workflow Automation, Analysis, and Documentation**

- Developed `run_all.py`, which runs every stage of the workflow in order, from the Box download to the visualizations.

- Wrote `scripts/analyze_data.py` and `scripts/visualize.py` for the four research questions and their charts.

- Wrote the Findings section and maintained the workflow documentation (`docs/workflow.md`) and data dictionary (`docs/data_dictionary.md`).

## Summary

Museums decide which artists the public sees and their collection records shape how art history is studied. This project asks how artists from different national and historical backgrounds are represented in two major American art museums, the Metropolitan Museum of Art (the Met) and the Cleveland Museum of Art, and how much an open knowledge base, Wikidata, can improve the biographical information behind those collections.

We combine three public CC0-licensed sources. The Met's open access collection file has 503,378 artwork records. Cleveland's open access file has 68,819 artwork records with nested creator information. A Wikidata extract describes 19,665 artists with birth dates, death dates, and countries of citizenship. The museums record artist names, nationalities, and life dates in different formats and with different identifiers so answering our questions required the full curation chain taught in this course rather than a simple join.

Our research questions are:

1. How does the distribution of artists by nationality differ between the Met and the Cleveland Museum of Art?

2. How does the representation of artists from different nationalities vary across historical time periods?

3. Which artists appear in both collections, and how does the number of their artworks differ between the museums?

4. How complete and consistent is artist information across the museum datasets, and how much can Wikidata improve it?

The workflow is automated by a single orchestrator, [`run_all.py`](run_all.py) which runs ten single purpose scripts in order. It downloads the two large museum files from a shared Box folder and verifies all three datasets against SHA-256 checksums. It then assesses the quality of each source on accuracy, completeness, consistency and timeliness, and cleans the data. Placeholder and impossible dates become missing values, date formats are standardized, and timing conflicts are flagged rather than deleted. The cleaned files are integrated at the artist level by record linkage. Met artists are linked to Wikidata through their Wikidata identifiers, and Cleveland creators, who have no shared identifier, are matched on standardized name plus birth and death year, with a fuzzy name stage for spelling variants. A post integration quality assessment checks the result and the final scripts compute the analysis and draw four charts.

Integration produced 536,240 artwork creator links, 62,450 distinct Met artists and 9,064 distinct Cleveland artists. The checks show the integration is sound. The integrated table has exactly as many rows as the source links, no artwork creator key is duplicated, linked Met and Wikidata records agree on birth year within two years in 91.1% of cases, and all 71 hand checked links were correct.

The main findings are:

- **Nationality:** American artists are the largest known group in both museums, 23.97% of Met artists and 33.98% of Cleveland artists. British artists are better represented at the Met (14.93% vs 8.08%), while Cleveland has higher shares of Japanese and Chinese artists.

- **Time periods:** Italian artists lead in 1500–1699, British artists lead at the Met and French artists at Cleveland in the 1700s, and American artists dominate after 1950, reaching about 60% of Cleveland's artists.

- **Shared artists:** 3,526 artists appear in both collections, often with very different depth. Walker Evans has 7,888 artworks at the Met but 8 at Cleveland.

- **Wikidata enrichment:** gains were modest. Met birth year completeness rose from 76.13% to 76.65%, Cleveland saw no gain in life years, and citizenship was added for 27.6% of Met and 34.0% of Cleveland artists.

The largest limitation is that our Wikidata extract was seeded from Met identifiers, so 4,633 Cleveland creators remain unmatched. These results describe the collection records we analyzed, not the museums' full acquisition histories or the artists' actual identities.

## Data Profile

This project integrates three datasets acquired from the Metropolitan Museum of Art (Met), Cleveland Museum of Art, and Wikidata. Python acquisition scripts were developed in order to retrieve and organize the datasets while also preserving their original formats.

#### Metropolitan Museum of Art

The Met dataset was acquired through the official [Met Open Access repository](https://github.com/metmuseum/openaccess) using `scripts/acquire_met.py`. The dataset contains 503,378 artwork records with 54 attributes, including artwork information, artist names, nationalities, biographical dates, and Wikidata identifiers. The official bulk CSV was used to obtain collection-wide metadata and the dataset is approximately 325 MB and is stored as `data/raw/met_artworks.csv`.

#### Cleveland Museum of Art

The Cleveland dataset was acquired through the [Cleveland Museum Open Access repository](https://github.com/ClevelandMuseumArt/openaccess) using `scripts/acquire_cleveland.py`. The dataset contains 68,819 artwork records with artwork metadata and nested creator information, including artist names, birth and death years, and biographical descriptions. An initial attempt to acquire records through API pagination ended up in duplicate artwork identifiers. In order to address this issue, we decided to switch to the official bulk JSON dataset, which contained 68,819 unique artwork IDs. The dataset is approximately 330 MB and is stored as `data/raw/cleveland_artworks.json`.

#### Wikidata

Artist information was acquired through the [Wikidata Query Service](https://query.wikidata.org/) using SPARQL queries implemented in `scripts/acquire_wikidata.py`. The queries used artist identifiers from the Met dataset in order to retrieve artist names, birth and death dates, and countries of citizenship. Because the queries were based on Met identifiers, artists appearing exclusively in Cleveland may not be properly represented. This creates a limitation in the coverage of artist biographical information across the two museums. The dataset is approximately 17 MB and is stored as `data/raw/wikidata_artists.json`.

### Data Storage

The two museum datasets used exceeds GitHub's file size limit and are stored in the team's [shared Box folder](https://uofi.app.box.com/folder/439406075201). The smaller Wikidata dataset is stored directly in the GitHub repository and automated retrieval allows the museum datasets to be downloaded directly into `data/raw/`, which removes the need to manually download files from Box.

### Data Integrity Verification

SHA-256 checksums were generated for all three datasets during acquisition. The verification script, `scripts/verify_integrity.py`, calculates each dataset's checksum and compares it against its recorded value to ensure that the original files remain unchanged. All 3 datasets successfully passed SHA-256 integrity verification and the automated Box downloads were also tested by removing the local museum datasets and retrieving new copies. Both downloaded files matched their original checksums, demonstrating that the acquisition and retrieval processes are reproducible.

### Reproducibility

The original dataset snapshots can be verified from the repository root using `python scripts/verify_integrity.py`. The complete automated workflow can be also be executed using `python run_all.py`. The workflow retrieves the  datasets from Box, verifies the data integrity, and performs the preliminary quality assessment, data cleaning, quality reassessment, integration, analysis, and visualization. For any additional information about acquisition methods, licensing, and known limitations, see [Data Sources and Acquisition Documentation](docs/data_sources.md).

## Data Quality
### Pre-integration Quality Assessment
Before integration, we evaluated the Metropolitian Museum of Art (MET), Cleveland Museum of Art, and the Wikidata datasets over 4 data quality factors (Completeness, Accuracy, Consistency, and Timeliness). Our assessment was conducted used scripts/assess_quality.py.

#### Completeness:
Out of the 503,378 MET artworks that we analyzed, about 39.7% were missing artist names, 45.4% missing artist nationalities, and 53.1% were missing artist Wikidata URLS. Out of the 68,819 Cleveland artworks, about 29.2% didn't contain any creator information. Among the 57,045 artist entries, about 17.5% were missing birth years and 26.4% were missing death years. Wikidata contained 25,679 binding rows which represents 19,665 unique artists who are missing birth and death dates, citizenship information. These results show the potential of integrating the datasets to improve information completeness.

#### Accuracy:
We found that there were 1,774 incomprehensible data entries in the MET dataset, 1 in Cleveland, and 188 in Wikidata. In addition, 12 Cleveland creator entries and 16 Wikidata binding rows contained misinformation such as death years that preceded birth years. Checking this information identified any potential accuracy issues as opposed to verifying the historical information.

#### Consistency:
The Wikidata contained no duplicate binding rows and neither of the museum datasets contained any duplicate artwork identifiers before cleaning. However, the MET dataset did have inconsistent date formats. Wikidata did have 808 artists with conflicting birth years and 446 with conflicting death years. Additional identity consistency issues found during integration was 53 individuals associated with multiple Cleveland creator IDs and issues with MET Constituent IDs. 

#### Timeliness:
Cleveland's available record updates range from May 1, 2026 to November 18, 2026. There was a median of 194 days since the most recent update. Only 75 records were found missing or having incomprehensible information. We could not verify any reliable source update dates for the Wikidata and MET datasets.

#### Integration Feasibility:
While there were missing values and inconsistencies, integration is feasible because the datasets have usable information that support record linkage. Wikidata identifiers provide a basis for direct matching and when unavailable, artist names and biographical information can be used. We believe that standardizing date formats and addressing missing values before integration can improve the feasibility. However, any ambiguous identities and conflicting information should be treated with caution. Our detailed assessment results can be found in results/preliminary_quality.csv

### Post-integration quality assessment

[`scripts/assess_integration.py`](scripts/assess_integration.py) measures the integrated data on all four dimensions. It writes [`results/integration/post_integration_quality.csv`](results/integration/post_integration_quality.csv).

- **Accuracy.** Linked records agree on attributes that were not all used for linking

  - For Met artists linked to Wikidata by QID, birth years agree exactly in 86.7% of cases and within 2 years in 91.1% (n = 17,927). Death years agree within 2 years in 92.2% (n = 16,469).

  - The 2,316 links whose dates disagree beyond 2 years keep their link because the QID is authoritative and are flagged.

  - For artists found in both museums, the two museums give the same birth year in 92.8% of cases (n = 3,521).

  - A manual spot check found 25/25 confirmed matches and 46/46 fuzzy matches to be the same person.

- **Completeness.**

  - After integration, 64.3% of Met artwork creator links and 56.7% of Cleveland links carry a Wikidata QID.

  - Wikidata adds citizenship for 27.6% of Met artists and 34.0% of Cleveland artists.

  - It raises Met birth year completeness from 76.1% to 76.7% and death year completeness from 69.5% to 70.1%.

  - 39.3% of named Cleveland creators are linked, 4,633 remain unmatched, mostly artists held only by Cleveland.

- **Consistency.**

  - The integrated table has exactly 536,240 rows, equal to the 479,195 Met + 57,045 Cleveland artwork creator links so no join inflated the counts.

  - There are no duplicate artwork creator keys and no unified artist maps to more than one QID.

  - For shared artists, the museums' nationality text agrees in 87.2% of cases. The differences are mostly vocabulary ("American, born Germany" vs "American", "Netherlandish" vs "Flemish").

- **Timeliness.** 

- 369 Met artists have no death year in the Met record but have one in Wikidata. 113 of them died in 2020 or later. The museum records lag behind Wikidata. All results come from fixed snapshots pinned by SHA-256 so they are reproducible but not live.

Together these checks indicate that the integration is reasonably successful

- the links are precise with high date agreement and a clean spot check

- the table is structurally sound with exact row counts and no duplicate keys

- the remaining gaps are known and documented (Cleveland only artists, vocabulary differences).

## Data Cleaning
After our preliminary data quality assessment, we implemented cleaning procedures to tackle our inconsistent data and  missing value issues. This process was documented in scripts/clean_data.py

#### Metropolitan Museum of Art:
The MET dataset had inconsistent artist birth and death dates. Placeholder values of 9999 and 0 were standardized as missing values which affected 23,738 entries. In addition, there were 1774 incomprehensible date entries which we converted to missing values. There were 4,839 full date entries that were standardized to year-only values. Pipe-separated date fields were preserved to maintain relationship between the artists and their biographical information and so all 503,378 artwork records were retained.

#### Cleveland Museum of Art
We standardized birth and death years to a consistent year format. 1 placeholder death year was converted to a missing value, 12 entries with death years preceding birth years were flagged for further review instead of being changed without support. In total, all 68,819 artwork recoeds, 57,045 creator entries, and 9,135 unique creator identifiers were preserved.

#### Wikidata
There were 188 unknown date values removed and treated as missing information. This process delivered 1 duplicate binding row which we removed. Therefore, the number of binding rows decreased from 25,679 to 25,678 and all 19,665 unique artist identifiers were preserved. There were 16 timing conflicts that were flagged for review. Due to this, the conflicting years and multiple citizenships were preserved to avoid removing potentially legitimate information or introducing changes with support.

#### Cleaning Evaluation
Our cleaned datasets were evaluated with the same 4 data quality factors as the preliminary. After cleaning, all 3 datasets had 0 date entries that were classified as incomprehensible after the checks. However, missing date counts increased because placeholders and useable values were converted to missing instead of being removed. Any remaining issues were documented as unresolved quality issues.

The cleaning process improved date format consistency and validity while preserving artwork records and any unique identifiers. However, automated cleaning does not guarantee factual accuracy as any missing information is still a limitation.

#### Reproducibility and Data Integrity:
The original datasets were preserved in data/cleaned/. SHA-256 integrity verification confirmed that our original datasets remained unchanged after the initial cleaning. The cleaned datasets retain the input structures required by integrate.py. The run_all.py workflow was updated in order to execute data cleaning, post-cleaning quality assessment, as well as quality comparison before integration. 

#### Cleaning Outputs:
Summary of Cleaning Operations: results/cleaning_summary.csv
Post-cleaning quality assessment: results/cleaned_quality.csv
Quality Comparison: results/quality_comparison.csv
Flagging date values and timing conflicts: results/unresolved_quality_issues.csv

## Data Integration

[`scripts/integrate.py`](scripts/integrate.py) joins the three sources at the artist level. Full matching rules and the schema diagram are in [`docs/integration_plan.md`](docs/integration_plan.md). Every output column is described in [`docs/integrated_data_dictionary.md`](docs/integrated_data_dictionary.md).

**Linkage keys.** Met artists join to Wikidata on the QID in `Artist Wikidata URL`. Cleveland has no artist QIDs so its creators are matched on standardized name plus birth and death year. Each artist gets one `unified_artist_id` (`wd:Q…` when a QID is known) that both museums' artworks attach to. We do not use the Met `Constituent ID` because it is linked without a delimiter on multi-creator works and 10,295 IDs are shared across 29,266 different names.

**Steps** (following the Week 8 record linkage pipeline):

1. **Pre-processing:** split 104,526 multi-creator Met records into one row per creator. Lowercased all names and removed accents and punctuation, parse Cleveland's "Name (Nationality, birth–death)" descriptions with regular expressions, collapse 25,678 Wikidata rows to 19,665 artists which keeps multiple citizenships in one field so they cannot multiply artwork counts.

2. **Deduplication:** merge 26 Met records without a QID into the QID record of the same person (same name and life years).

3. **Comparison and classification:** a Cleveland creator is confirmed when the name of the creator matches and birth and death years agree within 2 years. Creators with no same name candidate go to a fuzzy stage. Blocking on birth year (±2), then a 0–1 name similarity ratio (Python's `difflib` like the Levenshtein ratio from Week 8). Unresolved cases are ambiguous and kept for review. We never use the name alone to connect any data as it is unreliable.

4. **Integrated tables:** one row per museum, artwork, creator (536,240 rows, regenerated by the workflow [sample](results/integration/integrated_sample_2000.csv)), and [one row per artist](results/integration/artists_integrated.csv) with distinct artwork counts per museum. All joins are many to one and row counts are asserted.

**Results** ([`match_summary.json`](results/integration/match_summary.json)):

| Cleveland creators | Count | File |
|---|---|---|
| Confirmed (name + years) | 3,359 | [`cleveland_confirmed.csv`](results/integration/cleveland_confirmed.csv) |
| Probable (fuzzy name + years) | 228 | [`cleveland_probable_fuzzy.csv`](results/integration/cleveland_probable_fuzzy.csv) |
| Ambiguous (needs review) | 905 | [`cleveland_ambiguous.csv`](results/integration/cleveland_ambiguous.csv) |
| Unmatched | 4,633 | [`cleveland_unmatched.csv`](results/integration/cleveland_unmatched.csv) |
| Anonymous (excluded) | 10 | — |

- **3,526 artists appear in both museums** (3,254 with a Wikidata QID).

- **Met → Wikidata:** 20,137 QIDs with 17,349 consistent, 2,316 with conflicting dates (kept and flagged), and 472 absent from the Wikidata pull (mostly firms and workshops).

- **Evaluation:** precision on a hand labeled sample of 71 links is 71/71 = 1.00. Recall cannot be measured without a full ground truth and the 905 ambiguous pairs are the review zone.

- **Duplicates:** 53 people appear under two Cleveland creator IDs ([list](results/integration/cleveland_possible_duplicate_creators.csv)).

#### Relevance to Research Questions

The Metropolitan and Cleveland datasets provide artwork and artist information which is important to compare the nationality distribution, historical representation, and shared artists across the museum collections. Wikidata suuports these datasets with artist biographical information, which allows us to evaluate whether integration improves data completeness.

#### Ethical and Legal Considerations

All three source datasets are available under CC0 1.0, allowing their reuse and redistribution. We preserve source attribution and document licensing information in DATA_LICENSE.md. Any missing biographical information and inconsistent nationality classifications may introduce bias into comparisons. Therefore, our findings are representative of the available records opposed to the broader population of artists.

## Findings

The integrated dataset contains 536,240 artwork-creator
associations derived from 503,378 Metropolitan Museum of
Art (Met) artwork records and 68,819 Cleveland Museum of
Art artwork records, supplemented with Wikidata artist
information. After record linkage and duplicate resolution,
the analysis includes 62,450 distinct artist identifiers
at the Met and 9,064 at Cleveland.

Four research questions were investigated using descriptive
statistics and visualizations.

### RQ1: Artist Nationality Distribution

American artists constitute the largest known nationality
category in both museums, representing 23.97% of artists
at the Met and 33.98% at Cleveland. British artists account
for 14.93% of Met artists compared with 8.08% at Cleveland.
French representation is relatively similar, at 13.66%
and 13.90%, respectively.

Cleveland has higher proportions of Japanese artists
(4.98% versus 2.73%) and Chinese artists (2.65% versus
1.46%), although the Met has larger absolute counts.

Unknown nationality accounts for 15.52% of Met artists
and 8.86% of Cleveland artists. These differences demonstrate
the importance of considering both collection size and
metadata completeness when comparing artist representation.

![Artist Nationality Distribution](results/figures/nationality_distribution.png)

[Supporting data](results/analysis/nationality_distribution.csv)

### RQ2: Historical Representation

Nationality representation varies substantially across
artwork creation periods. Between 1500 and 1699, Italian
artists represent 23.83% of artists at the Met and 25.59%
at Cleveland.

During 1700-1799, British artists constitute the largest
nationality category at the Met (21.08%), while French
artists dominate at Cleveland (29.13%).

American representation becomes more prominent in later
periods. Between 1950 and 1999, American artists account
for 43.87% of artists at the Met and 59.30% at Cleveland.
For artworks created from 2000 onward, the corresponding
percentages are 40.57% and 59.92%.

These patterns describe the composition of available
collection records rather than historical changes in
museum acquisition policies. Artists may appear in
multiple periods.

![Historical Representation](results/figures/historical_representation.png)

[Supporting data](results/analysis/historical_representation.csv)

### RQ3: Shared Artists Across Museums

The updated record linkage process identified 3,526
distinct shared artist identifiers across the two museums.

The integration classified 3,359 Cleveland creator IDs
as confirmed matches and 228 as probable fuzzy matches.
Probable fuzzy matches are included in the overlap analysis
but should not be interpreted as independently verified
artist identities.

Walker Evans is associated with 7,888 artworks at the
Met and eight at Cleveland. Thomas Rowlandson is associated
with 2,960 and 31 artworks, respectively. Jacques Callot
is associated with 2,373 Met artworks and 151 Cleveland
artworks.

These differences demonstrate substantial variation in
collection depth for individual shared artists.

![Shared Artists](results/figures/shared_artists.png)

[Supporting data](results/analysis/shared_artists.csv)

### RQ4: Biographical Completeness

Wikidata integration produces modest improvements in
biographical completeness at the Met. Birth year
completeness increases from 76.13% to 76.65%, an
improvement of 0.53 percentage points. Death year
completeness increases from 69.53% to 70.12%, an
improvement of 0.59 percentage points.

At Cleveland, birth and death year completeness remain
unchanged at 76.02% and 61.62%, respectively.

The Wikidata dataset was initially constructed using
Met artist identifiers, which limits its coverage of
Cleveland-only artists.

![Biographical Completeness](results/figures/biographical_completeness.png)

[Supporting data](results/analysis/biographical_completeness.csv)

### Overall Interpretation

The findings reveal differences in nationality composition,
historical representation, collection depth, and metadata
completeness across the two museums.

Post-integration assessment identified no duplicate
artwork-creator keys or increases in row counts caused
by joins. However, missing information, inconsistent
nationality labels, conflicting dates, and uncertain
artist matches limit direct comparisons.

The findings are based on verified source snapshots and
the updated integration pipeline, including its internal
normalization and duplicate resolution procedures.

Additional resources:

- [Analysis Script](scripts/analyze_data.py)
- [Visualization Script](scripts/visualize.py)
- [Integration Script](scripts/integrate.py)
- [Integration Summary](results/integration/match_summary.json)
- [Post-integration Quality Assessment](results/integration/post_integration_quality.csv)
- [Integrated Artist Dataset](results/integration/artists_integrated.csv)
- [Integrated Data Dictionary](docs/integrated_data_dictionary.md)

### Reproducibility Status

All ten workflow stages have been executed successfully
using Python 3.10 or newer, with all three source datasets
passing SHA-256 integrity verification.

The independent Box download test successfully retrieved
both museum datasets and verified their checksums.

The updated integration pipeline generated 536,240
artwork-creator associations and identified 3,526 shared
artist identifiers, including probable fuzzy matches.

Post-integration quality assessment generated 32 metrics
covering accuracy, completeness, consistency, and timeliness.

Source-level cleaning is now part of the workflow: [`run_all.py`](run_all.py) runs ten stages, with cleaning before integration. The full workflow was then tested from a fresh clone of the repository:

- all ten stages completed successfully in under two minutes, with the museum files already present in `data/raw/` (the Box download step verified their checksums and skipped re-downloading)

- all three source datasets passed SHA-256 verification

- the regenerated integration, quality, cleaning and analysis results were identical to the committed files.

The only differences were the PNG chart files (different bytes, same content) and the row order of tied artists in `results/analysis/shared_artists.csv` (same 3,526 rows and counts).

## Challenges

### Data Acquisition and Storage

One of the first challenges we encountered was acquiring the Cleveland Museum of Art dataset. When we initially tried to retrieve the data through API pagination, we found that there were duplicate artwork identifiers. We resolved this by switching to the official bulk JSON dataset. Another challenge was that both museum datasets were too large to upload directly to GitHub so we stored them in Box.

### Missing and Inconsistent Data

When conducting our preliminary data quality assessment, we realized how much artist information was missing across the three datasets. This included artist nationalities, birth and death years, and Wikidata identifiers. We also found inconsistent date formats and instances where an artist's death year preceded their birth year. While we were able to standardize date formats and address placeholder values, it was difficult to determine how to handle conflicting information. We decided to flag these issues rather than make assumptions about which values were correct, as we did not want to introduce additional inaccuracies into our datasets.

### Record Linkage

One of the biggest challenges of our project was finding a way to match artists across the three datasets. We initially considered using the Met's Constituent ID but found that it was not a reliable identifier. While we were able to use Wikidata identifiers for many Met artists, Cleveland did not provide these identifiers. This meant that we had to find another way to match artists using their names and biographical information. We also had to account for differences in spelling and the possibility that two different artists could have the same name. To address this, we incorporated birth and death years into our matching criteria and used fuzzy matching to identify potential matches.

### Conflicting Information and Duplicates

We also encountered artists with conflicting biographical information, multiple citizenships, and multiple creator identifiers. One concern was that artists with multiple citizenships could be counted more than once during integration, which would affect our analysis. We addressed this by storing multiple citizenships within a single field and checking our row counts throughout the integration process.

## Future Work

### Lessons learned

- **Prefer bulk snapshots over paginated APIs for reproducibility.** Our first attempt to collect Cleveland data through its REST API returned duplicate artwork IDs after about 5,500 records. The museums' official bulk files gave complete, fixed snapshots that could be pinned with checksums. The trade-off is that our results describe one point in time.
- **Verify everything, and keep raw data immutable.** Checksums caught a real problem: Git on Windows changed the line endings of the Wikidata file, so its hash no longer matched. A `.gitattributes` rule now keeps the data byte-identical on every operating system. Writing cleaned data to `data/cleaned/`, separate from `data/raw/`, let us compare quality before and after cleaning.
- **Identifiers are only as good as their documentation.** The Met's `Constituent ID` looked like an artist key but could not be used, while Wikidata identifiers made the Met easy to enrich. A source's identifiers need checking before an integration is designed around them.
- **Flag rather than delete.** Turning impossible dates into missing values and flagging timing conflicts kept every artwork record, and let the integration decide how much evidence was enough for a match.
- **Write documentation while the work happens.** Recording each decision (thresholds, flags, dropped identifiers) as it was made, in the scripts' comments and in `docs/`, made the final README much easier to write and the results easier to defend.
- **Build stages to run separately and together.** Because each script takes its inputs and outputs as arguments, integration could be developed on raw data and switched to the cleaned files later by changing one line in `run_all.py`.

### Future work

- **Expand Wikidata coverage.** Query Wikidata by name and birth year for the 4,633 unmatched Cleveland creators. The current pull was seeded from Met QIDs only which is why Cleveland only artists get no enrichment.

- **Review the ambiguous matches.** Review the 905 ambiguous matches, starting with [`manual_review_sample.csv`](results/integration/manual_review_sample.csv) and turn the review decisions into rules.

- **Replace the hand-set thresholds with a classifier.** A trained model on name similarity and date difference features, as our TA suggested, could replace the fixed thresholds with precision measured on a labeled sample.

- **Map nationality vocabularies.** Map the museums' nationality terms to Wikidata citizenship so nationality can be compared across sources.

- **Add more museums and artist attributes.** Other open-access collections (e.g. the Art Institute of Chicago or the Smithsonian) and additional Wikidata attributes such as gender or place of birth would allow broader representation questions. These attributes call for careful ethical handling.

- **Keep the data current.** The museums update their open-access files regularly. A scheduled re-download with new checksums, and a comparison against our snapshot, would measure timeliness directly.

- **Strengthen the workflow.** A workflow manager such as Snakemake would rerun only the stages whose inputs changed, and automated tests on small sample files would catch errors before a full run.

## Reproducing

These steps reproduce every result from a fresh clone. You need Python 3.10 or newer, about 2 GB of free disk space, and an internet connection (the workflow downloads the two museum files from Box).

**1. Clone the repository and check out the final release**

````bash
git clone https://github.com/zhitongzhu/is477-art-enjoyers.git
cd is477-art-enjoyers
git checkout final-project
````

**2. Create a virtual environment and install the dependencies** from [`requirements.txt`](requirements.txt)

macOS / Linux:

````bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
````

Windows (PowerShell):

````powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
````

**3. Run the whole workflow with one command**

````bash
python run_all.py
````

[`run_all.py`](run_all.py) runs these ten stages in order (about 2 minutes plus the download), and stops with an error message if any stage fails:

1. Download the museum files from Box: [`download_box.py`](scripts/download_box.py) (~650 MB; skipped if the files are already in `data/raw/` with matching checksums)
2. Verify all three datasets against their SHA-256 checksums
3. Assess source data quality: [`assess_quality.py`](scripts/assess_quality.py)
4. Clean the data: [`clean_data.py`](scripts/clean_data.py)
5. Assess quality after cleaning: [`assess_cleaned_quality.py`](scripts/assess_cleaned_quality.py)
6. Compare quality before and after cleaning: [`compare_quality.py`](scripts/compare_quality.py)
7. Integrate the datasets: [`integrate.py`](scripts/integrate.py)
8. Assess quality after integration: [`assess_integration.py`](scripts/assess_integration.py)
9. Analyze the research questions: [`analyze_data.py`](scripts/analyze_data.py)
10. Draw the charts: [`visualize.py`](scripts/visualize.py)

**4. Find the outputs**

| Output | Location |
|---|---|
| Quality and cleaning reports | [`results/`](results/) |
| Integration results | [`results/integration/`](results/integration/) |
| Analysis tables | [`results/analysis/`](results/analysis/) |
| Charts | [`results/figures/`](results/figures/) |
| Cleaned data and the full integrated table | `data/cleaned/` and `data/integrated/` (created by the workflow, not stored in GitHub) |

The workflow uses a fixed random seed (477), so a fresh run reproduces the committed results.

**If the Box download fails:** download `met_artworks.csv` and `cleveland_artworks.json` from the project's Box folder, put them in `data/raw/`, and run `python run_all.py` again. The checksums confirm you have the correct files.

## References

- The pandas development team. *pandas* (v2.3.2). https://pandas.pydata.org

- Python Software Foundation. *difflib — Helpers for computing deltas* (Python 3 standard library). https://docs.python.org/3/library/difflib.html

- Wikidata contributors. *Wikidata Query Service.* https://query.wikidata.org (data CC0)

**Datasets**

- The Metropolitan Museum of Art. (2026). *The Metropolitan Museum of Art Open Access* [Data set, `MetObjects.csv`]. CC0 1.0. https://github.com/metmuseum/openaccess

- Cleveland Museum of Art. (2026). *Cleveland Museum of Art Open Access* [Data set, `data.json`]. CC0 1.0. https://github.com/ClevelandMuseumArt/openaccess

- Wikidata contributors. (2026). *Wikidata* [Data set, retrieved through the Wikidata Query Service]. CC0 1.0. https://www.wikidata.org and https://query.wikidata.org

**Software**

- Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362. *NumPy* (v2.2.6). https://numpy.org

- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95. *Matplotlib* (v3.10.9). https://matplotlib.org

- Reitz, K., et al. *Requests* (v2.32.3). https://requests.readthedocs.io

**Methods**

- Wilkinson, M. D., et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data*, 3, 160018.

- Christen, P. (2012). *Data Matching: Concepts and Techniques for Record Linkage, Entity Resolution, and Duplicate Detection.* Springer.

## Licensing

The source datasets are available under CC0 1.0.

See [Data Licensing and Usage](DATA_LICENSE.md) for
source licenses, attribution, and ethical considerations.

The project's original code is released under the MIT License; see [LICENSE](LICENSE).
The project's original code is released under the MIT License; see [`LICENSE`](LICENSE).
