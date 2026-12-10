# Data Sources and Acquisition Documentation

## Project Overview

This project, *Exploring Artist Representation in Museum Collections*, integrates artwork and artist information from the Metropolitan Museum of Art, Cleveland Museum of Art, and Wikidata to investigate how artists from different national and historical backgrounds are represented across museum collections.

The datasets were acquired using Python scripts and organized under the `data/raw/` directory. SHA-256 checksums were generated and verified to ensure that the downloaded files match the original acquired datasets.

## 1. Metropolitan Museum of Art

**Source:** https://github.com/metmuseum/openaccess

**Acquisition Method:** Official bulk CSV download

**Acquisition Script:** `scripts/acquire_met.py`

**Local File:** `data/raw/met_artworks.csv`

**Format:** CSV

**Records Acquired:** 503,378

**Attributes:** 54

**File Size:** Approximately 325 MB

### Dataset Description

The Metropolitan Museum of Art provides an open collection dataset containing artwork identifiers, titles, departments, classifications, artist names, nationalities, birth and death dates, artwork creation dates, and Wikidata identifiers.

Relevant attributes include:

- `Object ID`
- `Title`
- `Artist Display Name`
- `Artist Nationality`
- `Artist Begin Date`
- `Artist End Date`
- `Artist Wikidata URL`
- `Object Begin Date`
- `Object End Date`
- `Classification`
- `Metadata Date`

These attributes allow us to analyze artist representation and link records to external biographical information through Wikidata identifiers.

### Licensing and Ethical Considerations

The Metropolitan Museum of Art publishes its Open Access collection metadata under the Creative Commons Zero (CC0) public domain dedication.

Our project uses artwork and artist metadata for educational research purposes. We are not downloading or redistributing copyrighted artwork images.

## 2. Cleveland Museum of Art

**Source:** https://github.com/ClevelandMuseumArt/openaccess

**Acquisition Method:** Official bulk JSON download

**Acquisition Script:** `scripts/acquire_cleveland.py`

**Local File:** `data/raw/cleveland_artworks.json`

**Format:** JSON

**Records Acquired:** 68,819

**File Size:** Approximately 330 MB

### Dataset Description

The Cleveland Museum of Art provides an open-access collection dataset containing artwork information and nested creator records.

Relevant attributes include:

- `id`
- `title`
- `creation_date`
- `creation_date_earliest`
- `creation_date_latest`
- `department`
- `collection`
- `type`
- `culture`
- `creators`
- `updated_at`

Creator records contain information such as creator IDs, descriptions, birth years, death years, roles, and biographies.

Our preliminary inspection identified:

- **68,819 total artwork records**
- **68,819 unique artwork IDs**
- **48,692 artworks containing creator information**
- **20,127 artworks without creator information**

These findings highlight potential completeness issues that will be addressed during the data quality assessment stage.

### Licensing and Ethical Considerations

The Cleveland Museum of Art provides collection metadata through its Open Access initiative. Individual records contain a `share_license_status` field that indicates their sharing status.

We will respect applicable licensing restrictions, retain source attribution, and avoid distributing copyrighted images or other restricted media.

## 3. Wikidata

**Source:** https://query.wikidata.org/

**Acquisition Method:** SPARQL queries using Python Requests

**Acquisition Script:** `scripts/acquire_wikidata.py`

**Local File:** `data/raw/wikidata_artists.json`

**Format:** JSON

**File Size:** Approximately 17 MB

### Dataset Description

Wikidata is a collaborative structured knowledge base containing information about entities, including artists and their biographical backgrounds.

Our acquisition script extracts unique artist Wikidata identifiers from the Metropolitan Museum of Art dataset and queries Wikidata using its SPARQL Query Service.

The retrieved information includes:

- Wikidata artist identifiers
- Artist names
- Dates of birth
- Dates of death
- Countries of citizenship

The script sends queries in batches to retrieve artist information and saves the results in JSON format.

Some artists may have multiple countries of citizenship, resulting in multiple rows for the same artist. These rows do not necessarily indicate erroneous duplicate records.

### Licensing and Ethical Considerations

Wikidata structured data is published under the Creative Commons Zero (CC0) public domain dedication.

Our project uses Wikidata to enrich museum artist records, improve biographical completeness, and help establish matches between artist identities.

### Known Limitation

The initial Wikidata acquisition includes artists whose Wikidata identifiers were extracted from the Met dataset. It may not cover artists who appear exclusively in the Cleveland Museum of Art collection.

