# What changed

Item numbers point to the project's backlog.

## v1.11.1 · 29 December 2026

**GM Screens for a print shop** (item 193). No rule changed. On the pages, only the version number did.

- Every setting has a second GM Screen PDF, made for a print shop. Each side is one piece of 840 × 297 mm, so there is nothing to tape.
- It has 3 mm of bleed, small fold marks, a sharper picture and CMYK colors for coated paper (FOGRA39).
- The PDFs to print at home are still there.

## v1.11.0 · 29 December 2026

**A GM Screen for every setting** (item 192). No rule changed. On the pages, only the version number did.

- Each GM Screen is a PDF with four A4 pages for the GM: Rolls & Rulings, Combat, Enemies, Fights & Rewards. They hold what a GM looks up in play. The enemies, encounters, loot and prices are the setting's own.
- The players' side is one wide picture across the four pages, with the setting's heroes and boss.
- Print it double-sided and tape the sheets together. The last page shows how.
- The Nightmare screen has the Sanity rule, and the Folclore screen has the peaceful ways out of a fight.

## v1.10.1 · 28 December 2026

**Covers, separate books for every setting, missions as data, a list of the rules sections, and releases for apps.** No rule changed. On the pages, only the version number did.

- Every setting has a cover (item 190). It is the first page of its All Books PDF, and page numbers don't count it.
- Every setting has its four books as separate PDFs too (item 191): Hero's, Game Master's, Enemies and Compendium. They have no cover, so the books of 2 pages print on one sheet. The Medieval ones have the setting in their file name now, like the others.
- For apps: `data/missions` has the First Mission and First Playtest of each setting, with the scenes, zones, rolls, fighters and results. `missions` in `data/system.json` lists the files. The other data files did not change, so `format` is still 1.
- For apps: `data/sections` lists every section of the rules for each setting, with an id that never changes, its lines in `rules`, and `audience`: `players` or `gm`. `sections` in `data/system.json` lists the files.
- For apps: from now on, each version has a release on GitHub with a zip of `data` and `rules`. `/update-crit-and-run` downloads it.

## v1.10.0 · 27 December 2026

**No more gaps in the rules** (items 175–189). A review found 15 rules that were missing an explanation, or that nothing in any setting used. All seven settings changed.

**For players**

- **Ending a condition** (176): 2 AP and a roll vs 10. Use Body + Resistance on yourself, or Mind + Medicine on an Adjacent ally.
- **Skills** (175): Resistance now has that job. Riding joined Driving / Piloting in one Reflex skill, Riding / Driving / Piloting, so Body has five skills. Streetwise finds secret sellers (Social + Streetwise vs 10).
- **Switching weapons** (188) is an Object Interaction: 2 AP, or 1 AP with Quick Hands.
- **Damage Object** (177): Body + Force vs 10, or 15 if it's sturdy. A success breaks it. It also works in combat.
- **Repairs** (178): a Repair Kit fixes an object with no roll, and Quick Fix can fix one too. Objects have no HP.
- **Many targets** (179): one attack roll and one damage roll for all of them. A miss deals 0, bombs half. This is new for Elemental Storm and for enemies who attack a zone.
- **Concealable and Silent** (181): Concealable gives Advantage on rolls to hide the weapon. With a Silent weapon, you stay Hidden if you miss from hiding.
- **Unarmed** (186): Light, 2 AP, 1d2 damage, Max Aim 3.
- **Aim** (187) counts for your next attack this turn, not later.
- **Poison Vial** (185): your next weapon hit poisons.

**For the GM**

- **Legendary weapons** (180): every setting has one now, carried by its level 5 boss. Medieval: Northwind, a Longbow · Cyberpunk: Blackout, a Katana · Wild West: High Noon, a Revolver · Buccaneering: Red Tide, a Cutlass · Outer Space: Daybreak, a Laser sword · Folclore: Big River, a Canoe paddle · Nightmare: Lullaby, a Sword cane.
- **Mindless** (182): Skeletons, Zombies and their versions in the other settings never give up at half HP.
- **Flying** (183): the Harpy and its versions fly over difficult terrain, like the Giant bat. Melee reaches flying enemies in your zone.
- **Fire damage** (184) is the level 1 magic attack, fire bombs and Burning.
- **Lair actions** (179) always hit.
- **Gadgets and plans** (189): a gadget works like any utility item for the scene. With a plan, one roll succeeds, or all heroes get Advantage on their next roll.

