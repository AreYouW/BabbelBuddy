# Babble Helper

A self-hosted word finder and multi-word solver for **Towers of Babble**. Enter all your letter tiles and it finds the set of words that leaves the fewest letters unused. It can also aim for quest words, nouns (towers) or modifiers, or words that start with a given letter.

<img src="app/static/apple-touch-icon.png" width="64" alt="icon">

> Fan-made tool. Not affiliated with or endorsed by the developers of Towers of Babble.

## Features

- **Solver.** Finds combinations of words that use up your whole rack, or leave as few letters as possible. It handles long racks (tested up to 60+ letters), and the search is time-boxed (1.5 to 12 s).
  - Sort by fewest words, most words, best word (highest-scoring single word), longest word, starting vowels (most words that start with A, E, I, O or U), or **starts with a letter** (puts combos with the longest word starting with that letter first).
  - **Allow leftovers** ranks combos by the chosen sort first, even if that leaves letters unused. When it's off, fewest leftovers always comes first (except for "starts with").
  - **Pinned words** go into every combo. **Must-use letters** can't be left over.
  - **Near-misses** shows combos with 1 to 3 more letters left over than the best.
- **Word finder.** Lists every single word your letters can make, with starts/contains/ends filters.
- **Word types.** "Nouns" and "Modifiers" presets: nouns build towers, modifiers buff them without adding a tower. "Nouns" means *pure* nouns: the game treats a word that can also be a verb, adjective, etc. as a modifier, so those are left out. Tags come from the Scrabble lists plus WordNet, so they're approximate.
- **Quests.** Palindrome, 3+ or 4+ of one letter, Y is the only vowel, double pair, book end, vowel heavy. Quest words (★) and combos containing them sort to the top.
- **Level restrictions.** For levels that limit which words you can play: every word must use the same letter twice, or must contain a letter worth more than 1 point. Words that break a ticked rule are hidden.
- **Dictionaries.** NWL2023 (default), TWL2016, Collins CSW21, OSPD5, ENABLE, Words With Friends. A **word check** shows which lists contain a word.
- **Blocklist.** "Game rejects this" hides a word from all results, and the list persists across restarts.
- Clicking any word shows its definition, score and anagrams. Words are 3 to 15 letters, as in the game.

## Run it

You need Docker with the Compose plugin.

```sh
git clone https://github.com/KCS-LLC/BabbelBuddy.git
cd BabbelBuddy
docker compose up -d --build
```

Then open <http://localhost:8090>. The first build takes a minute or two: it downloads the word lists and tags them.

To change the port, edit `ports` in `compose.yaml`. To change the default dictionary, set `DEFAULT_DICT` there (`nwl2023`, `twl2016`, `csw21`, `ospd5`, `enable`, `wwf`).

Blocked words are stored in `state/blocked.txt`.

### Windows

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and start it. Wait until it says the engine is running.
2. Get the code. Either:
   - **With git:** run the three commands above in PowerShell, or
   - **Without git:** on this page click **Code → Download ZIP**, extract it, then in PowerShell:
     ```powershell
     cd $HOME\Downloads\BabbelBuddy-main
     docker compose up -d --build
     ```
3. Open <http://localhost:8090>.

Docker Desktop restarts the app automatically whenever Docker is running.

### Stop or update

```sh
docker compose down                  # stop
git pull                             # update (or download a fresh ZIP)
docker compose up -d --build         # rebuild and start
```

Your blocked words in `state/` are kept across `git pull` updates. If you update with a fresh ZIP, copy the old `state` folder into the new one.

## Word lists

The Scrabble tournament lists are copyrighted, so they are **not included in this repo**. `tools/fetch_lists.py` downloads them during the Docker build from a pinned commit of [scrabblewords/scrabblewords](https://github.com/scrabblewords/scrabblewords) and checks each file's SHA-256 hash. Only ENABLE, which is public domain, ships in `data/`.

We don't know exactly which list the game uses. If it rejects a word the helper suggests, block the word, and try the word check to see which list matches the game best.

## How the solver works

`app/solver.py` treats the rack as an exact-cover problem over anagram groups. At each step it branches on the rarest remaining letter: it either uses a word containing that letter or leaves the letter over. Branches are partitioned so that no multiset of words is explored twice, and any branch that can't beat the best leftover found so far is pruned. Several passes with different candidate orders (long-first, short-first, score-first) give the different sorts good options. Quest, best-word, starting-vowel and start-letter searches get their own passes.

API: `GET /api/words`, `POST /api/solve`, `GET /api/check`, `GET/POST/DELETE /api/blocked`, `GET /api/dicts`.

## License

The code is released under [GPL-3.0](LICENSE). The word lists belong to their respective owners. WordNet is used under the Princeton WordNet license.
