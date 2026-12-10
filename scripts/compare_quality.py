
from pathlib import Path
import pandas as pd

RESULTS = Path("results")

before = pd.read_csv(RESULTS / "preliminary_quality.csv")
after = pd.read_csv(RESULTS / "cleaned_quality.csv")

comparison = before.merge(
    after,
    on=["dataset", "dimension", "metric"],
    how="outer",
    suffixes=("_before", "_after"),
    validate="one_to_one"
)

comparison = comparison.rename(columns={
    "value_before": "before_cleaning",
    "value_after": "after_cleaning"
})

comparison["change"] = (
    pd.to_numeric(comparison["after_cleaning"], errors="coerce")
    - pd.to_numeric(comparison["before_cleaning"], errors="coerce")
)

comparison.to_csv(
    RESULTS / "quality_comparison.csv",
    index=False
)

changed = comparison[
    comparison["change"].notna()
    & comparison["change"].ne(0)
]

print(changed[
    ["dataset", "metric", "before_cleaning",
     "after_cleaning", "change"]
].to_string(index=False))
