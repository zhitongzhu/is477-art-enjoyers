
import csv
import json
import re
from pathlib import Path
from datetime import datetime
from collections import Counter

import pandas as pd

RAW = Path("data/raw")
CLEAN = Path("data/cleaned")
RESULTS = Path("results")

CLEAN.mkdir(parents=True, exist_ok=True)
RESULTS.mkdir(exist_ok=True)

summary = Counter()
issues = []
CURRENT_YEAR = datetime.now().year


def flag(dataset, record_id, field, value, issue):
    issues.append({
        "dataset": dataset,
        "record_id": record_id,
        "field": field,
        "original_value": value,
        "issue": issue
    })


def clean_year(value, dataset, record_id, field):
    if value is None or str(value).strip() == "":
        return None

    text = str(value).strip()

    if text in ["9999", "0"]:
        summary[dataset, "placeholders_removed"] += 1
        return None

    if re.fullmatch(r"-?\d{1,4}", text):
        year = int(text)

    elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        try:
            year = datetime.strptime(text, "%Y-%m-%d").year
        except ValueError:
            year = None

        if year is not None:
            summary[dataset, "full_dates_normalized"] += 1

    else:
        year = None

    if year is None or year < -5000 or year > CURRENT_YEAR:
        summary[dataset, "invalid_dates_removed"] += 1
        flag(dataset, record_id, field, value,
             "Unparseable or implausible date")
        return None

    return year


# Metropolitan Museum

print("Cleaning Met dataset...")

met_output = CLEAN / "met_artworks.csv"

for i, chunk in enumerate(pd.read_csv(
    RAW / "met_artworks.csv",
    chunksize=10000,
    dtype=str,
    keep_default_na=False,
    low_memory=False,
    encoding="utf-8-sig"
)):
    summary["Met", "artworks_processed"] += len(chunk)

    for col in ["Artist Begin Date", "Artist End Date"]:
        cleaned_values = []

        for record_id, value in zip(chunk["Object ID"], chunk[col]):
            parts = []

            for part in value.split("|"):
                year = clean_year(part, "Met", record_id, col)
                parts.append("" if year is None else str(year))

            cleaned_values.append("|".join(parts))

        chunk[col] = cleaned_values

    chunk.to_csv(
        met_output,
        mode="w" if i == 0 else "a",
        header=(i == 0),
        index=False
    )


# Cleveland Museum

print("Cleaning Cleveland dataset...")

with open(RAW / "cleveland_artworks.json", encoding="utf-8") as f:
    cleveland = json.load(f)

artworks = (
    cleveland["data"]
    if isinstance(cleveland, dict)
    else cleveland
)

for artwork in artworks:
    summary["Cleveland", "artworks_processed"] += 1

    for creator in artwork.get("creators") or []:
        summary["Cleveland", "creator_entries_processed"] += 1

        creator_id = creator.get("id")

        birth = clean_year(
            creator.get("birth_year"),
            "Cleveland", creator_id, "birth_year"
        )

        death = clean_year(
            creator.get("death_year"),
            "Cleveland", creator_id, "death_year"
        )

        if birth is not None and death is not None and death < birth:
            summary["Cleveland", "chronology_conflicts_flagged"] += 1

            flag("Cleveland", creator_id,
                 "birth_year/death_year",
                 f"{birth}/{death}",
                 "Death year precedes birth year")

        creator["birth_year"] = None if birth is None else str(birth)
        creator["death_year"] = None if death is None else str(death)

with open(CLEAN / "cleveland_artworks.json", "w", encoding="utf-8") as f:
    json.dump(cleveland, f, ensure_ascii=False)


# Wikidata

print("Cleaning Wikidata dataset...")

with open(RAW / "wikidata_artists.json", encoding="utf-8") as f:
    bindings = json.load(f)

for row in bindings:
    summary["Wikidata", "binding_rows_processed"] += 1

    artist_id = row["artist"]["value"]
    years = {}

    for field in ["birthDate", "deathDate"]:
        if field not in row:
            continue

        value = row[field].get("value", "")

        if "genid" in value or row[field].get("type") == "bnode":
            summary["Wikidata", "unknown_dates_removed"] += 1
            row.pop(field)
            continue

        match = re.fullmatch(
            r"(-?\d{1,4})-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",
            value
        )

        if match:
            year = int(match.group(1))
        else:
            year = None

        if year is None or year < -5000 or year > CURRENT_YEAR:
            summary["Wikidata", "invalid_dates_removed"] += 1

            flag("Wikidata", artist_id, field, value,
                 "Unparseable or implausible timestamp")

            row.pop(field)
        else:
            years[field] = year

    birth = years.get("birthDate")
    death = years.get("deathDate")

    if birth is not None and death is not None and death < birth:
        summary["Wikidata", "chronology_conflicts_flagged"] += 1

        flag("Wikidata", artist_id,
             "birthDate/deathDate",
             f"{birth}/{death}",
             "Death year precedes birth year")

unique_bindings = []
seen = set()

for row in bindings:
    key = json.dumps(row, sort_keys=True)

    if key in seen:
        summary["Wikidata", "duplicate_bindings_removed"] += 1
    else:
        seen.add(key)
        unique_bindings.append(row)

bindings = unique_bindings
with open(CLEAN / "wikidata_artists.json", "w", encoding="utf-8") as f:
    json.dump(bindings, f, ensure_ascii=False)

summary_rows = [
    {
        "dataset": dataset,
        "operation": operation,
        "count": count
    }
    for (dataset, operation), count in sorted(summary.items())
]

summary_df = pd.DataFrame(summary_rows)

summary_df.to_csv(
    RESULTS / "cleaning_summary.csv",
    index=False
)

pd.DataFrame(
    issues,
    columns=[
        "dataset", "record_id", "field",
        "original_value", "issue"
    ]
).to_csv(
    RESULTS / "unresolved_quality_issues.csv",
    index=False
)

print("\nCleaning completed.")
print(summary_df.to_string(index=False))
print("\nCleaned datasets saved to data/cleaned/")
print("Cleaning reports saved to results/")