In the simulator, fights are as hard as before: the chance that a hero drops moves by less than 1 point at every level.

For apps: the skill `riding` is gone from `data/sheet.json`. If a saved hero has it, move the training to `drivingPiloting`. New: `legendaryWeapons` in `items.json`, `mindless` on two enemies, `unarmed` and `manyTargets` under `attack`, `switchWeapon` under `otherActions` and `abilityRulings` under `gm` in `rules.json`. `removeCondition` now has a roll for yourself and one for an ally.

## v1.9.0 · 27 December 2026

**A seventh setting: Nightmare** (item 174). The core rules did not change.

- Seven new pages with a bone-colored frame. Together with the three core pages they make a full book of 10 pages, set in the fog of Victorian London. Creepy first, funny second, never gory.
- The hero numbers and enemy tiers are the same as in Medieval. Classes, abilities, gear, enemies and heroes have new names and stories. Money is Pounds, 10 bob notes and Florins. The gun with Burst is the Sawed-off.
- **New in Nightmare, Sanity:** every hero starts a mission with 5. Lose 1 when the first Horror of a scene shows up, and each time an ally drops to 0 HP. Once per mission, the GM can take 1 from everyone. A short rest gives 1 back. At 0 you flee, but the last hero never does, and a friend can bring you back.
- In the simulator, heroes finish 85% to 98% of the missions with three fights when the GM uses that scare, and 93% to 99% without Sanity.
- The bosses are Jack the Ripper (an empty coat that rips holes in the night), Dr. Jekyll and Mr. Hyde, the Witch in the Walls and the Great One, which goes back to sleep at 0 HP.
- A new First Mission, The House That Hums.
- For apps: `data/settings/nightmare.json` has the names and texts, with the same ids. New there: `sanity`, and `horror` on 19 enemies. The other data files did not change.

## v1.8.2 · 26 December 2026

**Burst says how to roll** (item 172), and two unused tags are gone (item 173). Both changes are on the How To Play page.

- **Burst:** hits the whole zone, allies and you too. Make one attack roll and one damage roll for all of them. A miss deals nothing.
- **Long Range and Scoped:** removed, because no weapon in any setting had them. Heavy ranged weapons still reach Long range, and Aim works as before.
- No weapon, hero card or other number changed.
- For apps: `longRange` and `scoped` are no longer in `weaponTags` in `data/items.json`. No weapon used them.

## v1.8.1 · 26 December 2026

**Five guns have Burst** (item 171), one in each setting except Medieval. They hit everyone in the zone, allies too. The core rules did not change.

- **Cyberpunk:** Shotgun · **Wild West:** Coach gun · **Outer Space:** Scatter gun · **Buccaneering:** Blunderbuss · **Folclore:** Rocket tube.
- All five have the same numbers: Medium, 3 AP, 1d6 damage, Max Aim 2, Short range and Reload. They ignore 1 armor, like every gun with Reload.
- The Rocket tube was Heavy. A Heavy weapon is the only one you can carry, so the hero had nothing to use when friends stood next to the enemies. Now it is Medium, works with a shield and costs R$15.
- In the simulator, one hero with a Burst gun does about as well as with another Medium gun in a Hard fight, and better against a crowd of Minions.
- The cards of Vic Encore, Amos Bell, Bram Okoro and Tilly Tarbucket show the new numbers.
- For apps: in each file of `data/settings`, the gun has its new numbers, and so does `expected` of the hero who carries it. Load the weapon numbers of saved heroes again.

## v1.8.0 · 26 December 2026

**Three new settings: Buccaneering, Outer Space and Folclore** (items 168–170). The core rules did not change.

