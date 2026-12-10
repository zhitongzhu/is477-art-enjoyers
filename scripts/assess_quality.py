import csv
import json
import re
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd

RAW = Path("data/raw")
RESULTS = Path("results")
RESULTS.mkdir(exist_ok=True)

rows = []

def record(dataset, dimension, metric, value, notes=""):
    rows.append({
        "dataset": dataset,
        "dimension": dimension,
        "metric": metric,
        "value": value,
        "notes": notes
    })


# METROPOLITAN MUSEUM
met_path = RAW / "met_artworks.csv"

if met_path.exists():
    total = 0
    missing_artist = 0
    missing_nationality = 0
    missing_wikidata = 0
    duplicate_ids = 0
    invalid_dates = 0
    missing_dates = 0
    placeholder_dates = 0
    multiple_date_fields = 0
    full_dates = 0
    ids = set()

    for chunk in pd.read_csv(
        met_path, chunksize=10000, low_memory=False,
        dtype=str, keep_default_na=False
    ):
        total += len(chunk)

        def missing(col):
            if col not in chunk.columns:
                return pd.Series(True, index=chunk.index)
            return chunk[col].str.strip().eq("")

        missing_artist += missing("Artist Display Name").sum()
        missing_nationality += missing("Artist Nationality").sum()
        missing_wikidata += missing("Artist Wikidata URL").sum()

        # Check duplicate object IDs
        if "Object ID" in chunk:
            for value in chunk["Object ID"]:
                if value in ids:
                    duplicate_ids += 1
                ids.add(value)

        # Assess artist date values
        for col in ["Artist Begin Date", "Artist End Date"]:
            if col in chunk:
                for value in chunk[col]:
                    value = value.strip()

                    if "|" in value:
                        multiple_date_fields += 1

                    for part in value.split("|"):
                        part = part.strip()

                        if part == "":
                            missing_dates += 1
                            continue

                        if part in ["9999", "0"]:
                            placeholder_dates += 1
                            continue

                        if re.fullmatch(r"-?\d{1,4}", part):
                            year = int(part)

                        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", part):
                            full_dates += 1

                            try:
                                year = datetime.strptime(
                                    part, "%Y-%m-%d"
                                ).year
                            except ValueError:
                                invalid_dates += 1
                                continue

                        else:
                            invalid_dates += 1
                            continue

                        if year < -5000 or year > 2026:
                            invalid_dates += 1

    # Completeness
    record("Met", "completeness", "total_artworks", total)
    record("Met", "completeness", "missing_artist_names", int(missing_artist))
    record("Met", "completeness", "missing_nationalities", int(missing_nationality))
    record("Met", "completeness", "missing_wikidata_urls", int(missing_wikidata))

    record("Met", "completeness",
           "missing_date_entries", missing_dates)

    record("Met", "completeness",
           "placeholder_date_entries", placeholder_dates,
           "9999 and 0 treated as potential unknown-date placeholders")

    # Accuracy
    record("Met", "accuracy",
           "unparseable_or_implausible_date_entries",
           invalid_dates,
           "Automated plausibility check after separating multiple dates")

    # Consistency
    record("Met", "consistency", "duplicate_object_ids", duplicate_ids)

    record("Met", "consistency",
           "multiple_date_fields", multiple_date_fields,
           "Pipe-separated values are not necessarily errors")

    record("Met", "consistency",
           "full_date_entries", full_dates,
           "Full dates rather than year-only values")

    # Timeliness
    record("Met", "timeliness", "assessment_date",
           datetime.now(timezone.utc).date().isoformat(),
           "Assessment date is not the source's last update date")

else:
    print("Met dataset not found; skipping.")



# CLEVELAND MUSEUM
cle_path = RAW / "cleveland_artworks.json"

