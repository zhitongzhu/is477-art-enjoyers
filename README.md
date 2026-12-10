# is477-art-enjoyers

## Findings

The integrated dataset contains 536,240 artwork-creator
associations derived from 503,378 Metropolitan Museum of
Art (Met) artwork records and 68,819 Cleveland Museum of
Art artwork records, supplemented with Wikidata artist
information. The analysis includes 62,475 distinct artist
identifiers at the Met and 9,071 at Cleveland. Four research
questions were investigated using descriptive statistics
and visualizations.

### RQ1: Artist Nationality Distribution

American artists constitute the largest known nationality
category in both museums, representing 23.96% of artists
at the Met and 33.95% at Cleveland. British artists account
for 14.93% of the Met's artists compared with 8.08% at
Cleveland. French representation is relatively similar,
at 13.66% and 13.92%, respectively.

Cleveland also has higher proportions of Japanese and
Chinese artists, although the Met has larger absolute
artist counts in both categories. Unknown nationality
accounts for 15.52% of Met artists and 8.85% of Cleveland
artists. These differences demonstrate the importance of
considering both collection size and metadata completeness
when comparing artist representation.

![Artist Nationality Distribution](results/figures/nationality_distribution.png)

[Supporting data](results/analysis/nationality_distribution.csv)

### RQ2: Historical Representation

Nationality representation varies substantially across
artwork creation periods. Between 1500 and 1699, Italian
artists represent 23.82% of artists at the Met and 25.51%
at Cleveland.

During 1700-1799, British artists constitute the largest
nationality category at the Met (21.08%), while French
artists dominate at Cleveland (29.21%).

American representation becomes more prominent in later
periods. Between 1950 and 1999, American artists account
for 43.87% of artists at the Met and 59.30% at Cleveland.
For artworks created from 2000 onward, the corresponding
percentages are 40.57% and 59.92%.

These patterns describe the composition of the available
collection records rather than historical changes in museum
acquisition policies. Artists may appear in multiple periods.

![Historical Representation](results/figures/historical_representation.png)

[Supporting data](results/analysis/historical_representation.csv)

### RQ3: Shared Artists Across Museums

The record linkage process identified 3,304 distinct shared
artist identifiers across the two museums. However, the
number of artworks associated with individual shared artists
differs considerably.

For example, Walker Evans is associated with 7,888 artworks
at the Met and eight at Cleveland. Thomas Rowlandson is
associated with 2,960 and 31 artworks, respectively.
Jacques Callot is associated with 2,373 Met artworks and
151 Cleveland artworks.

These differences illustrate how the same artist can have
substantially different levels of representation across
museum collections. Nevertheless, unmatched and ambiguous
artist records may cause the actual overlap to be
underestimated.

![Shared Artists](results/figures/shared_artists.png)

[Supporting data](results/analysis/shared_artists.csv)

### RQ4: Biographical Completeness

Wikidata integration produces modest improvements in
biographical completeness at the Met. Birth year
completeness increases from 75.82% to 76.53%, while death
year completeness increases from 69.72% to 70.48%.

At Cleveland, birth and death year completeness remain
unchanged at 76.03% and 61.65%, respectively.

These findings indicate that external knowledge bases can
supplement museum metadata, but their effectiveness depends
on identifier coverage, matching success, and the availability
of additional information.

![Biographical Completeness](results/figures/biographical_completeness.png)

[Supporting data](results/analysis/biographical_completeness.csv)

### Overall Interpretation

The findings reveal differences in nationality composition,
historical representation, collection depth, and metadata
completeness across the two museums. However, collection
size, inconsistent nationality labels, missing information,
and uncertain entity matches limit direct comparisons.

The current findings are based on the verified source
snapshots and preliminary integration of raw data. They
should be reassessed after final data cleaning procedures
are incorporated into the workflow.

Additional resources:

- [Analysis script](scripts/analyze_data.py)
- [Visualization script](scripts/visualize.py)
- [Integration summary](results/analysis_input/match_summary.json)
- [Data dictionary](docs/data_dictionary.md)

## Reproducing

### 1. Software Requirements

The project workflow was tested using Python 3.10.11.

Required Python packages and their specific versions are
documented in [requirements.txt](requirements.txt).

Git and an internet connection are required to retrieve
the repository and externally stored datasets.

### 2. Clone the Repository

```bash
git clone https://github.com/zhitongzhu/is477-art-enjoyers.git
cd is477-art-enjoyers
```

### 3. Set Up the Python Environment

