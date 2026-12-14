"""Download the copyrighted Scrabble word lists at build time (they are not in this repo).

Files come from a pinned commit of github.com/scrabblewords/scrabblewords and are
checked against SHA-256 hashes. A file already present with the right hash is kept,
so local builds don't re-download. ENABLE (public domain) ships in data/ directly.
"""
import hashlib
import os
import sys
import urllib.request

COMMIT = "1170d075c02cb534aa0874c8edb246fc7343da58"
BASE = f"https://raw.githubusercontent.com/scrabblewords/scrabblewords/{COMMIT}/words"
LISTS = {
    "csw21.txt": ("British/CSW21.txt", "6e44c8eefd7358deef8ac1a26619c3cd9739da9a29aa3d4983a5f4d79cdeccc4"),
    "nwl2023.txt": ("North-American/NWL2023.txt", "4c07fcde5442145fa0e6c32f228e80b466595e2c72a65a7e79ddc55bd069090e"),
    "twl2016.txt": ("North-American/OTCWL2016.txt", "4a9a45b28f998430f7a3bef018fd6bca5293f219c2302385d4d4c211953634cc"),
    "ospd5.txt": ("North-American/OSPD5.txt", "3ce3d783aaeb4f8f1e430c10cfb5bfdac937d39b5903f441e7f89b1b8e3de29e"),
    "wwf.txt": ("North-American/WWF.txt", "359bd2cab10f7010229c5ef019200d36596010ee04869c9bb1994630d8d878d6"),
}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(dest: str) -> None:
    os.makedirs(dest, exist_ok=True)
    for name, (remote, digest) in LISTS.items():
        path = os.path.join(dest, name)
        if os.path.exists(path) and sha256(path) == digest:
            print(f"{name}: present")
            continue
        print(f"{name}: downloading")
        urllib.request.urlretrieve(f"{BASE}/{remote}", path + ".part")
        got = sha256(path + ".part")
        if got != digest:
            os.remove(path + ".part")
            sys.exit(f"{name}: checksum mismatch ({got})")
        os.replace(path + ".part", path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data")
