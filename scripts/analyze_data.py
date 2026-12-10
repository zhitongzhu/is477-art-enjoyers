
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "data/integrated/artwork_artist_integrated.csv"
OUT = ROOT / "results/analysis"

OUT.mkdir(parents=True, exist_ok=True)


def load_data():
    df = pd.read_csv(INPUT, low_memory=False)

    df = df[
        df["unified_artist_id"].notna()
        & df["match_status"].ne("excluded_anonymous")
    ].copy()

    df["nationality"] = (
        df["nationality_museum"]
        .fillna("Unknown")
        .str.strip()
        .replace("", "Unknown")
    )

    return df


# RQ1: Nationality distribution
def nationality_distribution(df):
    artists = df[
        ["museum", "unified_artist_id", "nationality"]
    ].drop_duplicates()

    # Keep conflicting nationality labels explicit.
    artists = artists.groupby(
        ["museum", "unified_artist_id"]
    )["nationality"].agg(
        lambda x: " | ".join(
            sorted(set(x) - {"Unknown"})
        ) or "Unknown"
    ).reset_index()

    result = artists.groupby(
        ["museum", "nationality"]
    ).size().reset_index(name="artist_count")

    result["percentage"] = (
        result["artist_count"]
        / result.groupby("museum")["artist_count"].transform("sum")
        * 100
    ).round(2)

    result = result.sort_values(
        ["museum", "artist_count"],
        ascending=[True, False]
    )

    result.to_csv(
        OUT / "nationality_distribution.csv",
        index=False
    )

    print("[SUCCESS] RQ1: Nationality distribution")


# RQ2: Historical representation
def historical_representation(df):
    data = df.copy()

    data["year"] = pd.to_numeric(
        data["object_begin_date"], errors="coerce"
    )

    data["period"] = pd.cut(
        data["year"],
        bins=[
            float("-inf"), 1500, 1700, 1800,
            1900, 1950, 2000, float("inf")
        ],
        labels=[
            "Before 1500", "1500-1699", "1700-1799",
            "1800-1899", "1900-1949", "1950-1999",
            "2000 and later"
        ],
        right=False
    )

    data = data.dropna(subset=["period"])

    artists = data[
        ["museum", "period", "unified_artist_id", "nationality"]
    ].drop_duplicates()

    artists = artists.groupby(
        ["museum", "period", "unified_artist_id"],
        observed=True
    )["nationality"].agg(
        lambda x: " | ".join(
            sorted(set(x) - {"Unknown"})
        ) or "Unknown"
    ).reset_index()

    result = artists.groupby(
        ["museum", "period", "nationality"],
        observed=True
    ).size().reset_index(name="artist_count")

    result["percentage"] = (
        result["artist_count"]
        / result.groupby(
            ["museum", "period"], observed=True
        )["artist_count"].transform("sum")
        * 100
    ).round(2)

    result.to_csv(
        OUT / "historical_representation.csv",
        index=False
    )

    print("[SUCCESS] RQ2: Historical representation")


# RQ3: Artists represented in both museums
def shared_artists(df):
    data = df[
        df["museum"].ne("cleveland")
        | df["match_status"].isin(["confirmed", "probable_fuzzy"])
    ]

    counts = data.groupby(
        ["unified_artist_id", "museum"]
    )["artwork_id"].nunique().unstack(fill_value=0)

    counts = counts.reindex(
        columns=["met", "cleveland"],
        fill_value=0
    )

    shared = counts[
        (counts["met"] > 0)
        & (counts["cleveland"] > 0)
    ].copy()

    names = data.groupby(
        "unified_artist_id"
    )["artist_name"].first()

    shared["artist_name"] = names
    shared["total_artworks"] = (
        shared["met"] + shared["cleveland"]
    )

    shared["difference_met_minus_cleveland"] = (
        shared["met"] - shared["cleveland"]
    )

    shared = shared.sort_values(
        "total_artworks", ascending=False
    ).reset_index()

    shared.to_csv(
        OUT / "shared_artists.csv",
        index=False
    )

    print(f"[SUCCESS] RQ3: {len(shared)} shared artist IDs")


# RQ4: Biographical completeness
def biographical_completeness(df):
    records = []

    for museum, group in df.groupby("museum"):
        fields = [
            "birth_year_museum", "birth_year",
            "death_year_museum", "death_year"
        ]

        available = (
            group[fields].notna()
            .groupby(group["unified_artist_id"])
            .any()
        )

        n = len(available)

        for field in ["birth_year", "death_year"]:
            before = available[field + "_museum"].mean() * 100
            after = available[field].mean() * 100

            records.append({
                "museum": museum,
                "field": field,
                "distinct_artists": n,
                "before_pct": round(before, 2),
                "after_pct": round(after, 2),
                "improvement_pp": round(after - before, 2)
            })

    pd.DataFrame(records).to_csv(
        OUT / "biographical_completeness.csv",
        index=False
    )

    print("[SUCCESS] RQ4: Biographical completeness")


def main():
    print("Starting museum data analysis")

    df = load_data()

    print(f"Eligible integrated rows: {len(df):,}")

    nationality_distribution(df)
    historical_representation(df)
    shared_artists(df)
    biographical_completeness(df)

    print("\nAll four analyses completed.")
    print(f"Results saved to: {OUT}")


if __name__ == "__main__":
    main()
