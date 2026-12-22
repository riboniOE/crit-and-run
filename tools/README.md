# Tools

You only need this folder to change the game. Players and GMs can ignore it.

| File | What it does |
|---|---|
| `build_pdf.py` | Makes the five PDFs and the preview picture from the pages in `design`. It stops if a page no longer fits on A4. |
| `rules_text.py` | Updates the text copy in `rules` from the pages in `design`. |
| `heroes.py` | The ten ready-made heroes. It calculates every number from the rules and stops if a hero breaks one. |
| `compendium.py` | Writes the four Compendium pages in `design`, with the numbers from `heroes.py`. It overwrites changes made by hand in those pages. |
| `simulator` | Plays thousands of fights to test how hard they are. |

**You need** Python 3 with `pip install playwright pypdf`, Google Chrome, and a C++ compiler for the simulator.

## Add a new version

1. Copy the changed pages from Claude Design to `design`.
2. Run `python3 tools/build_pdf.py` and `python3 tools/rules_text.py`.
3. Add the version to `CHANGELOG.md` and update the number in `README.md`.
4. Commit with the number at the start of the title, like `v1.5.2: Healing Wave reaches Adjacent allies`.
5. Add the tag:

```
git tag v1.5.2
git push origin v1.5.2
```

## Test the fights

```
cd tools/simulator
g++ -O3 -std=c++17 -o fight_sim fight_sim.cpp
./fight_sim tab aid=6
```

| Command | What it tests |
|---|---|
| `tab` | Easy, Normal and Hard fights at levels 1 to 5 |
| `enc` | The 12 random encounters |
| `boss` | The boss fights |
| `scene3` | The last fight of First Mission |
| `vet` | The Veteran Heroes |
| `day` | Missions with two or three fights in a row |
| `abil L=3` | How much each ability of one level helps |
| `foe L=1` | Which enemies are harder or easier than their Threat says |
| `wpn` | The weapons against each other |

Options go at the end: `N=20000` is the number of fights, and `aid=6` lets heroes use First Aid when they have AP to spare.

`second_sim.cpp` is a simpler simulator, written on its own. If both give the same numbers, the results can be trusted.
