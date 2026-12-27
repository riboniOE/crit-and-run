---
name: update-crit-and-run
description: Brings the newest version of the Crit & Run rules into this app and updates the code that uses them. Use it when the user asks to update Crit & Run, its rules or its hero sheet, or asks if there is a new version.
---

# Update Crit & Run

The rules come from https://github.com/riboniOE/crit-and-run. This app keeps a copy, usually in `systems/crit-and-run` (`CLAUDE.md` says where). Never change the rules in this project.

1. Read `version` and `format` in our copy of `data/system.json`.
2. Get the newest release in a new temporary folder: download https://github.com/riboniOE/crit-and-run/releases/latest/download/crit-and-run-data.zip with `curl -fL` and unzip it. It has `data`, `rules` and `CHANGELOG.md` in the folder `crit-and-run`. If there is no release yet, use `git clone --depth 1 https://github.com/riboniOE/crit-and-run <temporary folder>`. The repo is public, so no sign-in is needed. If both fail, stop and tell the user. If the release is older than our copy, stop too.
3. Compare its `data` and `rules` folders with ours. If nothing is different, say which version we have and stop.
4. Read the entries in its `CHANGELOG.md` that are newer than our version. If `format` is different, read its `data/README.md` too, because the layout of the files changed.
5. Replace our `data` and `rules` folders with the new ones. Replace this skill as well if `data/claude-code/update-crit-and-run` changed.
6. Go through the `git diff` of our `data` folder, entry by entry:
   - **A number or a text changed:** the app loads it from the file, so the code stays the same. Search the code for the old value, in case it was copied there.
   - **A new field, formula, or kind of effect, limit or timing:** update the code that reads it.
   - **An entry is gone, or heroes can now carry or choose less:** saved heroes may still use it. Write a migration, and never remove a player's choice without telling them.
7. Run the tests, including the one that calculates the ten heroes in `heroes.json`.
8. Tell the user the old and the new version, what changes for the players, what you changed in the code, what happens to saved heroes, and what to try by hand.

If a rule is unclear or two rules disagree, don't decide it yourself. Ask the user, so it gets fixed in the game first.