if cle_path.exists():
    with open(cle_path, encoding="utf-8") as f:
        obj = json.load(f)

    if isinstance(obj, list):
        artworks = obj
    elif isinstance(obj, dict):
        artworks = next(
            (obj[k] for k in ["data", "artworks", "results"]
             if isinstance(obj.get(k), list)),
            []
        )
    else:
        artworks = []

    total = len(artworks)
    missing_creators = 0
    duplicate_ids = 0
    total_creators = 0
    missing_creator_ids = 0
    missing_descriptions = 0
    missing_birth = 0
    missing_death = 0
    invalid_dates = 0
    reversed_dates = 0

    ids = set()
    creator_dates = {}

    def is_missing(value):
        return value is None or str(value).strip() == ""

    def parse_creator_year(value):
        if is_missing(value):
            return None

        value = str(value).strip()

        if re.fullmatch(r"-?\d{1,4}", value):
            year = int(value)
            if -5000 <= year <= 2026 and year != 0:
                return year

        return None

    for artwork in artworks:
        if not isinstance(artwork, dict):
            continue

        # Check artwork IDs
        artwork_id = artwork.get("id")

        if artwork_id is not None:
            if artwork_id in ids:
                duplicate_ids += 1
            ids.add(artwork_id)

        # Check creator information
        creators = artwork.get("creators") or []

        if not creators:
            missing_creators += 1

        for creator in creators:
            if not isinstance(creator, dict):
                continue

            total_creators += 1

            creator_id = creator.get("id")
            description = creator.get("description")
            birth = creator.get("birth_year")
            death = creator.get("death_year")

            # Completeness
            if is_missing(creator_id):
                missing_creator_ids += 1

            if is_missing(description):
                missing_descriptions += 1

            if is_missing(birth):
                missing_birth += 1

            if is_missing(death):
                missing_death += 1

            # Accuracy
            birth_year = parse_creator_year(birth)
            death_year = parse_creator_year(death)

            if not is_missing(birth) and birth_year is None:
                invalid_dates += 1

            if not is_missing(death) and death_year is None:
                invalid_dates += 1

            if birth_year is not None and death_year is not None:
                if death_year < birth_year:
                    reversed_dates += 1

            # Consistency across repeated creator IDs
            if not is_missing(creator_id):
                dates = creator_dates.setdefault(
                    creator_id,
                    {"birth": set(), "death": set()}
                )

                if birth_year is not None:
                    dates["birth"].add(birth_year)

                if death_year is not None:
                    dates["death"].add(death_year)

    conflicting_birth = sum(
        len(dates["birth"]) > 1
        for dates in creator_dates.values()
    )

    conflicting_death = sum(
        len(dates["death"]) > 1
        for dates in creator_dates.values()
    )

    # Completeness
    record("Cleveland", "completeness",
           "total_artworks", total)

    record("Cleveland", "completeness",
           "artworks_without_creators", missing_creators)

    record("Cleveland", "completeness",
           "total_creator_entries", total_creators)

    record("Cleveland", "completeness",
           "missing_creator_ids", missing_creator_ids)

    record("Cleveland", "completeness",
           "missing_creator_descriptions", missing_descriptions)

    record("Cleveland", "completeness",
           "missing_birth_years", missing_birth)

    record("Cleveland", "completeness",
           "missing_death_years", missing_death)

    # Accuracy
    record("Cleveland", "accuracy",
           "unparseable_or_implausible_dates", invalid_dates,
           "Automated plausibility check, not external verification")

    record("Cleveland", "accuracy",
           "death_before_birth", reversed_dates)

    # Consistency
    record("Cleveland", "consistency",
           "duplicate_artwork_ids", duplicate_ids)

    record("Cleveland", "consistency",
           "unique_creator_ids", len(creator_dates))

    record("Cleveland", "consistency",
           "creator_ids_with_conflicting_birth_years",
           conflicting_birth)

    record("Cleveland", "consistency",
           "creator_ids_with_conflicting_death_years",
           conflicting_death)

    # Timeliness
    update_dates = pd.to_datetime(
        pd.Series([
            artwork.get("updated_at")
            for artwork in artworks
            if isinstance(artwork, dict)
        ]),
        errors="coerce",
        utc=True
    )

    valid_dates = update_dates.dropna()
    assessment_date = pd.Timestamp.now(tz="UTC")

    record("Cleveland", "timeliness",
           "assessment_date",
           assessment_date.date().isoformat())

    record("Cleveland", "timeliness",
           "missing_or_unparseable_update_dates",
           int(update_dates.isna().sum()))

    if not valid_dates.empty:
        record("Cleveland", "timeliness",
               "earliest_record_update",
               valid_dates.min().date().isoformat())

        record("Cleveland", "timeliness",
               "latest_record_update",
               valid_dates.max().date().isoformat())

        age_days = (assessment_date - valid_dates).dt.days

        record("Cleveland", "timeliness",
               "median_days_since_record_update",
               float(age_days.median()))

        record("Cleveland", "timeliness",
               "records_not_updated_in_past_year",
               int((age_days > 365).sum()),
               "Record age does not necessarily indicate outdated information")
