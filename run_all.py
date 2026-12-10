
from pathlib import Path
import hashlib
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"

DATASETS = [
    ("met_artworks.csv", "met_sha256.txt"),
    ("cleveland_artworks.json", "cleveland_sha256.txt"),
    ("wikidata_artists.json", "wikidata_sha256.txt"),
]


def run_script(script, *args):
    path = ROOT / "scripts" / script

    if not path.is_file():
        raise FileNotFoundError(f"Missing script: {path}")

    subprocess.run(
        [sys.executable, str(path), *args],
        cwd=ROOT,
        check=True,
    )


def verify_checksum(data_path, checksum_path):
    expected = checksum_path.read_text(
        encoding="utf-8"
    ).strip().lower()

    if len(expected) != 64:
        raise ValueError(f"Invalid checksum: {checksum_path}")

    sha256 = hashlib.sha256()

    with data_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    actual = sha256.hexdigest()

    if actual != expected:
        raise ValueError(
            f"Checksum mismatch: {data_path.name}\n"
            f"Expected: {expected}\n"
            f"Actual: {actual}"
        )

    print(f"[VERIFIED] {data_path.name}", flush=True)


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    try:
        print("\n[1/10] Dataset acquisition", flush=True)
        run_script("download_box.py")

        print("\n[2/10] SHA-256 integrity verification", flush=True)

        for data_name, checksum_name in DATASETS:
            verify_checksum(
                RAW_DIR / data_name,
                RAW_DIR / checksum_name,
            )

        print("\n[3/10] Source data quality assessment", flush=True)
        run_script("assess_quality.py")

        print("\n[4/10] Data cleaning", flush=True)
        run_script("clean_data.py")

        print("\n[5/10] Post-cleaning quality assessment", flush=True)
        run_script("assess_cleaned_quality.py")

        print("\n[6/10] Quality comparison", flush=True)
        run_script("compare_quality.py")

        print("\n[7/10] Data integration and record linkage", flush=True)
        run_script(
            "integrate.py",
            "--met", "data/cleaned/met_artworks.csv",
            "--cleveland", "data/cleaned/cleveland_artworks.json",
            "--wikidata", "data/cleaned/wikidata_artists.json",
            "--out", "results/integration",
            "--integrated-out", "data/integrated",
            "--year-tolerance", "2",
            "--sample-cleveland", "0",
            "--seed", "477",
        )

        print("\n[8/10] Post-integration quality assessment", flush=True)
        run_script(
            "assess_integration.py",
            "--results", "results/integration",
            "--integrated",
            "data/integrated/artwork_artist_integrated.csv",
        )

        print("\n[9/10] Data analysis", flush=True)
        run_script("analyze_data.py")

        print("\n[10/10] Data visualization", flush=True)
        run_script("visualize.py")
    except (
        OSError,
        ValueError,
        RuntimeError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"\n[FAILED] {error}")
        return 1

    print("\n[SUCCESS] All workflow stages completed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
