"""
Post-integration data quality assessment.

Reads the outputs of scripts/integrate.py and measures the quality of the
integrated data on the four required dimensions: accuracy, completeness,
consistency, and timeliness.

Usage (from the repository root, after scripts/integrate.py):
    python scripts/assess_integration.py

Inputs:
    data/integrated/artwork_artist_integrated.csv
    results/integration/artists_integrated.csv
    results/integration/met_wikidata_links.csv
    results/integration/cleveland_matches.csv
    results/integration/cleveland_match_candidates.csv
    results/integration/match_summary.json

Outputs:
    results/integration/post_integration_quality.csv   (one row per metric)
"""

import argparse
import json
from pathlib import Path

import pandas as pd


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--results", default="results/integration")
    p.add_argument("--integrated", default="data/integrated/artwork_artist_integrated.csv")
    args = p.parse_args()
    res = Path(args.results)

    rows = []

    def record(dimension, metric, value, notes=""):
        rows.append({"dimension": dimension, "metric": metric,
                     "value": value, "notes": notes})

    integrated = pd.read_csv(args.integrated, dtype={"artwork_id": str},
                             keep_default_na=True, low_memory=False)
    artists = pd.read_csv(res / "artists_integrated.csv", low_memory=False)
    met_wd = pd.read_csv(res / "met_wikidata_links.csv", low_memory=False)
    matches = pd.read_csv(res / "cleveland_matches.csv", dtype=str)
    summary = json.loads((res / "match_summary.json").read_text(encoding="utf-8"))

    # ------------------------------------------------------------------
    # ACCURACY: do linked records agree on independent attributes?
    # ------------------------------------------------------------------
    linked = met_wd[met_wd["link_status"] != "qid_not_in_wikidata_file"]
    both_b = linked.dropna(subset=["birth_year_met", "birth_year_wd"])
    both_d = linked.dropna(subset=["death_year_met", "death_year_wd"])
    record("accuracy", "met_wikidata_birth_exact_agreement_pct",
           pct((both_b["birth_year_met"] == both_b["birth_year_wd"]).sum(), len(both_b)),
           f"QID-linked Met artists with a birth year on both sides (n={len(both_b)})")
    record("accuracy", "met_wikidata_birth_within_2y_pct",
           pct(((both_b["birth_year_met"] - both_b["birth_year_wd"]).abs() <= 2).sum(), len(both_b)))
    record("accuracy", "met_wikidata_death_within_2y_pct",
           pct(((both_d["death_year_met"] - both_d["death_year_wd"]).abs() <= 2).sum(), len(both_d)),
           f"n={len(both_d)}")
    record("accuracy", "met_wikidata_links_with_date_conflict",
           int((met_wd["link_status"] == "confirmed_qid_date_conflict").sum()),
           "Identifier link kept; disagreement flagged in met_wikidata_links.csv")

    # Artists found in both museums: do the two museums agree with each other?
    both = artists[artists["in_both"]]
    cle_years = (integrated[integrated["museum"] == "cleveland"]
                 .dropna(subset=["birth_year_museum"])
                 .groupby("unified_artist_id")["birth_year_museum"].first())
    met_years = (integrated[integrated["museum"] == "met"]
                 .dropna(subset=["birth_year_museum"])
                 .groupby("unified_artist_id")["birth_year_museum"].first())
    pair = pd.concat([met_years.rename("met"), cle_years.rename("cle")], axis=1,
                     join="inner").loc[lambda d: d.index.isin(both["unified_artist_id"])]
    record("accuracy", "cross_museum_birth_exact_agreement_pct",
           pct((pair["met"] == pair["cle"]).sum(), len(pair)),
           f"Artists in both museums with a birth year in each (n={len(pair)})")

    # ------------------------------------------------------------------
    # COMPLETENESS
    # ------------------------------------------------------------------
    named = integrated[integrated["match_status"] != "excluded_anonymous"]
    for museum, grp in named.groupby("museum"):
        record("completeness", f"{museum}_creator_links_with_wikidata_qid_pct",
               pct(grp["qid"].notna().sum(), len(grp)),
               "Share of artwork-creator links that carry a Wikidata QID after integration")
    for museum, c in summary.get("completeness_by_distinct_artist", {}).items():
        for k, v in c.items():
            record("completeness", f"{museum}_{k}", v)
    total_cle = len(matches[matches["match_status"] != "excluded_anonymous"])
    linked_cle = matches["match_status"].isin(["confirmed", "probable_fuzzy"]).sum()
    record("completeness", "cleveland_creators_linked_pct", pct(linked_cle, total_cle),
           "confirmed + probable_fuzzy out of named Cleveland creators")
    record("completeness", "cleveland_creators_unmatched", int((matches["match_status"] == "unmatched").sum()),
           "Mostly Cleveland-only artists; Wikidata pull was seeded from Met QIDs")

    # ------------------------------------------------------------------
    # CONSISTENCY: structural checks on the integrated data
    # ------------------------------------------------------------------
    expected = summary["met"]["creator_mentions"] + summary["cleveland"]["creator_mentions"]
    record("consistency", "integrated_rows_equal_source_links", bool(len(integrated) == expected),
           f"{len(integrated)} rows vs {expected} Met + Cleveland creator links (no join inflation)")
    dup_keys = integrated.duplicated(["museum", "artwork_id", "position"]).sum()
    record("consistency", "duplicate_artwork_creator_keys", int(dup_keys))
    qid_per_artist = (integrated.dropna(subset=["qid"])
                      .groupby("unified_artist_id")["qid"].nunique())
    record("consistency", "unified_artists_with_more_than_one_qid", int((qid_per_artist > 1).sum()))
    record("consistency", "artist_table_unique_ids",
           bool(artists["unified_artist_id"].is_unique))
    nat = both.dropna(subset=["nationality_met", "nationality_cleveland"])
    record("consistency", "cross_museum_nationality_agreement_pct",
           pct((nat["nationality_met"].str.lower() == nat["nationality_cleveland"].str.lower()).sum(), len(nat)),
           f"Exact text agreement for artists in both museums (n={len(nat)}); "
           "differences are often vocabulary, e.g. 'American' vs 'American, born Germany'")
    record("consistency", "wikidata_artists_with_multiple_citizenships",
           summary["wikidata"]["multiple_countries"],
           "Kept as one '; '-separated field so counts are not inflated")

    # ------------------------------------------------------------------
    # TIMELINESS
    # ------------------------------------------------------------------
    stale = linked[linked["death_year_met"].isna() & linked["death_year_wd"].notna()]
    record("timeliness", "met_artists_alive_per_met_but_deceased_per_wikidata", len(stale),
           "Met record has no end date (or 9999) while Wikidata records a death: museum data lags")
    recent = stale[stale["death_year_wd"] >= 2020]
    record("timeliness", "of_which_died_2020_or_later", len(recent))
    record("timeliness", "source_snapshots",
           "Met MetObjects.csv and Cleveland data.json: bulk open-access snapshots (SHA-256 pinned); "
           "Wikidata: SPARQL pull 2026-11",
           "Fixed snapshots make results reproducible but not live")

    out = pd.DataFrame(rows)
    out.to_csv(res / "post_integration_quality.csv", index=False)
    print(out.to_string(index=False))
    print(f"\nSaved {len(out)} metrics to {res / 'post_integration_quality.csv'}")


if __name__ == "__main__":
    main()