Expanding Wikidata coverage is a potential improvement for the final integration.

## 4. Data Storage and Organization

The project uses the following directory structure:

```text
is477-art-enjoyers/
├── data/
│   ├── raw/
│   │   ├── met_artworks.csv
│   │   ├── met_sha256.txt
│   │   ├── cleveland_artworks.json
│   │   ├── cleveland_sha256.txt
│   │   ├── wikidata_artists.json
│   │   └── wikidata_sha256.txt
│   └── processed/
├── scripts/
│   ├── acquire_met.py
│   ├── acquire_cleveland.py
│   ├── acquire_wikidata.py
│   └── verify_integrity.py
├── docs/
│   └── data_sources.md
└── requirements.txt
```

The raw datasets are preserved in their original formats. Cleaning and integration operations will produce separate derived files in the `data/processed/` directory to preserve the original records.

### GitHub and Box Storage

The Metropolitan Museum of Art and Cleveland Museum of Art datasets exceed the course's 50 MB GitHub file size limit.

These files are stored in the team's shared Box folder:

https://uofi.app.box.com/folder/439406075201

The Wikidata dataset, which is approximately 17 MB, is stored directly in GitHub.

The `.gitignore` file excludes the two large museum datasets and Python virtual environment files from version control.

## 5. Data Integrity Verification

SHA-256 checksums were generated for each dataset during acquisition.

The following checksum files are included in the repository:

- `data/raw/met_sha256.txt`
- `data/raw/cleveland_sha256.txt`
- `data/raw/wikidata_sha256.txt`

The script `scripts/verify_integrity.py` independently calculates the SHA-256 checksum of each dataset and compares it with the recorded checksum.

### Verification Results

All three datasets successfully passed integrity verification.

| Dataset | Verification Result |
|---|---|
| Metropolitan Museum of Art | PASS |
| Cleveland Museum of Art | PASS |
| Wikidata | PASS |

The verification confirms that all three local datasets match their recorded checksums.

It does not independently establish the authenticity of the original sources, but it helps identify changes, corruption, or inconsistencies between copies.

## 6. Acquisition Challenges and Solutions

### Cleveland Museum API Pagination

Our original acquisition approach involved retrieving Cleveland Museum artwork records through its REST API using pagination.

However, during testing, duplicate artwork identifiers appeared after retrieving approximately 5,500 records. This raised concerns about the consistency and completeness of the retrieved data.

To resolve the problem, we switched to the museum's official bulk JSON dataset.

The bulk dataset contained 68,819 artwork records with unique identifiers, avoiding the pagination issue.

### Large Dataset Sizes

The Met and Cleveland datasets are approximately 325 MB and 330 MB, respectively. These files exceed the course's GitHub size limit.

We addressed this by maintaining the large datasets in Box while keeping the acquisition scripts, Wikidata data, checksum files, and project documentation in GitHub.

### Artist Identifier Inconsistencies

The datasets use different methods for identifying artists. The Met provides Wikidata identifiers for some artist records, while Cleveland's nested creator records use museum-specific identifiers.

These differences create record linkage challenges, particularly when artist names vary or biographical information is incomplete.

The team plans to address these issues by combining direct identifier matching with verified biographical attributes.

## 7. Reproducibility and Remaining Work

The initial acquisition scripts and dataset checksum files support reproducibility and provenance tracking.

The following improvements remain necessary for the complete final workflow:

1. Implement automated retrieval of the exact Met and Cleveland dataset snapshots from Box.
2. Integrate acquisition and checksum verification into the team's end-to-end workflow.
3. Test the complete workflow from a fresh GitHub clone.
4. Consider expanding Wikidata acquisition to include Cleveland-only artists.
5. Confirm that software dependencies and data access instructions are sufficient for independent reproduction.

The final workflow should allow another user to obtain the required datasets, verify their integrity, and execute the subsequent data quality, cleaning, integration, and analysis stages without modifying source code.

## 8. References

- Metropolitan Museum of Art. Open Access Collection Data. https://github.com/metmuseum/openaccess
- Cleveland Museum of Art. Open Access Collection Data. https://github.com/ClevelandMuseumArt/openaccess
- Wikidata. Wikidata Query Service. https://query.wikidata.org/
- Creative Commons. CC0 1.0 Universal. https://creativecommons.org/publicdomain/zero/1.0/