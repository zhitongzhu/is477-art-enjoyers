# is477-art-enjoyers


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

Unknown nationality accounts for 15.51% of Met artists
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

The updated record linkage process identified 3,525
distinct shared artist identifiers across the two museums.

The integration classified 3,358 Cleveland creator IDs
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
completeness increases from 75.81% to 76.52%, an
improvement of 0.71 percentage points. Death year
completeness increases from 69.71% to 70.47%, an
improvement of 0.76 percentage points.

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
Separate source-level cleaning has not yet been
incorporated into this analytical run.

Additional resources:

- [Analysis Script](scripts/analyze_data.py)
- [Visualization Script](scripts/visualize.py)
- [Integration Script](scripts/integrate.py)
- [Integration Summary](results/integration/match_summary.json)
- [Post-integration Quality Assessment](results/integration/post_integration_quality.csv)
- [Integrated Artist Dataset](results/integration/artists_integrated.csv)
- [Integrated Data Dictionary](docs/integrated_data_dictionary.md)

### Reproducibility Status

All seven workflow stages have been executed successfully
using Python 3.10.11, with all three source datasets
passing SHA-256 integrity verification.

The independent Box download test successfully retrieved
both museum datasets and verified their checksums.

The updated integration pipeline generated 536,240
artwork-creator associations and identified 3,525 shared
artist identifiers, including probable fuzzy matches.

Post-integration quality assessment generated 32 metrics
covering accuracy, completeness, consistency, and timeliness.

The current pipeline includes internal normalization
and duplicate resolution. Separate source-level cleaning
has not yet been incorporated.

An uninterrupted execution of the updated workflow and
reproducibility testing in a fresh repository clone and
clean Python environment remain to be completed.

## Licensing

The source datasets are available under CC0 1.0.

See [Data Licensing and Usage](DATA_LICENSE.md) for
source licenses, attribution, and ethical considerations.

The proposed software license is MIT, pending
confirmation from the project contributors.