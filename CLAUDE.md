# Crit & Run

This repo holds the rules of a tabletop RPG. There is no app in it.

- The pages in `design` come first. `rules`, `data` and `pdf` always say the same as the pages.
- Never change a rule without the author's approval. If something is unclear, ask.
- After any change to a page, follow "Add a new version" in `tools/README.md`, and don't stop before `python3 tools/check_data.py` says OK.
- Apps use `data`, so never change an `id` there, and raise `format` in `data/system.json` if the layout of the files changes.
- Write rules and texts in short, simple English.
