
import hashlib
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

FILES = {
    "met_artworks.csv": {
        "url": "https://uofi.box.com/shared/static/er1olgxk2bb2677twjwszow92jivjxrz.csv",
        "checksum": "met_sha256.txt"
    },
    "cleveland_artworks.json": {
        "url": "https://uofi.box.com/shared/static/iaigc1ednoc7vbmlbx0pbcs8ajb1exoh.json",
        "checksum": "cleveland_sha256.txt"
    }
}


def calculate_sha256(path):
    sha256 = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def download_file(filename, url, checksum_file):
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    destination = RAW_DIR / filename
    temporary = RAW_DIR / (filename + ".part")
    expected = (
        RAW_DIR / checksum_file
    ).read_text().strip().split()[0]

    if destination.exists():
        if calculate_sha256(destination) == expected:
            print(f"{filename}: already verified")
            return
        print(f"{filename}: existing file is invalid")

    if not url.startswith("https://"):
        raise ValueError(f"Invalid download URL for {filename}")

    print(f"Downloading {filename}...")

    try:
        with requests.get(
            url, stream=True, timeout=(30, 120)
        ) as response:
            response.raise_for_status()

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "text/html" in content_type:
                raise RuntimeError(
                    "Box returned HTML instead of a data file"
                )

            with open(temporary, "wb") as output:
                for chunk in response.iter_content(
                    chunk_size=1024 * 1024
                ):
                    if chunk:
                        output.write(chunk)

        actual = calculate_sha256(temporary)

        if actual != expected:
            raise RuntimeError(
                f"Checksum mismatch for {filename}\n"
                f"Expected: {expected}\n"
                f"Actual: {actual}"
            )

        temporary.replace(destination)
        print(f"{filename}: download verified")

    finally:
        temporary.unlink(missing_ok=True)


def main():
    for filename, info in FILES.items():
        download_file(
            filename,
            info["url"],
            info["checksum"]
        )

    print("\nAll Box downloads verified successfully.")


if __name__ == "__main__":
    main()
