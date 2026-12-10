
from pathlib import Path
import hashlib
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"

DATASETS = [
    {
        "filename": "met_artworks.csv",
        "checksum": "met_sha256.txt",
        "url": "https://uofi.box.com/shared/static/er1olgxk2bb2677twjwszow92jivjxrz.csv",
    },
    {
        "filename": "cleveland_artworks.json",
        "checksum": "cleveland_sha256.txt",
        "url": "https://uofi.box.com/shared/static/iaigc1ednoc7vbmlbx0pbcs8ajb1exoh.json",
    },
]


def calculate_sha256(path):
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def download_dataset(dataset):
    target = RAW_DIR / dataset["filename"]
    checksum_path = RAW_DIR / dataset["checksum"]

    expected = checksum_path.read_text(
        encoding="utf-8"
    ).strip().lower()

    if target.exists():
        if calculate_sha256(target) != expected:
            raise ValueError(f"Checksum mismatch: {target.name}")

        print(f"[VERIFIED] {target.name}")
        print("[SKIPPED] Existing dataset")
        return

    temporary = target.with_suffix(target.suffix + ".part")

    print(f"[DOWNLOADING] {target.name}", flush=True)

    try:
        request = urllib.request.Request(
            dataset["url"],
            headers={"User-Agent": "IS477-Workflow/1.0"},
        )

        with urllib.request.urlopen(request, timeout=60) as response:
            if response.headers.get_content_type() == "text/html":
                raise ValueError("Box returned HTML instead of data")

            with temporary.open("wb") as file:
                while True:
                    chunk = response.read(1024 * 1024)

                    if not chunk:
                        break

                    file.write(chunk)

        if calculate_sha256(temporary) != expected:
            raise ValueError(f"Checksum mismatch: {target.name}")

        temporary.replace(target)

        print(f"[DOWNLOADED] {target.name}")
        print(f"[VERIFIED] {target.name}")

    finally:
        if temporary.exists():
            temporary.unlink()


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    for dataset in DATASETS:
        download_dataset(dataset)

    print("Box dataset preparation complete.")


if __name__ == "__main__":
    main()
