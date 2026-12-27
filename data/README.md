# Crit & Run as data

The rules, the hero sheet, the items and the enemies as JSON files, for apps such as an online tabletop. A check compares them with the printed pages, so both always say the same.

| File | What's inside |
|---|---|
| `system.json` | Name, version and the list of files |
| `rules.json` | Rolls, turns, actions, ranges, reactions, attacks, conditions, rest, level-ups, GM tables and optional rules |
| `sheet.json` | Every field of the hero sheet and the enemy sheet, with formulas and rolls |
| `abilities.json` | 25 class abilities and 25 universal abilities |
| `items.json` | Weapons, armor, consumables, utility items, prices, starting kit and special weapons |
| `enemies.json` | Tiers, bestiary, Threat, encounters, boss traits and twists |
| `heroes.json` | The ten ready-made heroes, with the numbers their printed cards show |
| `settings` | One file for each other setting, with its names and texts: `cyberpunk.json`, `wild-west.json`, `buccaneering.json`, `outer-space.json`, `folclore.json` and `nightmare.json` |
| `missions` | The First Mission and First Playtest of each setting, one file each, such as `medieval.json` and `cyberpunk.json` |
| `sections` | A list of every section of the rules for each setting: its id, its lines, and if it is for players or only for the GM |
| `example.mjs` | Calculates those ten heroes in JavaScript |
| `claude-code` | A Claude Code skill that brings new versions into your app |

The full rules are in the [rules](../rules) folder, one text file per page. `sections` says where each part of them is.

## How to read the files

- **`text` is the printed rule, word for word.** Show it to the players. The other fields say the same thing for the code. If they ever disagree, `text` is right.
- **An `id` never changes, even if the name does.** Save ids, not names.
- **`null` means the page doesn't say.** A `note` explains what's missing. Don't guess, ask the author of the game.
- **`modifiers` change the sheet all the time**, like `{"stat": "maxHp", "add": 5}`. An **`effect`** happens when somebody uses the ability or the item.
- **Some entries only have `text`**, because the code can't decide them or nobody has built them yet. Show the text and let the GM handle it, or build it from the text.
- **`aimMax`** is the most AP you can spend on Aim for one attack, and **`critFrom`** is the lowest d20 that crits with that much Aim. Without Aim, only a 20 crits.
- **An enemy's numbers come from its `tier`.** `modifiers` add to them, and `set` replaces them.

| `timing` | Meaning |
|---|---|
| `passive` | Always on |
| `action` | On your turn, costs `ap` (it can be 0) |
| `reaction` | Outside your turn, costs 1 AP that you saved. One reaction per round |
| `trigger` | Costs no AP. You can use it when `when` happens |

`limit` says how often, like `{"uses": 1, "per": "combat"}`, and `limits` in `rules.json` says when each one resets. With `shared`, the whole party (or each target, or each kind of enemy) shares the same use.

## Settings

The main files are the Medieval setting. A file in `settings` has only what is different in another setting. Every id stays the same, and so do the numbers, except for one gun in each setting (below). When a hero changes setting, load the weapon numbers again.

To load a setting, read the main files first. Then go through its file, such as `settings/cyberpunk.json`, which has the same file and list names. Copy the fields of each entry over the entry with the same `id`, or the same `roll`. Lists without `id` and `roll` (`bossFights`, `loot`) have the same order as in the main file.

Some settings have something special:

- **Every setting:** the boss `youngDragon` carries the setting's own Legendary weapon. It is in `legendaryWeapons` in `items.json`, always with the id `northwind`, but with another name, weapon and benefits.
- **Every setting in this folder:** one gun has the tag `burst` and hits everyone in the zone, allies too. It is `throwingAxe` in Cyberpunk, Wild West, Outer Space and Nightmare, `crossbow` in Buccaneering, and `heavyCrossbow` in Folclore. Its entry has its own numbers, and a ready-made hero who carries it has a new `expected`.
- **Folclore:** `heavyCrossbow` is a Medium weapon that fills one slot, not two. A hero who picks a second weapon there carries too much in the other settings.
- **Wild West and Outer Space:** the enemies `bandit` and `townGuard` have guns. They attack at Short range, as their `text` says, and `townGuard` loses the tag `reach`.
- **Folclore:** the enemies `harpy`, `troll` and `minotaur` have a `peacefulEnd`. Below half HP, a hero can pay its `ap` and roll its `skill` against its `difficulty` to end the fight with that enemy. If your app doesn't know this field, show its `text`.
- **Nightmare:** every hero has Sanity. The rule and its numbers are in `sanity`, at the end of `nightmare.json`, which no other setting has. The enemies with `horror: true` are the Horrors in that rule. If your app doesn't know Sanity, show the `text` and give each hero a counter from 5 to 0.
- **Wild West, Folclore and Nightmare:** write the sign before the number, like $15, R$15 and £15.

