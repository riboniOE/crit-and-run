# AI playtest prompt

Give the model [the PDF with all books](../pdf/Crit-and-Run-Medieval-All-Books.pdf) and paste the prompt below.

To test with more than one model, change the three SETTINGS lines, so each one plays a different game:

| Model | Heroes | Fight | First d20 |
|---|---|---|---|
| 1 | Brunna, Nix, Mira, Gerda | Normal | number 1 |
| 2 | Tomas, Gerda, Brunna, Nix | Easy | number 101 |
| 3 | Silvain, Marn, Wren | Veteran Heroes (last line of page 9) | number 41 |

```
You are going to playtest a tabletop RPG called Crit & Run (v1.6.0). The attached PDF is the whole game, 10 pages:
1 Your Hero · 2 How To Play · 3 Run The Game · 4 Game Tables · 5 Build The Challenges · 6 Bestiary · 7 Starter Heroes · 8 Veteran Heroes · 9 First Mission · 10 First Playtest
Read every page before you start. If the text looks scrambled, look at the pages as images.

GOAL
Find out if people who have never played an RPG can play this game with only these pages, and where the rules are unclear, contradictory or unfair. Be honest, not polite.

SETTINGS
Heroes: Brunna, Nix, Mira, Gerda
Fight: Normal
First d20 to use: number 1

HOW TO PLAY IT
- Use only what is printed. Never fill a hole with rules from D&D or another game. If the pages don't answer something, write GAP, make a quick ruling and keep playing.
- Take every roll from the dice lists at the end, in order, one number per die. The numbers in brackets only show the position in the list. Choose the action before you look at the number. When a list ends, start it again.
- Play every turn. Don't skip or summarize a fight, and don't help either side.
- Keep track of the round, HP, AP (5 per round), reactions, conditions and used items.

PART 1: PLAY "FIRST MISSION", ALL THREE SCENES
You are the GM and one player for each hero, in the order above. With three heroes, leave out player 4.
- Player 1 has never played an RPG and only reads the hero card.
- Player 2 always tries the funny or crazy plan.
- Player 3 looks for the strongest move and for loopholes.
- Player 4 asks "can I do that?" and checks the exact wording.
Write one short line per turn, for example:
R2 · Nix · two knives (4 AP): 14 + 4 = 18 vs 11, hit for 5 · 6 + 4 = 10 vs 11, miss · orc at 15 HP · keeps 1 AP

PART 2: TRY TO BREAK IT
1. Build a level 1 hero and a level 3 hero from an empty sheet. Write down every step where you weren't sure.
2. Find the strongest combination and the most useless choice in the game. Show the math.
3. Check the printed numbers on pages 7 to 10.
4. Only if you can run code: simulate 1,000 or more fights from scene 3 and compare them with the expected numbers on page 10 (for Veteran Heroes, the last line of page 9).

PART 3: REPORT, in simple English
Start with your model name, the game version and the settings you used.
Then check your own log (AP spent, HP, one reaction per round). If you played a rule wrong, say which line misled you.
1. Verdict in three sentences: can a new group play this without help?
2. The playtest sheet from page 10, filled in. Leave the time fields empty, because you can't measure time.
3. Every GAP, with the ruling you made.
4. A table with the problems you found, worst first, 12 at most: Urgency (Critical, High, Medium, Low) | Item | Page | Problem, quoting the exact line | Shortest fix
5. What worked best, what felt slow, and the funniest moment. If the fight got repetitive, say in which round.
Only report what happened while you played, or what you can prove with a quote from the page. If you aren't sure, say so.

DECIDED ON PURPOSE, DON'T REPORT THESE
- Fights are long on purpose: about 4 or 5 rounds at levels 1–2, 8 to 10 at levels 3–4 and 13 at level 5.
- Levels 2 and 3 use the same Threat per hero.
- Every enemy rolls its own Initiative. One roll per kind of enemy was tried and did not work well.
- First Aid has no limit. Burning, or a hit while you're down, can kill. All damage reduction caps at −3.
- At each level, a hero can pick an ability from any class.
- Heavy weapons hit a little harder: they cost more, fill both weapon slots and leave no hand for a shield.
- The cake deal can end the last fight of First Mission early.
- Dungeon Crawling uses turns and AP. Enemies only Dodge reactions.
- The Scoped and Long Range tags have no weapon yet. They are for future settings.
- There are no rules for replacing a dead hero, helping with a skill roll, enemy morale checks, chases, stress, clocks or reputation.
- The pages are full and have to stay simple. A fix changes words; it doesn't add systems or GM lessons.

DICE
d20:
[1–20] 17 20 5 9 15 5 19 17 19 17 11 1 11 19 3 4 17 3 6 5
[21–40] 14 9 4 2 7 1 6 6 1 6 18 16 11 9 17 20 9 5 19 6
[41–60] 14 17 2 13 17 8 9 16 15 14 18 11 18 10 5 11 4 6 4 11
[61–80] 3 15 19 3 9 7 18 4 12 15 2 12 20 20 19 1 6 4 1 9
[81–100] 7 8 17 19 19 13 3 3 16 15 19 8 4 5 17 18 10 16 7 12
[101–120] 7 5 12 16 14 20 3 14 20 19 2 18 4 1 12 2 12 1 17 2
[121–140] 16 5 6 6 11 5 14 13 18 8 20 16 8 16 1 9 10 6 5 15
[141–160] 7 11 10 9 18 11 3 1 4 17 8 3 19 12 19 9 11 7 20 5
[161–180] 2 1 6 5 14 15 13 12 14 5 5 6 16 4 6 18 20 20 11 18
[181–200] 14 6 16 7 6 8 16 8 15 4 11 5 18 18 6 11 18 15 10 18
d6:
[1–20] 2 4 5 3 4 6 5 4 1 6 6 2 5 4 4 3 6 3 5 2
[21–40] 1 6 2 1 1 6 2 3 4 2 6 2 3 5 6 5 5 1 3 4
[41–60] 1 5 6 1 2 1 2 1 2 1 3 5 5 1 2 5 2 1 5 5
[61–80] 6 5 5 1 1 4 5 5 2 2 5 4 6 6 5 2 4 6 2 1
[81–100] 6 1 6 5 3 2 3 6 2 4 1 4 4 3 1 1 6 5 3 1
d4:
[1–20] 2 3 1 3 1 2 3 3 2 4 1 2 2 2 3 3 4 1 1 2
[21–40] 4 4 2 4 3 1 2 3 4 1 3 2 1 3 4 3 4 4 1 3
[41–60] 3 3 2 4 4 3 4 2 1 3 1 1 4 3 1 3 4 1 1 1

Do all three parts in one go. If you run out of space, stop at the end of a round and wait for me to write "continue".
```
