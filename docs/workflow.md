
# Workflow Documentation

## Overview

The project uses a modular Python workflow to reproduce
the acquisition, verification, integration, assessment,
analysis, and visualization of museum collection data.

The main entry point is [run_all.py](../run_all.py).

## Workflow Diagram

```mermaid
flowchart TD
    A[Met and Cleveland Box Snapshots] --> D[Dataset Retrieval]
    B[Wikidata GitHub Snapshot] --> E[SHA-256 Verification]
    D --> E
    E --> F[Source Data Quality Assessment]
    F --> C[Source Data Cleaning]
    C --> P[Post-cleaning Quality Assessment]
    P --> Q[Before-and-after Quality Comparison]
    Q --> G[Normalization and Duplicate Resolution]
    G --> H[Record Linkage and Fuzzy Matching]
    H --> I[Integrated Dataset]
    I --> J[Post-integration Quality Assessment]
    J --> K[Data Analysis]
    K --> L[Visualization]
    L --> M[Research Findings]
```

## Workflow Components

| Stage | Script | Output |
|---|---|---|
| 1. Dataset retrieval | [download_box.py](../scripts/download_box.py) | Raw museum datasets |
| 2. Integrity verification | [run_all.py](../run_all.py) | SHA-256 validation |
| 3. Source quality assessment | [assess_quality.py](../scripts/assess_quality.py) | preliminary_quality.csv |
| 4. Data cleaning | [clean_data.py](../scripts/clean_data.py) | Cleaned datasets, cleaning_summary.csv, unresolved_quality_issues.csv |
| 5. Post-cleaning assessment | [assess_cleaned_quality.py](../scripts/assess_cleaned_quality.py) | cleaned_quality.csv |
| 6. Quality comparison | [compare_quality.py](../scripts/compare_quality.py) | quality_comparison.csv |
| 7. Integration | [integrate.py](../scripts/integrate.py) | Integrated datasets and matching results |
| 8. Post-integration assessment | [assess_integration.py](../scripts/assess_integration.py) | post_integration_quality.csv |
| 9. Analysis | [analyze_data.py](../scripts/analyze_data.py) | Four analytical CSV files |
| 10. Visualization | [visualize.py](../scripts/visualize.py) | Four PNG figures |
## Data Acquisition and Integrity

The Met and Cleveland datasets are retrieved from Box
using the automated download script.

The Wikidata snapshot is stored in the GitHub repository.

All three datasets are verified against their original
SHA-256 checksums before processing.

The [.gitattributes](../.gitattributes) configuration
prevents automatic line-ending conversion in raw data
files.

A previously encountered Wikidata checksum discrepancy
was resolved by restoring the verified original bytes.

The workflow terminates if integrity verification fails.

## Data Cleaning:

The cleaning process performs:

- Standardization of artist birth and death date formats
- Conversion of placeholder and invalid dates to missing values
- Identification of timing inconsistencies
- Removal of duplicate Wikidata binding rows

The original datasets can be found in `data/raw/`
Cleaned datasets are found in `data/cleaned/`.

The cleaned datasets are reassessed and compared against the preliminary.

Cleaning Outputs:
- [Cleaning Summary](../results/cleaning_summary.csv)
- [Post-cleaning Quality Assessment](../results/cleaned_quality.csv)
- [Quality Comparison](../results/quality_comparison.csv)
- [Unresolved Quality Issues](../results/unresolved_quality_issues.csv)

See [Data Cleaning Documentation](data_cleaning.md) for details.

## Data Integration

The integration process performs:

- Creator name normalization.
- Multi-creator record parsing.
- Artist identifier resolution.
- Duplicate artist record merging.
- Wikidata QID-based linkage.
- Exact name and life-year matching.
- Fuzzy name matching.
- Biographical information enrichment.

Integration parameters:

- Year tolerance: 2
- Random seed: 477
- Cleveland sample size: 0 (all creators)

The current integration contains 536,240 artwork-creator
associations.

The workflow incorporates separate source-level cleaning
before integration, in addition to internal normalization
and duplicate resolution.

The cleaned datasets are passed to integrate.py through
the --met, --cleveland, and --wikidata arguments.

See [Integration Plan](integration_plan.md) for details.

## Post-integration Quality Assessment

The assessment script generates 32 metrics covering:

- Accuracy
- Completeness
- Consistency
- Timeliness

The latest assessment identified no duplicate
artwork-creator keys and no join-related row inflation.

See [Quality Assessment Results](../results/integration/post_integration_quality.csv).

## Data Analysis and Visualization

The analytical workflow addresses four research questions:

1. Artist nationality distribution.
2. Historical representation.
3. Shared artists across museums.
4. Biographical completeness before and after enrichment.

The shared artist analysis includes confirmed and probable
fuzzy matches. Probable matches remain uncertain and
should not be interpreted as independently verified
artist identities.

Analytical outputs:

- [Analysis Results](../results/analysis/)
- [Visualizations](../results/figures/)
- [Integration Summary](../results/integration/match_summary.json)

## Execution

Install the dependencies listed in
[requirements.txt](../requirements.txt).

From the repository root, execute:

```bash
python run_all.py
```

The workflow executes all seven stages sequentially
and stops when a required stage fails.

## Reproducibility Status

All ten stages have been executed successfully,
including the updated integration and analysis scripts.

All three raw datasets passed SHA-256 verification.

Independent Box download tests also passed checksum
verification.

A final uninterrupted execution and fresh-clone test
remain to be completed.

## Supporting Documentation

- [README](../README.md)
- [Data Dictionary](data_dictionary.md)
- [Integrated Data Dictionary](integrated_data_dictionary.md)
- [Integration Plan](integration_plan.md)
- [Machine-readable Metadata](../metadata.json)
- [Data Licensing](../DATA_LICENSE.md)
- [Data Cleaning](data_cleaning.md)
