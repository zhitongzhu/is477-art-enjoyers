
from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "results/analysis"
OUT = ROOT / "results/figures"

OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150,
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False
})

COLORS = ["#35618D", "#D18B47"]


def save_figure(fig, filename):
    fig.tight_layout()
    fig.savefig(
        OUT / filename,
        dpi=200,
        bbox_inches="tight"
    )
    plt.close(fig)
    print(f"[SAVED] {filename}")


# RQ1: Nationality distribution
def plot_nationality():
    df = pd.read_csv(
        INPUT / "nationality_distribution.csv"
    )

    top = (
        df[df["nationality"] != "Unknown"]
        .groupby("nationality")["artist_count"]
        .sum()
        .nlargest(10)
        .index
    )

    table = df[df["nationality"].isin(top)].pivot(
        index="nationality",
        columns="museum",
        values="percentage"
    ).fillna(0)

    table = table.reindex(top)
    table = table.reindex(
        columns=["met", "cleveland"]
    )
    table.columns = ["Met", "Cleveland"]

    ax = table.plot(
        kind="barh",
        figsize=(11, 7),
        color=COLORS
    )

    ax.invert_yaxis()
    ax.set_title(
        "Artist Nationality Distribution by Museum"
    )
    ax.set_xlabel("Percentage of all identified artists (%)")
    ax.set_ylabel("Nationality")
    ax.legend(title="Museum")

    save_figure(
        ax.figure,
        "nationality_distribution.png"
    )


# RQ2: Historical representation
def plot_historical():
    df = pd.read_csv(
        INPUT / "historical_representation.csv"
    )

    periods = [
        "Before 1500",
        "1500-1699",
        "1700-1799",
        "1800-1899",
        "1900-1949",
        "1950-1999",
        "2000 and later"
    ]

    top = (
        df[df["nationality"] != "Unknown"]
        .groupby("nationality")["artist_count"]
        .sum()
        .nlargest(5)
        .index.tolist()
    )

    df["category"] = df["nationality"].where(
        df["nationality"].isin(top + ["Unknown"]),
        "Other"
    )

    fig, axes = plt.subplots(
        2, 1,
        figsize=(12, 10),
        sharex=True
    )

    for ax, museum in zip(
        axes, ["met", "cleveland"]
    ):
        subset = df[df["museum"] == museum]

        table = subset.pivot_table(
            index="period",
            columns="category",
            values="artist_count",
            aggfunc="sum",
            fill_value=0
        )

        table = table.reindex(
            index=periods,
            columns=top + ["Other", "Unknown"],
            fill_value=0
        )

        table = table.div(
            table.sum(axis=1).replace(0, float("nan")),
            axis=0
        ).fillna(0) * 100

        table.plot(
            kind="bar",
            stacked=True,
            ax=ax,
            colormap="tab20"
        )

        ax.set_title(
            "Metropolitan Museum of Art"
            if museum == "met"
            else "Cleveland Museum of Art"
        )

        ax.set_ylabel("Artist share (%)")
        ax.set_ylim(0, 100)
        ax.legend(
            title="Nationality",
            bbox_to_anchor=(1.02, 1),
            loc="upper left"
        )

    axes[-1].set_xlabel("Artwork creation period")
    axes[-1].tick_params(axis="x", rotation=30)

    fig.suptitle(
        "Artist Representation Across Historical Periods",
        fontsize=15
    )

    save_figure(
        fig,
        "historical_representation.png"
    )


# RQ3: Shared artists
def plot_shared_artists():
    df = pd.read_csv(
        INPUT / "shared_artists.csv"
    )

    df = df.nlargest(10, "total_artworks")

    table = df.set_index(
        "artist_name"
    )[["met", "cleveland"]]

    table.columns = ["Met", "Cleveland"]

    ax = table.plot(
        kind="barh",
        figsize=(12, 7),
        color=COLORS
    )

    ax.invert_yaxis()
    ax.set_title(
        "Top 10 Shared Artists by Combined Artwork Count"
    )
    ax.set_xlabel("Number of distinct artworks")
    ax.set_ylabel("Artist")
    ax.legend(title="Museum")

    save_figure(
        ax.figure,
        "shared_artists.png"
    )


# RQ4: Biographical completeness
def plot_completeness():
    df = pd.read_csv(
        INPUT / "biographical_completeness.csv"
    )

    df["label"] = (
        df["museum"].replace({
            "met": "Met",
            "cleveland": "Cleveland"
        })
        + " - "
        + df["field"].replace({
            "birth_year": "Birth year",
            "death_year": "Death year"
        })
    )

    table = df.set_index("label")[
        ["before_pct", "after_pct"]
    ]

    table.columns = [
        "Before Wikidata",
        "After Wikidata"
    ]

    ax = table.plot(
        kind="bar",
        figsize=(11, 6),
        color=["#A6ADB5", "#39846A"]
    )

    ax.set_title(
        "Biographical Completeness Before and After Wikidata"
    )
    ax.set_ylabel("Completeness (%)")
    ax.set_xlabel("")
    ax.set_ylim(0, 110)
    ax.tick_params(axis="x", rotation=15)

    for container in ax.containers:
        ax.bar_label(
            container,
            fmt="%.1f%%",
            padding=3,
            fontsize=9
        )

    save_figure(
        ax.figure,
        "biographical_completeness.png"
    )


def main():
    print("Generating visualizations")

    plot_nationality()
    plot_historical()
    plot_shared_artists()
    plot_completeness()

    print("\nAll four visualizations completed.")
    print(f"Figures saved to: {OUT}")


if __name__ == "__main__":
    main()
