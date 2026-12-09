"""Step 1: download the three TIGER/Line files and verify them with SHA-256."""
import hashlib
import shutil
import sys
import urllib.request
import zipfile

from config import RAW, ROOT, ensure_dirs

FILES = {
    "zcta": {
        "file": "tl_2024_us_zcta520.zip",
        "url": "https://uofi.box.com/shared/static/o9tcd6bphao422iupo4o1os265j91vgk.zip",
    },
    "county": {
        "file": "tl_2024_us_county.zip",
        "url": "https://uofi.box.com/shared/static/myvv41r5x3ompxs3ywv59t0wax7p9sgy.zip",
    },
    "roads": {
        "file": "tl_2024_us_primaryroads.zip",
        "url": None,
    },
}
CHECKSUM_FILE = ROOT / "checksums.sha256"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(url, dest):
    if "REPLACE_WITH" in url:
        sys.exit(f"The Box link for {dest.name} has not been set in scripts/acquire.py")
    tmp = dest.with_suffix(".part")
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=300) as response, open(tmp, "wb") as out:
        shutil.copyfileobj(response, out)
    if not zipfile.is_zipfile(tmp):
        tmp.unlink()
        sys.exit(f"{url} did not return a zip file; check that the Box link is a direct (static) download link")
    tmp.rename(dest)


def read_checksums():
    expected = {}
    if CHECKSUM_FILE.exists():
        for line in CHECKSUM_FILE.read_text().splitlines():
            if line.strip():
                digest, filename = line.split()
                expected[filename] = digest
    return expected


def main():
    ensure_dirs()
    expected = read_checksums()
    for folder, info in FILES.items():
        zip_path = RAW / info["file"]
        if not zip_path.exists():
            if info["url"] is None:
                sys.exit(f"{zip_path.relative_to(ROOT)} is missing; it should be committed to the repository")
            print(f"Downloading {info['file']} ...")
            download(info["url"], zip_path)

        digest = sha256(zip_path)
        if info["file"] in expected:
            if digest != expected[info["file"]]:
                sys.exit(f"SHA-256 mismatch for {info['file']}: the file is corrupt or not the expected version")
            status = "SHA-256 verified"
        else:
            expected[info["file"]] = digest
            status = "SHA-256 recorded (first run; commit checksums.sha256)"

        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(RAW / folder)
        print(f"{info['file']:<30} {status}")

    CHECKSUM_FILE.write_text("".join(f"{d}  {f}\n" for f, d in sorted(expected.items())))


if __name__ == "__main__":
    main()
