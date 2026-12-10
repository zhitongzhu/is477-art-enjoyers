
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

DATASETS = {
    "Metropolitan Museum of Art": (
        "met_artworks.csv",
        "met_sha256.txt"
    ),
    "Cleveland Museum of Art": (
        "cleveland_artworks.json",
        "cleveland_sha256.txt"
    ),
    "Wikidata": (
        "wikidata_artists.json",
        "wikidata_sha256.txt"
    )
}


def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


def verify_dataset(name, filename, checksum_filename):
    data_path = RAW_DIR / filename
    checksum_path = RAW_DIR / checksum_filename

    print(f"\nChecking {name}...")

    if not data_path.exists():
        print(f"FAIL: Dataset not found: {data_path}")
        return False

    if not checksum_path.exists():
        print(f"FAIL: Checksum not found: {checksum_path}")
        return False

    expected = checksum_path.read_text().strip().split()[0]
    actual = calculate_sha256(data_path)

    print(f"Expected: {expected}")
    print(f"Actual:   {actual}")

    if actual == expected:
        print("PASS: SHA-256 checksum matches")
        return True

    print("FAIL: SHA-256 checksum mismatch")
    return False


def main():
    results = []

    for name, (filename, checksum) in DATASETS.items():
        passed = verify_dataset(
            name, filename, checksum
        )
        results.append(passed)

    print("\nIntegrity Verification Summary")
    print(f"Passed: {sum(results)}/{len(results)}")

    if all(results):
        print("All datasets passed verification.")
        return 0

    print("One or more datasets failed verification.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
