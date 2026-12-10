Data Quality Cleaning & Assessment

Data Quality Assessment:
We assessed the Cleveland Museum of Art, Metropolitan Museum of Art, and Wakidata datasets across the four data quality dimensions including Completeness, Accuracy, Consistency, and Timeliness.

Cleaning Methods:
The Metropolitan Museum of Art:
- Replaced 1,774 implausible date entries with missing values
- Replaced 23,738 placeholder date entries with missing values
- Preserved 503,378 artwork record and pipe-separated date fields 
- Standardized 4,839 full-date entries to year-only values

Cleveland Museum of Art:
- We flagged 12 timing conflicts
- Preserved 57,405 entries and 68,819 artwork records
- Replaced 1 placeholder death year with missing value

Wikidata:
- Flagged 18 timing conflicts
- Removed 188 unknown date values
- Removed 1 duplicate binding row found during cleaning
- Preserved many citizenships and any conflicting biographical years
- Retained 19,665 unique artist identifiers

In terms of the results of our cleanings, we were able to identify any date entries that were incomprehensible and remove them from the 3 datasets. We were able to preserve the artwork records as well as any unique artist identifiers. The missing date values did increase because any invalid values and placeholders were converted into missing values instead of being removed.

Timeliness:
Cleveland records updates dates from May 1,2026 to November 18,2026 and we determined that the median time since the most recent record was 194 days at the time of our assessment. There was a total of 75 records that had missing or incomprehensible record update timestamps. In terms of the source update dates for the Wikidata and Met datasets, they were not independently verified.

Limitations:
The missing values found were not removed and there were many dates in the datasets kept because we were not able to verify them, As mentioned before, we have multiple creators and citizenships that were preserved.

Data Integrity:
The 3 datasets passed the SHA-256 integrity verification after our initial cleaning run which are stored in data/cleaned/.

Our Reports Generated:
Results/preliminary_quality.csv
Results/cleaned_quality.csv
Results/cleaning_summary.csv
Results/unresolved_quality_issues.csv
Results/quality_comparison.csv
