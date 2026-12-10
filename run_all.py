
from pathlib import Path
import argparse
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
        raise FileNotFoundError(f"Missing script: {script}")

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
        raise ValueError(
            f"Invalid checksum: {checksum_path.name}"
        )

    sha256 = hashlib.sha256()

    with data_path.open("rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            sha256.update(chunk)

    actual = sha256.hexdigest()

    if actual != expected:
        raise ValueError(
            f"Checksum mismatch: {data_path.name}"
        )

    print(f"[VERIFIED] {data_path.name}")


def main():
    parser = argparse.ArgumentParser(
        description="Museum data workflow orchestrator"
    )

    parser.add_argument(
        "--allow-wikidata-mismatch",
        action="store_true",
        help="Allow preliminary analysis despite Wikidata checksum mismatch",
    )

    args = parser.parse_args()
    preliminary = False

    print("Starting IS 477 museum data workflow")

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    try:
        print("\n[STAGE 1] Box dataset preparation", flush=True)
        run_script("download_box.py")

        print("\n[STAGE 2] Data integrity verification", flush=True)

        for data_name, checksum_name in DATASETS:
            try:
                verify_checksum(
                    RAW_DIR / data_name,
                    RAW_DIR / checksum_name,
                )
            except ValueError as error:
                if (
                    data_name == "wikidata_artists.json"
                    and args.allow_wikidata_mismatch
                    and str(error).startswith("Checksum mismatch:")
                ):
                    preliminary = True
                    print(f"[WARNING] {error}")
                    print("[WARNING] Preliminary analysis only.")
                else:
                    raise

        print("\n[STAGE 3] Data quality assessment", flush=True)
        run_script("assess_quality.py")

        print("\n[STAGE 4] Data integration", flush=True)
        run_script(
            "integrate.py",
            "--out", "results/analysis_input",
            "--integrated-out", "data/integrated",
            "--year-tolerance", "2",
            "--seed", "477",
        )

        print("\n[STAGE 5] Data analysis", flush=True)
        run_script("analyze_data.py")

        print("\n[STAGE 6] Visualization", flush=True)
        run_script("visualize.py")

    except (
        OSError,
        ValueError,
        RuntimeError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"[FAILED] {error}", file=sys.stderr)
        return 1

    if preliminary:
        print("\n[WARNING] Preliminary workflow completed.")
        print("Wikidata integrity remains unverified.")
    else:
        print("\n[SUCCESS] All workflow stages completed.")

    return 0


if __name__ == "__main__":
    sys.exit(main())