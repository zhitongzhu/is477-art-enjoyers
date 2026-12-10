
# Museum Data Integration Workflow

## 1. Workflow Overview

The project uses a modular Python workflow to retrieve,
verify, assess, integrate, analyze, and visualize museum
collection data.

The workflow is coordinated by `run_all.py`.

```mermaid
flowchart TD
    A[Met Dataset - Box] --> D[download_box.py]
    B[Cleveland Dataset - Box] --> D
    D --> E[SHA-256 Integrity Verification]
    C[Wikidata Dataset - GitHub] --> E

    E --> F{Integrity Verified?}
    F -->|Yes| G[assess_quality.py]
    F -->|No| X[Stop Workflow]
    F -->|Explicit Wikidata Override| W[Preliminary Results Only]
    W --> G

    G --> H[integrate.py]
    H --> I[Integrated Artwork-Artist Dataset]
    I --> J[analyze_data.py]

    J --> K[Nationality Distribution]
    J --> L[Historical Representation]
    J --> M[Shared Artists]
    J --> N[Biographical Completeness]

    K --> O[visualize.py]
    L --> O
    M --> O
    N --> O

    O --> P[Research Figures]
    P --> Q[README and Final Report]
```

## 2. Workflow Orchestration

The main workflow orchestrator is
[run_all.py](../run_all.py).

Each stage is implemented as a separate Python script
or verification function.

The orchestrator executes stages in dependency order
and stops when a required stage fails.

| Stage | Component | Purpose |
|---|---|---|
| 1 | [download_box.py](../scripts/download_box.py) | Retrieve museum dataset snapshots from Box |
| 2 | [run_all.py](../run_all.py) | Verify source files using SHA-256 checksums |
| 3 | [assess_quality.py](../scripts/assess_quality.py) | Assess source data quality |
| 4 | [integrate.py](../scripts/integrate.py) | Perform artist matching and data integration |
| 5 | [analyze_data.py](../scripts/analyze_data.py) | Generate analytical results |
| 6 | [visualize.py](../scripts/visualize.py) | Generate research visualizations |

## 3. Data Acquisition

The original acquisition scripts are retained to document
how the source datasets were collected:

- [Met Acquisition](../scripts/acquire_met.py)
- [Cleveland Acquisition](../scripts/acquire_cleveland.py)
- [Wikidata Acquisition](../scripts/acquire_wikidata.py)

For reproducibility, the current workflow uses preserved
dataset snapshots rather than downloading updated records
from the original providers.

The Met and Cleveland datasets are stored externally on
Box because of their file sizes.

The Wikidata dataset is stored in the GitHub repository.

The download script retrieves the museum datasets and
places them in `data/raw/`.

Existing museum datasets are checked before downloading
to avoid unnecessary repeated downloads.

## 4. Data Integrity Verification

SHA-256 checksums are used to verify that the source
datasets match their recorded snapshots.

| Dataset | Checksum File | Current Status |
|---|---|---|
| Met | [met_sha256.txt](../data/raw/met_sha256.txt) | Verified |
| Cleveland | [cleveland_sha256.txt](../data/raw/cleveland_sha256.txt) | Verified |
| Wikidata | [wikidata_sha256.txt](../data/raw/wikidata_sha256.txt) | Mismatch under investigation |

Both museum datasets have been successfully downloaded
into an independent temporary directory and verified
against their recorded checksums.

The default workflow stops when integrity verification fails.

## 5. Data Quality Assessment

The quality assessment stage examines source data
characteristics, including missing values, duplicate
records, and date-related issues.

Script:
[assess_quality.py](../scripts/assess_quality.py).

Output:
[preliminary_quality.csv](../results/preliminary_quality.csv).

The assessment provides evidence for subsequent cleaning
and integration decisions.

A separate final data cleaning stage has not yet been
connected to the workflow.

## 6. Data Integration and Record Linkage

The integration stage combines museum artwork records
with artist information retrieved from Wikidata.

The integration process uses available identifiers,
artist names, and biographical information to support
artist matching.

Script:
[integrate.py](../scripts/integrate.py).

The workflow uses a year tolerance of 2 and a random
seed of 477.

The primary generated dataset is:

`data/integrated/artwork_artist_integrated.csv`

The integrated dataset is generated locally and is not
committed to GitHub.

Additional integration documentation is available in
[integration_plan.md](integration_plan.md).

## 7. Data Analysis

The analysis stage addresses four research questions.

| Research Question | Output |
|---|---|
| RQ1: How does artist nationality representation differ between museums? | [nationality_distribution.csv](../results/analysis/nationality_distribution.csv) |
| RQ2: How does nationality representation vary across historical periods? | [historical_representation.csv](../results/analysis/historical_representation.csv) |
| RQ3: Which artists appear in both museum collections? | [shared_artists.csv](../results/analysis/shared_artists.csv) |
| RQ4: How does Wikidata integration affect biographical completeness? | [biographical_completeness.csv](../results/analysis/biographical_completeness.csv) |

Script:
[analyze_data.py](../scripts/analyze_data.py).

The analysis uses distinct artist identifiers and distinct
artwork identifiers where appropriate to reduce double counting.

Biographical completeness is evaluated by comparing
museum-recorded and integrated birth and death year fields.

Field definitions and analytical units are documented in
[data_dictionary.md](data_dictionary.md).

## 8. Visualization

The visualization stage converts analytical CSV outputs
into research figures.

Script:
[visualize.py](../scripts/visualize.py).

Generated figures:

- [Nationality Distribution](../results/figures/nationality_distribution.png)
- [Historical Representation](../results/figures/historical_representation.png)
- [Shared Artists](../results/figures/shared_artists.png)
- [Biographical Completeness](../results/figures/biographical_completeness.png)

These figures support interpretation of the research
questions and reporting in the project README.

## 9. Running the Workflow

The workflow has been tested using Python 3.10.11.

Install the required software dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the standard workflow:

```bash
python run_all.py
```

The standard workflow requires all source datasets to
pass integrity verification.

### Preliminary Development Mode

During development, the following command allows
execution despite the known Wikidata checksum mismatch:

```bash
python run_all.py --allow-wikidata-mismatch
```

This option is intended only for preliminary testing.

It does not establish the integrity of the Wikidata
dataset and must not be interpreted as successful
final reproducibility verification.

## 10. Workflow Testing Status

| Component | Status |
|---|---|
| Box dataset download | Tested successfully |
| Met integrity verification | Passed |
| Cleveland integrity verification | Passed |
| Wikidata integrity verification | Unresolved |
| Data quality assessment | Executed successfully |
| Data integration | Executed successfully |
| Data analysis | Executed successfully |
| Visualization | Executed successfully |
| Preliminary end-to-end execution | Passed with explicit Wikidata override |
| Final cleaning integration | Pending confirmation |
| Strict end-to-end execution | Pending |
| Fresh environment reproducibility | Pending |

## 11. Remaining Limitations

The current workflow successfully generates preliminary
analytical results and visualizations.

However, the following issues must be addressed before
the workflow is considered fully finalized:

- Resolve the Wikidata checksum discrepancy.
- Confirm and incorporate final data cleaning procedures.
- Rerun the workflow without the checksum override.
- Test reproducibility from a fresh repository clone
  and a clean Python environment.
- Confirm external dataset accessibility for evaluators.

## 12. Related Documentation

- [Project Report](../README.md)
- [Data Dictionary](data_dictionary.md)
- [Integration Plan](integration_plan.md)
- [Machine-readable Metadata](../metadata.json)
- [Software Dependencies](../requirements.txt)
- [Workflow Orchestrator](../run_all.py)