## Missions

`missions` in `system.json` lists one full file for each setting, Medieval too. You don't copy it over another file. The files are for the GM only (`gmOnly`): never send them to the players. Only `playtest` can be shown to everyone, because its page is not marked GM ONLY.

- **`path`** has the places of the mission in order. `round` is the round when the danger gets there.
- **`counter`** is what the heroes can lose, like cake tiers. It starts at `start`, a failed roll in scene 2 costs one, and `results` says how each number ends.
- **`scenes`** has one scene for each mode: `rolePlay`, `dungeonCrawling` and `combat`. `skills` are ids from `sheet.json`. More than one means the hero chooses.
- **`goal`** in scene 2 needs as many successes as there are heroes, before `rounds` ends.
- **`fighters`** have the numbers printed on the page. `numbersOf` is the enemy in `enemies.json` with the same numbers. It isn't always the same creature, so show the fighter's own name and weapon.
- **`groups`** says how many of each fighter to use, for 3, 4 or 5 heroes and an `easy` or `normal` fight.
- **`surprise`** is possible only after a `success` in scene 1. **`throw`** and **`peacefulEnd`** each cost one from the counter (`costsCounter`).
- **`notes`** are the other sentences of the scene. Show them to the GM.
- **`playtest`** has the example round and the questions of the First Playtest page.

`tools/missions.py` writes these files from the pages.

## Sections of the rules

Use `sections` to show the full rules in your app. `sections` in `system.json` lists one file for each setting, with all ten pages of its book.

- **`audience`** is `players` (everyone can read it) or `gm` (only the GM). Never send a `gm` section to the players.
- **`file`, `from` and `to`** say where the text is: the first and the last line, counted from 1. Line numbers change with new versions, so always use the list and the `rules` folder of the same version.
- **`id`** never changes, and it is the same in every setting. Save ids, not names or line numbers.
- **`parent`** marks a smaller part inside another section. For the whole book, show only the sections without `parent`: they already have the smaller parts in them.
- **`pages`** has the ten pages. `intro` is the text before the first section, such as the title.

The marks come from the pages. A page with GM ONLY is for the GM, except for a section that says For Players Too. All other pages are for everyone.

`tools/sections.py` writes these files from the pages.

## The hero sheet

Draw the sheet from the list of fields in `sheet.json`. Then a new field appears in your app by itself.

- `live: true` marks the values that change during play, like HP and AP.
- Formulas look like `15 + body + 5 * (level - 1) + bonus.maxHp`. The `notes` in `sheet.json` explain `bonus` and `skills`.
- `heroes.json` is a ready-made test. If your app turns each hero's `start`, abilities and gear into the numbers in `expected`, your sheet is right. `node data/example.mjs` shows how.

## Set up in an app

1. Download the [newest release](https://github.com/riboniOE/crit-and-run/releases/latest/download/crit-and-run-data.zip), and copy its folders `data` and `rules` to `systems/crit-and-run` in the app. If there is no release yet, copy them from this repo.
2. Copy `data/claude-code/update-crit-and-run` to `.claude/skills/update-crit-and-run` in the app.
3. Add this to the app's `CLAUDE.md`:

```
## Crit & Run

- The rules are in `systems/crit-and-run`, a copy of https://github.com/riboniOE/crit-and-run. Never edit them here.
- Read `systems/crit-and-run/data/README.md` before you work on anything that uses these rules.
- Load every number and rule text from the JSON files. Don't write them in the code.
- Don't invent rules. If the files don't answer something, ask.
- To bring in a new version, run `/update-crit-and-run`.
```

4. Build the sheet, the rolls and the turns from the files, and test them with `heroes.json`.

Give each game system its own folder and its own `system.json`, and the tabletop can load them all the same way.

## Get a new version

Run `/update-crit-and-run` in Claude Code, inside the app's project. It gets the newest release from GitHub, lists what changed, updates the code that needs it and runs the tests.

The number `format` in `system.json` only goes up when the layout of these files changes.