Each one has seven new pages, and with the three core pages they make a full book of 10 pages. The hero numbers and enemy tiers are the same as in Medieval. Classes, abilities, gear, enemies and heroes have new names and stories.

- **Buccaneering** (turquoise frame): pirates, sirens and a ghost ship. Money is Doubloons, Pieces and Coppers. First Mission: The Parrot Who Knew Too Much.
- **Outer Space** (violet frame): laser swords, mind magic and an old ship. Money is Stars, Moons and Comets. Raiders and Station guards carry ray guns, so they attack at Short range, and Station guards have no Reach. First Mission: The Last Parking Spot.
- **Folclore** (coral frame): a Brazilian town full of legends. Money is Reais, with coins of 50 and 10 centavos. First Mission: The Missing Red Cap.
- **New in Folclore, a peaceful way out:** below half HP, a hero can end the fight with Matinta Pereira, the Mapinguari or the Mula sem cabeça with one roll (2 AP, vs 15). In the simulator, fights with them get up to one and a half rounds shorter and a little safer, so their Threat stays the same.
- For apps: `data/settings` has a file for each new setting, with the same ids. Three enemies in `folclore.json` have a new field, `peacefulEnd`. The other data files did not change.

## v1.7.0 · 26 December 2026

**A third setting: Wild West** (item 167). The rules did not change.

- Seven new pages with a green frame: Your Hero, Build The Challenges, Bestiary, Starter Heroes, Veteran Heroes, First Mission and First Playtest. Together with the three core pages they make a full book of 10 pages.
- The numbers are the same as in Medieval. Classes, abilities, gear, enemies and heroes have new names and stories. Money is Dollars, Halves and Dimes.
- One difference: Outlaws and Deputies carry revolvers, so they attack at Short range. Deputies have no Reach. In the simulator, heroes usually end a fight with a little less HP, so the Threat stays the same.
- A new First Mission, The Noon That Never Came.
- For apps: `data/settings/wild-west.json` has the Wild West names and texts, with the same ids. The other data files did not change.

## v1.6.0 · 26 December 2026

**A second setting: Cyberpunk.** No rules or numbers changed.

- Seven new pages with a pink frame: Your Hero, Build The Challenges, Bestiary, Starter Heroes, Veteran Heroes, First Mission and First Playtest. Together with the three core pages they make a full book of 10 pages.
- Every number is the same as in Medieval. Classes, abilities, gear, enemies and heroes have new names and stories. Hacking replaces magic, and money is Creds, Halves and Bits.
- The enemies include synths: artificial people, built to work, who ran away.
- A new First Mission, The Robot Cat Job.
- The PDF with all Medieval books is now called `Crit-and-Run-Medieval-All-Books.pdf`, like the Cyberpunk one.
- For apps: `data/settings/cyberpunk.json` has the Cyberpunk names and texts, with the same ids. The other data files did not change.

## v1.5.9 · 26 December 2026

**The core pages fit every setting** (item 164). No rules or numbers changed, only words.

- Prices and rewards on the core pages say "50 coins" instead of "50 G". Every setting still has three coins worth 1, 0.5 and 0.1, with its own names on Your Hero.
- Shield: no Two-Handed weapons or weapons marked No shield. The Bow on Your Hero now has that mark. It never worked with a shield, and crossbows still do.
- "Potions" are now "healing items", and "spells" are now "magic".
- The examples fit any setting: a bar fight, an old story, a suspicious official. The magic bow Northwind is no longer called an ice bow.
- The side tab with the setting's name sits a little lower, below the round corner of its frame.

## v1.5.8 · 26 December 2026

**Setting content has its own look** (item 163). No rules changed.

- Everything that belongs to the Medieval pack is inside an orange frame, with orange table headers and a side tab that says "Medieval". Core rules look the same as before.
- Your Hero and Build The Challenges have both kinds, so they now say Core and Medieval at the top. Only the class abilities, the gear, the random encounters and the boss fights are framed.
- A new setting pack only needs its own color and name.
- The two tutorial videos no longer show a version number, so they stay right until a rule they show changes.

## v1.5.7 · 25 December 2026

**Every enemy rolls its own Initiative** (item 162). One roll for each kind of enemy did not work well.

