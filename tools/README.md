# Tools

You only need this folder to change the game. Players and GMs can ignore it.

| File | What it does |
|---|---|
| `build_pdf.py` | Makes the PDFs and the preview pictures from the pages in `design`: for every setting, one All Books PDF and the four separate books. It puts `covers/<setting>-portrait.jpg` in front of each All Books PDF, so a new setting needs one. It stops if a page no longer fits on A4 or if text is cut off in a box. |
| `gm_screen.py` | Makes the GM Screen PDF of every setting. Enemies, encounters, loot and prices come from `data`, the picture from `covers/<setting>-gm-screen.jpg`, so a new setting needs one. The core rules are typed in the script, in short: if a core rule changes, change it there too. It stops if a page is too long. |
| `gm_screen_assembly.html` | The last page of the GM Screen, How To Build It. |
| `print_shop.py` | Makes the print-shop PDF of every GM Screen, in CMYK, from the GM Screen PDFs and `covers/<setting>-gm-screen-print.jpg`, so a new setting needs one. Run `gm_screen.py` first. |
| `FOGRA39L_coated.icc` | The color profile for coated paper that `print_shop.py` uses. It is free of copyright restrictions. |
| `rules_text.py` | Updates the text copy in `rules` from the pages in `design`. |
| `check_data.py` | Checks that the files in `data` say the same as the pages, and calculates the ten ready-made heroes from them. |
| `missions.py` | Writes the files in `data/missions` from the First Mission and First Playtest pages of every setting. It stops if a page has something it doesn't know. |
| `sections.py` | Writes the files in `data/sections`: the id, the lines and the readers (players or GM) of every section of the rules. It stops if a page has a new heading, so you can give it an id. |
| `release.py` | Publishes a version on GitHub: the tag, and a release with a zip of `data` and `rules` for apps. |
| `cyberpunk.py` | Writes the seven Cyberpunk pages and `data/settings/cyberpunk.json` from the Medieval pages and data. It overwrites changes made by hand in them, and stops if a Medieval text it replaces has changed. |
| `wildwest.py` | The same for the seven Wild West pages and `data/settings/wild-west.json`. |
| `pirates.py` | The same for the seven Buccaneering pages and `data/settings/buccaneering.json`. |
| `outerspace.py` | The same for the seven Outer Space pages and `data/settings/outer-space.json`. |
| `folclore.py` | The same for the seven Folclore pages and `data/settings/folclore.json`. |
| `nightmare.py` | The same for the seven Nightmare pages and `data/settings/nightmare.json`. |
| `layout.py` | The layout of the files in `data`, used by the other scripts. |
| `heroes.py` | The ten ready-made heroes. It calculates every number from the rules and stops if a hero breaks one. |
| `compendium.py` | Writes the four Compendium pages in `design`, with the numbers from `heroes.py`. It overwrites changes made by hand in those pages. |
| `simulator` | Plays thousands of fights to test how hard they are. |

**You need** Python 3 with `pip install playwright pypdf pillow numpy`, Google Chrome, and a C++ compiler for the simulator.

## Add a new version

1. Copy the changed pages from Claude Design to `design`.
2. If a Medieval page changed, run the script of every other setting (`cyberpunk.py`, `wildwest.py`, `pirates.py`, `outerspace.py`, `folclore.py` and `nightmare.py`), and copy their pages back to Claude Design. If you changed one of those pages by hand, make the same change in its script first.
3. Run `python3 tools/build_pdf.py`, `python3 tools/rules_text.py`, `python3 tools/missions.py` and `python3 tools/sections.py`. If a core rule changed, change it in `tools/gm_screen.py` too.
4. Add the version to `CHANGELOG.md` (if it has a part called "Next version", give it the number), and update the number in `README.md` and `data/system.json`. The videos show no version number. They only need a new version when a rule they show changes.
5. Run `python3 tools/check_data.py`. It lists every entry in `data` that no longer matches the pages. Fix them until it says OK. Then run `python3 tools/gm_screen.py`, because the GM Screens use `data`, and after it `python3 tools/print_shop.py`.
6. Commit with the number at the start of the title, like `v1.5.2: Healing Wave reaches Adjacent allies`.
7. When the version is on `main` on GitHub, publish it:

```
git pull
python3 tools/release.py
```

It checks the data, adds the tag if you didn't, and makes the release. Its text comes from `CHANGELOG.md`. To try it first, add `--dry-run`.

## Mark setting content

Put content of a setting pack in `<div class="mod">`, with `<span class="tab">Medieval</span>` as its first line. A new pack changes the name in the tab and two colors in the page style: `--m` (frame and headers) and `--mp` (light fill). Choose a light color for `--m`, because the text on it is dark.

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
| `burst` | The guns with Burst against other guns. `ally=1.5` lets heroes also shoot a zone with allies in it, and `self=1` spares the shooter |
| `silent` | A hero who hides after each attack, with and without a Silent weapon |
| `storm` | Elemental Storm and the Hedge mage with one roll for all targets, and with a roll for each |
| `sanity` | The Sanity rule of Nightmare, in boss fights and in missions with three fights. `oneshock=1` adds the GM's scare, and `rule=0` loses 1 for every new kind of Horror, the first idea |

Options go at the end: `N=20000` is the number of fights, `aid=6` lets heroes use First Aid when they have AP to spare, and `kind=1` plays with one Initiative roll per kind of enemy, the rule until v1.5.6. For Wild West and Outer Space, `guns=1` gives their guns to Outlaws, Deputies, Raiders and Station guards, and `bess=1` plays the last fight of their First Missions (with `scene3` or `vet`). For Folclore, `calm=2` lets heroes with a Trained skill use the peaceful way out (`calm=4` for Expert). For Nightmare, `san=5` turns Sanity on in the other tests. To play the rules until v1.9.0: `oneroll=0` rolls for each target of a zone attack, `endcond=0` ends conditions with the best attribute, and `silent=0` turns Silent off.

`second_sim.cpp` is a simpler simulator, written on its own. If both give the same numbers, the results can be trusted.