Create a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell, install the dependencies using:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On macOS or Linux, use:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

### 4. Dataset Acquisition and Organization

The project uses three source datasets:

| Dataset | Local File | Storage |
|---|---|---|
| Metropolitan Museum of Art | `data/raw/met_artworks.csv` | Box |
| Cleveland Museum of Art | `data/raw/cleveland_artworks.json` | Box |
| Wikidata | `data/raw/wikidata_artists.json` | GitHub |

The Met and Cleveland datasets exceed the project's
GitHub file-size threshold and are stored externally.

The [Box download script](scripts/download_box.py)
automatically retrieves the required museum datasets
and places them in the correct local directory.

Manual downloading is not required when the external
download links are accessible.

The original data acquisition scripts are also provided:

- [Met Acquisition](scripts/acquire_met.py)
- [Cleveland Acquisition](scripts/acquire_cleveland.py)
- [Wikidata Acquisition](scripts/acquire_wikidata.py)

These scripts document the original acquisition process.
The reproducible workflow uses preserved dataset snapshots
rather than retrieving potentially updated source records.

### 5. Data Integrity Verification

All three source datasets are verified using SHA-256
checksums.

The checksum files are available below:

- [Met SHA-256](data/raw/met_sha256.txt)
- [Cleveland SHA-256](data/raw/cleveland_sha256.txt)
- [Wikidata SHA-256](data/raw/wikidata_sha256.txt)

A previously identified Wikidata checksum discrepancy
was resolved by restoring the original file bytes from
the Git repository.

The [.gitattributes](.gitattributes) configuration prevents
Git from automatically converting line endings in the
Wikidata source file.

All three datasets subsequently passed integrity verification.

### 6. Execute the Complete Workflow

The [workflow orchestrator](run_all.py) coordinates
the individual processing stages.

On Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe run_all.py
```

On macOS or Linux:

```bash
.venv/bin/python run_all.py
```

The workflow executes the following stages:

1. Download and locate the required source datasets.
2. Verify source dataset integrity using SHA-256.
3. Conduct source data quality assessment.
4. Perform artist record linkage and data integration.
5. Generate analytical results for the research questions.
6. Generate research visualizations.

The workflow stops if a required verification or
processing stage fails.

### 7. Workflow Components

| Component | Script |
|---|---|
| Dataset retrieval | [download_box.py](scripts/download_box.py) |
| Workflow orchestration | [run_all.py](run_all.py) |
| Data quality assessment | [assess_quality.py](scripts/assess_quality.py) |
| Data integration | [integrate.py](scripts/integrate.py) |
| Data analysis | [analyze_data.py](scripts/analyze_data.py) |
| Visualization | [visualize.py](scripts/visualize.py) |

The integration process uses a year tolerance of 2
and a random seed of 477.

The complete workflow diagram and processing details
are available in [Workflow Documentation](docs/workflow.md).

### 8. Expected Outputs

Successful execution generates the integrated dataset:

`data/integrated/artwork_artist_integrated.csv`

The workflow also generates the following analytical
results and visualizations:

| Research Question | Analytical Output | Visualization |
|---|---|---|
| Nationality Distribution | [CSV](results/analysis/nationality_distribution.csv) | [Figure](results/figures/nationality_distribution.png) |
| Historical Representation | [CSV](results/analysis/historical_representation.csv) | [Figure](results/figures/historical_representation.png) |
| Shared Artists | [CSV](results/analysis/shared_artists.csv) | [Figure](results/figures/shared_artists.png) |
| Biographical Completeness | [CSV](results/analysis/biographical_completeness.csv) | [Figure](results/figures/biographical_completeness.png) |

Additional generated outputs include:

- [Data Quality Results](results/preliminary_quality.csv)
- [Integration Summary](results/analysis_input/match_summary.json)

Large raw museum datasets and the complete integrated
dataset are generated or retrieved locally rather than
committed to GitHub.

### 9. Supporting Documentation

- [Data Dictionary](docs/data_dictionary.md)
- [Integration Plan](docs/integration_plan.md)
- [Workflow Documentation](docs/workflow.md)
- [Machine-readable Metadata](metadata.json)
- [Software Dependencies](requirements.txt)

### 10. Reproducibility Status

The current end-to-end workflow has been executed
successfully using Python 3.10.11, with all three source
datasets passing SHA-256 integrity verification.

The independent Box download test also successfully
retrieved both museum datasets and verified their checksums.

Final cleaning integration and reproducibility testing
in a fresh repository clone and clean Python environment
remain to be completed.