- New enemies roll when they arrive. They no longer act with the enemy that called them.
- Elites and Bosses still get +2, and heroes still win ties.
- Fights last as many rounds as before. Groups of the same enemy are a little less dangerous, because they no longer all act at once.

## v1.5.6 · 22 December 2026

Fixes from six playtests of v1.5.5 (items 145–161).

**Fights end when they're decided.** The last enemy standing gives up at half HP, unless it's a Boss or mindless. A Normal fight now lasts about 4, 5, 8, 10 and 13 rounds at levels 1 to 5. Most of the rounds that are gone were everybody against one enemy.

**First Mission**

- Grosh tells his story even at 0 HP, so the cake can still end the fight.
- With Veteran Heroes, Grosh has two Orcs, and the last thief gives up like in the normal game.

**Balance**

- Battlefield gives +1 AP to one ally, once per turn. It was by far the strongest ability.
- Master Assassin doubles the crit, and Last Stand leaves you at 1 HP.
- A Stimulant gives +4 AP.
- A bomb that misses still deals half damage.

**Clearer rules**

- Cover works for the whole zone, against ranged attacks from other zones.
- Hidden ends when you lose your cover or the darkness. Sneaking up on enemies doesn't make you Hidden.
- Clearing a jammed weapon also reloads it, and a grapple needs no free hand.
- Nobody gets past a hero who holds a door. From level 3, the goal is to hold it for 6 rounds.
- Bargaining with enemies is Social vs 15.
- In Role Play, abilities cost no AP.
- Motivation is an extra Rally, so a Leader can use both in one turn.
- Goblins don't set off Reach. Enemies of the same kind roll Initiative together, also when one of them has a name.
- A level 4 start gets the same extra gear as a level 3 start.

## v1.5.5 · 22 December 2026

Fixes from the third round of AI playtests (items 134–144). Together they keep fights as hard as before.

**Clearer rules**

- Prone lasts until you stand up (1 AP). While you're Prone, you can't change zones.
- A natural 20 on a Dodge always cancels the hit. A Dodge against a reaction doesn't use up your own reaction.
- Bombs and other items thrown at an enemy are Ranged attacks.
- On a crit, all damage dice are rolled twice, also the extra ones from abilities.
- Only changing zones causes reactions, not moving inside your zone.
- Morale Action shows its difficulty, a dropped item costs 2 AP to grab, and nobody counts ammo.

**Hero cards.** The Starter Heroes' cards explain Aim, crits, the AP cost of items and the Hero Moment. The weapon tables show the most Aim you can spend.

**Balance**

- Reload costs 1 AP, and the hand crossbow deals 1d6.
- Heavy weapons deal 1d8 + 1.
- Rally gives +2, Second Wind heals 1d8, Smelling Salts wake an ally at 5 HP, and a Flash Bomb stuns.
- Motivational Presence is now called Motivation: once per combat, 2 AP, allies at Short range get Advantage on their next roll.

**First Mission.** A hint that Grosh wants the cake, clear targets for the thieves, cover at the cart, and the last thief gives up at half HP.

## v1.5.4 · 22 December 2026

- Body parts say left and right for arms and legs (item 133). The effects stay the same.

## v1.5.3 · 22 December 2026

- Enemies can Aim again, with the AP they have to spare. The page says how much for each kind of weapon (item 131, instead of item 120).
- Quick Fix reaches Adjacent allies, and Tactical Command reaches Short range (item 130).
- You can carry 5 utility items, or 6 and a Backpack (item 130).
- Bonuses from different abilities add up, like Weapon Master and Dual Specialty (item 130).

## v1.5.2 · 22 December 2026

- Healing Wave only reaches allies in the healer's own zone. It also works outside combat now (item 129).

## v1.5.1 · 22 December 2026

- Healing Wave works once per round for the whole party (item 128).

## v1.5 · 22 December 2026

**Longer fights.** A Normal fight now lasts about 5, 6, 10, 12 and 15 rounds at levels 1 to 5. Before, it was 3 to 5 rounds at every level (item 127).