else:
    print("Cleveland dataset not found; skipping.")



# WIKIDATA
wiki_path = RAW / "wikidata_artists.json"

if wiki_path.exists():
    with open(wiki_path, encoding="utf-8") as f:
        obj = json.load(f)

    if isinstance(obj, dict):
        bindings = obj.get("results", {}).get("bindings", [])
    elif isinstance(obj, list):
        bindings = obj
    else:
        bindings = []

    total = len(bindings)
    invalid_dates = 0
    reversed_dates = 0
    invalid_artist_ids = 0
    artist_info = {}

    def wiki_value(row, field):
        return row.get(field, {}).get("value", "").strip()

    def parse_wiki_year(value):
        match = re.fullmatch(
            r"([+-]?\d{4,})-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",
            value
        )

        if match:
            year = int(match.group(1))
            if -5000 <= year <= 2026:
                return year

        return None

    # Completeness
    record("Wikidata", "completeness",
           "total_binding_rows", total)

    fields = [
        "artist", "artistLabel", "birthDate",
        "deathDate", "country", "countryLabel"
    ]

    for field in fields:
        missing_count = sum(
            not wiki_value(row, field)
            for row in bindings
        )

        record("Wikidata", "completeness",
               f"missing_{field}", missing_count)

    for row in bindings:
        artist = wiki_value(row, "artist")
        birth = wiki_value(row, "birthDate")
        death = wiki_value(row, "deathDate")
        country = wiki_value(row, "country")

        # Check Wikidata identifier format
        valid_id = re.fullmatch(
            r"https?://www\.wikidata\.org/entity/Q[1-9]\d*",
            artist
        )

        if artist and not valid_id:
            invalid_artist_ids += 1

        # Accuracy
        birth_year = parse_wiki_year(birth)
        death_year = parse_wiki_year(death)

        if birth and birth_year is None:
            invalid_dates += 1

        if death and death_year is None:
            invalid_dates += 1

        if birth_year is not None and death_year is not None:
            if death_year < birth_year:
                reversed_dates += 1

        # Consistency across artist IDs
        if valid_id:
            qid = artist.rsplit("/", 1)[-1]

            info = artist_info.setdefault(
                qid,
                {
                    "birth": set(),
                    "death": set(),
                    "country": set()
                }
            )

            if birth_year is not None:
                info["birth"].add(birth_year)

            if death_year is not None:
                info["death"].add(death_year)

            if country:
                info["country"].add(country)

    conflicting_birth = sum(
        len(info["birth"]) > 1
        for info in artist_info.values()
    )

    conflicting_death = sum(
        len(info["death"]) > 1
        for info in artist_info.values()
    )

    multiple_countries = sum(
        len(info["country"]) > 1
        for info in artist_info.values()
    )

    # Accuracy
    record("Wikidata", "accuracy",
           "unparseable_or_implausible_dates",
           invalid_dates,
           "Timestamp format and year plausibility check")

    record("Wikidata", "accuracy",
           "death_before_birth", reversed_dates)

    record("Wikidata", "accuracy",
           "malformed_artist_ids", invalid_artist_ids)

    # Consistency
    record("Wikidata", "consistency",
           "exact_duplicate_binding_rows",
           total - len({
               json.dumps(row, sort_keys=True)
               for row in bindings
           }),
           "Repeated artist IDs may represent multiple properties")

    record("Wikidata", "consistency",
           "unique_artist_ids", len(artist_info))

    record("Wikidata", "consistency",
           "artists_with_conflicting_birth_years",
           conflicting_birth)

    record("Wikidata", "consistency",
           "artists_with_conflicting_death_years",
           conflicting_death)

    record("Wikidata", "consistency",
           "artists_with_multiple_countries",
           multiple_countries,
           "Multiple citizenships may be legitimate")

    # Timeliness
    record("Wikidata", "timeliness", "assessment_date",
           datetime.now(timezone.utc).date().isoformat(),
           "Query retrieval timestamp not independently verified")

else:
    print("Wikidata dataset not found; skipping.")


output = RESULTS / "preliminary_quality.csv"
pd.DataFrame(rows).to_csv(output, index=False)

print(f"\nSaved {len(rows)} assessment metrics to {output}")
print(pd.DataFrame(rows).to_string(index=False))
