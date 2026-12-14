"""Build POS-tagged word lists (words-<id>.tsv) from the raw lists in data/.

Output columns: WORD <tab> POS letters <tab> short definition
POS letters: n=noun v=verb a=adjective r=adverb x=other (interj/prep/pron/conj)

Each list's own tags (if any) are unioned with WordNet (with morphy for plurals and
inflections), because condensed Scrabble definitions often only list a rare sense
(Collins tags FORT as [v] only). Lists without definitions (ENABLE, WWF) borrow
tags and definitions from the annotated lists.
"""
import json
import re
import sys

from nltk.corpus import wordnet as wn

# id -> (file, label); annotated lists first so others can borrow from them
LISTS = {
    "nwl2023": ("nwl2023.txt", "NWL2023 (NA tournament)"),
    "twl2016": ("twl2016.txt", "TWL2016 (older NA tournament)"),
    "csw21": ("csw21.txt", "Collins CSW21 (international)"),
    "ospd5": ("ospd5.txt", "OSPD5 (home/family, max 12 letters)"),
    "enable": ("enable.txt", "ENABLE (public domain)"),
    "wwf": ("wwf.txt", "Words With Friends"),
}
COLLINS_POS = {"n": "n", "v": "v", "adj": "a", "adv": "r",
               "interj": "x", "int": "x", "prep": "x", "pron": "x", "conj": "x"}
WN_POS = {wn.NOUN: "n", wn.VERB: "v", wn.ADJ: "a", wn.ADV: "r"}
ORDER = "nvarx"
MAX_LEN = 15


def wordnet_pos(word: str) -> set[str]:
    w = word.lower()
    found = {tag for wpos, tag in WN_POS.items() if wn.morphy(w, wpos) is not None}
    if wn.morphy(w, wn.ADJ_SAT) is not None:
        found.add("a")
    return found


def clean_def(text: str) -> str:
    text = re.sub(r"<(\w+)=(\w+)>", lambda m: f"form of {m.group(1)} ({m.group(2)})", text)
    text = re.sub(r"\s*\[[^\]]*\]", "", text)
    return text.strip().replace("\t", " ")


def read_list(path: str) -> dict[str, tuple[set[str], str]]:
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            word, _, rest = line.partition(" ")
            word = word.upper()
            if not word.isalpha() or not word.isascii() or len(word) > MAX_LEN:
                continue
            # NWL appends derived words ("... [v ...] : RUGGEDIZATION [n]"); their tags
            # belong to the derived word, not this one.
            own = re.split(r"\]\s+:\s+[A-Z]", rest, maxsplit=1)[0]
            tags = {COLLINS_POS[t] for t in re.findall(r"\[([a-z]+)", own) if t in COLLINS_POS}
            out[word] = (tags, clean_def(rest))
    return out


def main(src_dir: str, dst_dir: str) -> None:
    borrowed: dict[str, tuple[set[str], str]] = {}
    wn_cache: dict[str, set[str]] = {}
    meta = []
    for lid, (fname, label) in LISTS.items():
        data = read_list(f"{src_dir}/{fname}")
        with open(f"{dst_dir}/words-{lid}.tsv", "w", encoding="utf-8") as out:
            for word, (tags, definition) in data.items():
                if word not in wn_cache:
                    wn_cache[word] = wordnet_pos(word)
                pos = tags | wn_cache[word]
                if word in borrowed:
                    btags, bdef = borrowed[word]
                    if not tags:
                        pos |= btags
                    definition = definition or bdef
                if definition and word not in borrowed:
                    borrowed[word] = (tags, definition)
                out.write(f"{word}\t{''.join(t for t in ORDER if t in pos) or 'x'}\t{definition}\n")
        meta.append({"id": lid, "label": label, "count": len(data)})
        print(f"{lid}: {len(data)} words")
    with open(f"{dst_dir}/dicts.json", "w") as f:
        json.dump(meta, f)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