- Heroes have 15 + Body HP, and +5 HP at each new level.
- Enemy HP is ×2 at levels 1–2, ×4 at levels 3–4 and ×5 at level 5.
- Potions, bombs and traps roll more dice to match.
- 1/combat abilities come back after every 5 rounds.
- Level 2 uses the Threat of level 3, and lair actions come every 2nd round.

**Advantage and Disadvantage.** Roll two d20 and keep the best or the worst. This replaces the small bonuses that came from the situation (item 111).

**Clearer rules**

- Ranges are maximums: Short is up to 1 zone away (item 113).
- One Initiative roll for each kind of enemy (item 114).
- How To Play explains Hidden (item 116).
- Hero cards say how to hit, dodge and use First Aid (item 119).
- Enemies Aim only if their entry says so (item 120).
- Each hero has one Hero Moment per session, and uses it before the roll (item 122).
- Backstab works when an ally is in the target's zone (item 123).
- Analyze has a fixed difficulty and two options (item 124).
- Small wording fixes (item 126).

**Stronger choices**

- Weapon Master and Dual Specialty also add 1 damage (item 121).
- Hot Broth and Prepared do more (item 125).

**First Mission**

- The fight ends when only goblins are left, so everyone gets a turn (item 112).
- Rules for throwing a cake tier or giving it away (item 115).
- One hero rolls for the goose, and anyone can add successes to stop the cart (items 117, 118).

## v1.4.2 · 22 December 2026

- Town guards call for help once per group (item 100).
- The Assassin uses Tough numbers and still costs 8 Threat (item 101).
- Four random encounters are easier, and "Scale it" matches the Threat table (items 101, 102, 104).
- The Wraith heals half the damage it deals (item 103).
- The Quick twist works once per combat (item 105).
- Toughness halves the damage of one hit (item 106).
- Inspire heals 1d4, and Quick Recovery heals 2 HP (item 107).
- Enemies with a push can choose not to use it (item 108).
- Halves round down, and three more small answers (item 109).
- New tip: spread enemy attacks (item 110).
- All four books also come in one PDF.

## v1.4.1 · 22 December 2026

- The hand crossbow and the rapier now deal 1d6 + 1 (items 98, 99).

## v1.4 · 22 December 2026

- New **Compendium Handbook**: five Starter Heroes, five Veteran Heroes, a first mission and a playtest sheet (items 5, 13, 53).

**First balance check with a fight simulator**

- Bosses cost 20 Threat or more and are for levels 4–5. Before that, an Elite is the boss (item 82).
- Threat grows with the heroes' level (item 86).
- Ghosts and Wraiths take half damage from normal weapons, so a party without magic can win (item 85).
- Burning always gives allies a turn to help (item 83).
- New heroes start with Light or Medium armor, not Plate (item 84).
- Fire Bolt adds Mind to its damage (item 87).
- Light weapons add the attribute to damage once per turn, and the rapier costs 3 AP (items 88, 97).
- A mission pays each hero about 50 G × their level (item 89).
- Bombs hit everyone in the zone (item 91).
- Dodge also works against normal attacks, and then it uses your reaction (item 92).
- New rule for group rolls (item 95).
- Clearer wording in four places (items 90, 93, 94, 96).

## v1.3 · 22 December 2026

This includes v1.1 and v1.2, which weren't saved on their own (items 1 to 81).

- New **Enemies Handbook**. Enemies follow the same rules as heroes.
- Pages are marked Core (any setting) or Medieval (the first setting pack).
- The Personality attribute is now Social.
- Moving inside your zone is free. Reactions cost 1 saved AP, one per round.
- You can attack as often as your AP allows, and Aim counts for one attack.
- A crit rolls the damage dice twice. A natural 1 is a setback you can recover from.
- New for heroes: Hero Moment, First Aid, money and prices, and items in three grades.
- All damage reduction together stops at −3.
- New for the GM: surprise, opposed rolls, grappling, cover, traps, optional rules, boss traits, random encounters and enemy twists.

## v1 · 21 December 2026

The first complete version: two pages for players and two for the GM.
