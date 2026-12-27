"""Writes the seven Buccaneering (pirate) pages, made from the Medieval pages in design/, and data/settings/buccaneering.json.
Every number is copied from Medieval, except the Blunderbuss, which has Burst (see BURST_GUN in cyberpunk.py).
The script stops if a Medieval text it needs to replace is no longer there. It overwrites changes made by hand in those pages.
Usage: python3 tools/pirates.py"""
import re,sys
import compendium as C
import cyberpunk as K
from cyberpunk import sub,words,low,save,read
paint=lambda s,everything: K.paint(s,everything).replace('width:15px;height:78px','width:15px;height:98px').replace(f'font-size: 10px; letter-spacing: .05em; color: #01132D; background: {K.M}',f'font-size: 9px; letter-spacing: .02em; color: #01132D; background: {K.M}') # room for a longer name
from heroes import B
NAME='Buccaneering'
DRAFT=False  # True writes DRAFT in place of the version
K.NAME=NAME; K.M,K.MP='#45D6CC','#DDF7F5'
if DRAFT: K.LABEL='DRAFT'
CLASSES={'Warrior':'Buccaneer','Rogue':'Scoundrel','Mystic':'Stormcaller','Leader':'Captain','Specialist':'Shipwright'}
ABIL={'Shield Wall':'Hold the Deck','Brutal Strike':'Broadside','Counter Attack':'Right Back at Ye','Unstoppable Charge':'Boarding Rush','Last Stand':'Unsinkable',
 'Backstab':'Dirty Trick','Shadow Step':'Rope Swing','Quick Hands':'Sticky Fingers','Evasion':'Slippery Eel','Master Assassin':'X Marks the Spot',
 'Fire Bolt':'Ghost Fire','Telepathy':'Shell Phone','Healing Wave':'Healing Tide','Arcane Shield':'Fog Cloak','Elemental Storm':'Perfect Storm',
 'Rally':'All Hands','Inspire':'Not Dead Yet','Tactical Command':'Hard to Port','Motivation':'Sea Shanty','Battlefield':'Full Sail',
 'Field Expert':'Old Sea Dog','Quick Fix':'Quick Fix','Deploy Gadget':'Barrel of Tricks','Exploit Weakness':'Spot the Leak','Master Plan':'Meant to Do That'}
WEAPONS={'Dagger':'Dirk','Club':'Belaying pin','Handaxe':'Hook hand','Shortsword':'Gutting knife','Sword':'Cutlass','Axe':'Boarding axe','Spear':'Boat hook','Staff':'Oar','Mace':'Frying pan',
 'Rapier':'Rapier','Flail':'Ball and chain','Greataxe':'Anchor','Greatsword':'Frozen swordfish','Halberd':'Boarding pike','Throwing knives':'Throwing knives','Sling':'Blowpipe','Hand crossbow':'Flintlock',
 'Bolas':'Fishing net','Bow':'Brace of pistols','Javelin':'Harpoon','Crossbow':'Blunderbuss','Throwing axe':'Cannonball','Longbow':'Giant slingshot','Heavy crossbow':'Musket'}
BURST='Blunderbuss'  # the one gun with Burst
ARMOR={'Leather':"Captain's coat",'Chain mail':'Chain shirt','Plate':'Diving suit','Shield':"Ship's wheel"}
UTIL={'Alchemy kit':'Powder kit','Backpack':'Sea bag','Grapnel':'Grapnel',"Healer's kit":"Surgeon's bag",'Holy symbol':'Blessed compass','Lantern':"Ship's lantern",'Lockpicks':'Lockpicks','Ration (Day)':'Hardtack (Day)','Rope':'Rope',
 'Spellbook':'Tide book','Spyglass':'Spyglass','Tinderbox':'Tinderbox','Tool kit':'Tool kit','Torch':'Torch','Waterskin':'Water flask'}
CONS={'Minor Potion':'Lime Juice','Healing Potion':"Surgeon's Tonic",'Greater Potion':"Mermaid's Tears",'Hot Broth':'Fish Stew','Smelling Salts':'Cold Bucket','Antidote':'Jellyfish Cure','Burn Salve':'Seaweed Wrap','Bull Tonic':'Turtle Soup',
 "Cat's Draught":'Eel Oil','Focus Tonic':'Black Coffee','Courage Drink':'Ginger Beer','Stimulant':'Gunpowder Tea','Blessed Charm':'Parrot Feather','Lockbreaker':'Bent Crowbar','Repair Kit':'Tar and Planks','Poison Vial':'Puffer Poison',
 'Fire Bomb':'Powder Keg','Ice Bomb':'Bottled Iceberg','Flash Bomb':'Signal Flare','Smoke Bomb':'Ink Bomb'}
# enemy: (new name, plural, weapon, special). None keeps the Medieval text
FOES={'Giant rat':('Ship rat','Ship rats',None,None),
 'Giant bat':('Cave bat','Cave bats',None,None),
 'Wolf':('Thieving monkey','Thieving monkeys',None,'Pack: a hit knocks the target prone if another monkey is in the zone'),
 'Giant spider':('Jungle spider','Jungle spiders',None,None),
 'Boar':('Giant crab','Giant crabs','Claws · Medium','Charge, sideways: changing zones and attacking costs 1 AP less'),
 'Giant snake':('Giant octopus','Giant octopuses','Tentacles · Light',None),
 'Cave bear':('Giant crocodile','Giant crocodiles','Tail · Heavy',None),
 'Bandit':('Rival pirate','Rival pirates','Cutlass · Medium',None),
 'Cultist':('Kraken cultist','Kraken cultists','Dirk · Light','1/combat: Ghost Fire, 1d6 + 1 (1d20 + Attack)'),
 'Town guard':('Navy marine','Navy marines','Boat hook · Medium, Reach','Shield: +1 Defense. 1/combat for the whole group, 2 AP: a whistle, and 2 Minion marines arrive next round'),
 'Archer':('Lookout','Lookouts','Brace of pistols · Medium',None),
 'Hedge mage':('Sea witch','Sea witches','Oar · Medium','1/combat: freezing wave, 1d4 + Frozen to one zone (1d20 + Attack)'),
 'Mercenary':('Bosun','Bosuns','Boarding pike · Heavy, Reach',None),
 'Assassin':('Pirate hunter','Pirate hunters','Dirk · Light',None),
 'Knight':('Iron diver','Iron divers','Cutlass · Medium','Diving suit: Armor −3. Right Back at Ye as a reaction'),
 'Skeleton':('Skeleton sailor','Skeleton sailors','Rusty cutlass · Medium',None),
 'Zombie':('Drowned sailor','Drowned sailors',None,None),
 'Ghoul':('Barnacle ghoul','Barnacle ghouls',None,None),
 'Ghost':("Ship's ghost","Ship's ghosts",None,'Normal weapons deal half damage; magic and blessed ones deal full. A Blessed compass blesses a weapon for the scene (2 AP). Ending its haunting banishes it. Moves through walls'),
 'Wraith':('Living fog','Living fogs',None,None),
 'Goblin':('Ship gremlin','Ship gremlins','Fork · Light',None),
 'Goblin shaman':('Gremlin cook','Gremlin cooks','Ladle · Medium',None),
 'Orc warrior':('Shark pirate','Shark pirates','Anchor · Heavy',None),
 'Harpy':('Siren','Sirens',None,None),
 'Ogre':('Island giant','Island giants','Palm tree · Heavy',None),
 'Troll':('Seaweed giant','Seaweed giants','Wet fists · Heavy',None),
 'Minotaur':('Narwhal knight','Narwhal knights','Horn · Heavy',None),
 'Bandit King':('Pirate King','','Cutlass · Medium','Traits: Summon (Minion pirates), Relentless'),
 'Necromancer':('Ghost ship captain','',"Ship's bell · Medium",'Traits: Summon (skeleton sailors), Second phase'),
 'Young dragon':('Sea dragon','',None,None),
 'Swamp hag':('Kraken','','Tentacles · Medium','Traits: Lair action (big wave: one zone is difficult terrain and Prone), Summon (ship rats)')}
LEGEND=('Red Tide', 'Cutlass', 'Brutal', 'Lifedrinker')  # the Legendary weapon that the level 5 boss carries: name, weapon, Special benefit, Legendary benefit
ENC={'Road ambush':'Boarding party','Wolf pack':'Monkey business','Crypt':'The sunken wreck','Goblin camp':'Gremlins in the hold','Cult ritual':'Calling the kraken','Spider nest':'Jungle trail','Sellswords':'Rival crew',
 'Brute and band':'Lunch on the island','Knife in the dark':'Price on your head','The labyrinth':'Narwhal cave','Haunted mill':'Fog at midnight','Harpy roost':'Siren rocks'}
HEROES={'Brunna Oakhand':('Iron Marge','Boards first. Checks which ship later.'),'Nix Larkspur':('Finn Quickwater','It was in my pocket when I got here.'),'Mira Cinder':('Coral Nightingale','Predicts the weather. Then causes it.'),
 'Tomas Vale':('Pip Hollow','Has the hat. Still looking for the ship.'),'Gerda Cogwell':('Tilly Tarbucket','That hole was there when I arrived.'),'Silvain Reed':('Dashing Delacroix','Duels at dawn. Breakfast at six.'),
 'Marn Holloway':('Doc Saltwater','Prescribes rest, limes and less biting.'),'Wren Ashdown':('Deadeye Dot','Can hit your sandwich from here.'),'Hild Ravenhall':('Big Bertrand','The fish never thaws. Nobody asks.'),
 'Alaric Quill':('Old Tempest','Argued with a hurricane. Won.')}
# shorter words, so every class ability keeps 3 lines
ABIL_TEXT=(("+1 damage when Hidden or an ally is in the target's zone","Hidden, or an ally in the target's zone: +1 damage"),('3 AP magic attack, Medium','3 AP magic, Medium'),('get +2 on their next roll','get +2 next roll'),
      ('+2 on Technology','+2 Technology'),('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: this fight, −2 damage per hit'),('an extra Rally that gives Advantage','extra All Hands, with Advantage'),('one Fire Bolt on','one Ghost Fire on'),('reveal a plan, gain a major advantage','reveal a plan, big advantage'))
COINS={'Gold':'Doubloons','Silver':'Pieces','Bronze':'Coppers'}
GREY='<span style="color: #50678A">'
coins=lambda s: re.sub(r'\b(\d+) G\b',r'\1 D',s)

def your_hero():
    s=read('Main'); a=s.index('<div class="mod"'); b=s.index('</table>',a); g=s.rindex('<div class="mod"')
    head,ab,mid,gear=s[:a],s[a:b],s[b:g],s[g:]
    for k,v in CLASSES.items(): ab=sub(ab,f'text-align: center">{k}<br>',f'text-align: center">{v}<br>')
    for k,v in ABIL.items(): ab=sub(ab,f'<b>{k}.</b>',f'<b>{v}.</b>')
    for x,y in ABIL_TEXT: ab=sub(ab,x,y)
    # consumables, in alphabetical order again
    i,j=gear.index('<li>'),gear.index('</ul>'); li=gear[i:j].strip().split('\n'); assert len(li)==20
    name=lambda x: re.search(r'<b>(.*?)\.</b>',x).group(1)
    new=sorted((x.replace(f'<b>{name(x)}.</b>',f'<b>{CONS[name(x)]}.</b>') for x in li),key=name); gear=gear[:i]+'\n'.join(new)+'\n'+gear[j:]
    gear=sub(gear,'<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 10px">','<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9.4px">')
    for k,v in COINS.items(): gear=sub(gear,f'gap: 4px">{k}<span',f'gap: 4px">{v}<span')
    k=gear.index('>Money<')-60; gear=gear[:k].replace('font-size: 10.5px; text-transform: uppercase; letter-spacing: .03em; margin-top: 0','font-size: 9.8px; text-transform: uppercase; letter-spacing: .02em; margin-top: 0')+gear[k:].replace('gap: 12px"><span>Money','gap: 9px"><span>Money',1).replace('width: 28px; height: 14px','width: 26px; height: 14px')
    gear=coins(gear); gear=sub(gear,'5 Bronze each','5 Coppers each')
    i,j=gear.index('<div style="display: flex; flex-direction: column; gap: 6px">'),gear.index('<td colspan="5"')
    t=words(gear[i:j],WEAPONS); t=sub(t,'attack and damage with Reflex','uses Reflex'); t=re.sub(r'(Brace of pistols) <span[^>]*>No shield</span>',r'\1',t)
    t=t.replace('white-space: nowrap; margin-left: 3px"><span class="cb">','white-space: nowrap; margin-left: 1px"><span class="cb">')
    t=t.replace(' <span style="white-space: nowrap; margin-left: 3px; font-size: 8.5px; color: #50678A">All Two-Handed</span>','')
    t=t.replace('margin-left: 0"><span class="cb">','margin-left: 1px"><span class="cb">').replace('flex-direction: column; gap: 6px">','flex-direction: column; gap: 4px">')
    t=t.replace('class="t sk" style="font-size: 10px"','class="t sk" style="font-size: 9.6px"')
    gear=K.burst_row(gear[:i]+t+gear[j:],BURST); gear=sub(gear,'minmax(0, 1fr) 246px; gap: 10px','minmax(0, 1fr) 238px; gap: 8px')
    gear=sub(gear,'Light &amp; thrown Short · Medium Medium · Heavy Long · Crossbows ignore 1 armor','Light, Harpoon, Cannonball &amp; Blunderbuss Short · other Medium Medium · Heavy Long · All Heavy: Two-Handed · Brace of pistols: no shield · Reload ignores 1 armor')
    i=gear.index('Armor</th>'); t=gear[i:]; gear=gear[:i].replace('width: 33%">','width: 39%">')
    x,y=t.split('</table>',1)
    for o,n in (('width: 20%','width: 19%'),('width: 29%','width: 25%'),('width: 18%','width: 17%')): x=sub(x,o,n)
    x=x.replace('<td>','<td style="white-space: nowrap; padding-left: 4px; padding-right: 0">'); t=x+'</table>'+y
    for k,v in ARMOR.items(): t=sub(t,f'>{k}<',f'>{v}<')
    t=sub(t,'>Held<','>Shield<')
    t=sub(t,'columns: 3; column-gap: 8px; font-size: 10px; line-height: 1.5">','display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9px; line-height: 1.65">')
    t=sub(t,'padding: 0 6px; list-style','padding: 0 2px; list-style')
    for k,v in UTIL.items(): t=sub(t,f'</span>{k}</li>',f'</span>{v}</li>')
    gear=sub(gear,'A Backpack','A Sea bag') if 'A Backpack' in gear else gear
    save('PirateMain',paint(head+ab+mid+gear+t,False))

def challenges():
    s=read('Monsters1'); s=sub(s,'belong to the medieval pack','belong to the Buccaneering pack')
    i=s.rindex('<div class="mod"'); h,t=s[:i],s[i:]
    for k,v in ENC.items(): t=sub(t,f'<b>{k}</b>',f'<b>{v}</b>')
    t=words(t,K.foe_words(FOES))
    t=t.replace('gap: 6px">\n<div style="background: #E8F1FF;','gap: 4px; font-size: 9.7px">\n<div style="background: #E8F1FF;')
    t=sub(sub(t,'width: 32%">Encounter','width: 26%">Encounter'),'width: 60%">Enemies (B','width: 66%">Enemies (B')
    save('PirateMonsters1',paint(h+t,False))

def bestiary():
    s=read('Monsters2')
    s=sub(s,"The medieval pack's enemies. Numbers come from each tier's template column, Threat from the table below. Other settings swap this page.",
      "The enemies of the seven seas. Numbers come from each tier's template column, Threat from the table below. Marines are for ports with a grumpy governor. Out here every sailor's story is true, and some only want company.")
    for k,v in (('Beasts','Sea and jungle'),('Undead','Drowned crew'),('Monsters','Sea legends')): s=sub(s,f'letter-spacing: .03em">{k}</td>',f'letter-spacing: .03em">{v}</td>')
    for k,(n,_,w,sp) in FOES.items():
        r=re.search(rf'<tr><th scope="row">{re.escape(k)}</th>(<td[^>]*>)(.*?)</td>(<td[^>]*>)(.*?)</td><td>(.*?)</td></tr>',s); assert r,k
        a,tier,b,ow,os_=r.groups(); kind=lambda x: x.split('·')[1].split(',')[0].strip()
        if w: assert kind(w)==kind(ow),(k,w,ow)
        s=s.replace(r.group(0),f'<tr><th scope="row">{n}</th>{a}{tier}</td>{b}{w or ow}</td><td>{sp or os_}</td></tr>')
    s=sub(s,'1d6 Silver','1d6 Pieces'); s=sub(s,'<b>Standard:</b> 1d6 Gold','<b>Standard:</b> 1d6 Doubloons'); s=sub(s,'2d6 Gold +','2d6 Doubloons +'); s=sub(s,'5d6 Gold,','5d6 Doubloons,'); s=K.legend(s,FOES,LEGEND)
    save('PirateMonsters2',paint(s,True))

def hero_words():
    m={}
    for x in (ABIL,WEAPONS,CONS): m.update(x)
    for x in (WEAPONS,ARMOR,UTIL): m.update(low(x))
    m.update({k:v for k,v in ARMOR.items() if k!='Shield'}); m.update(CLASSES)
    m.update({'leather armor':"captain's coat",'Leather armor':"Captain's coat",'ration':'hardtack','lantern':'lantern','Warden':"Ship's Surgeon",'Archmage':'Master Stormcaller','Charge':'Boarding Rush'})
    for k,(n,_) in HEROES.items(): m[k]=n
    return m
def heroes():
    m=hero_words()
    for f,title,lab,txt,L in (('PirateCompendium1','Starter Heroes','PICK &amp; PLAY',"Pick a hero, cut out the card and play. The numbers are already added up. Tick a box when it's used up.",{1}),
       ('PirateCompendium2','Veteran Heroes','LEVEL 3 &amp; 5',"For bigger missions or late arrivals. Tick a box when it's used up, and clear the 1/combat ones after every 5 rounds. Mixed levels are fine: add up each hero's Threat and use the enemy HP that fits most heroes.",{3,5})):
        cards=[]
        for b in B:
            if b['h']['lvl'] not in L: continue
            c=C.card(b); n,tag=HEROES[b['h']['name']]
            c=words(sub(c,C.E(b['h']['tag']),'@TAG@'),m).replace('@TAG@',C.E(tag))
            c=c.replace('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: −2 damage per hit')
            cards.append(K.burst_card(re.sub(r'\b(\d+) G</b>',r'\1 D</b>',c).replace('Boat hook, Reach: as','Boat hook: as').replace(', next turn Reload (1) first',', Reload next turn').replace('or Right Back at Ye a miss','or Right Back at Ye').replace('Ball and chain</b> '+C.SM('ignores 1 armor'),'Ball and chain</b>').replace('Ball and chain (3) + Quick Fix (2)','Ball and chain (3) + Quick Fix (2) · The ball and chain ignores 1 armor').replace('+2 Mind, one roll','+2 Mind, 1 roll').replace('zone: 2d4 + Frozen','2d4 + Frozen'),BURST))
        save(f,paint(C.page(title,C.band(lab,txt),'\n'.join(cards)),True))

VET=('9','14')  # rounds, from the simulator: vet aid=6
def mission():
    from compendium import READ,BIG,scene,ZB,ARR,H2,HPW,SG,band,page
    G=GREY
    s1=READ('“The Soggy Anchor is loud, dark and slightly tilted. On the best chair sits a green parrot with a tiny hat. He is sitting on a map. ‘What a crew,’ he says. ‘I have met smarter cabbages.’”')+f'''
<p><b>Admiral Pudding</b> insults everybody, but hates being alone. How do the heroes get the map?</p>
<ul>
<li><b>Charm him or offer a snack:</b> Social + Persuasion {G}vs 10</span>, Advantage with hardtack (Marge and Pip carry some)</li>
<li><b>Find the clues in his rude songs:</b> Mind + Awareness {G}vs 10</span></li>
<li><b>Pull the map out from under him:</b> Reflex + Stealth or Sleight of Hand {G}vs 15</span></li>
<li><b>Any other fun plan:</b> {G}vs 10.</span> A good time for a Hero Moment.</li>
</ul>
<p><b>Agree on one plan.</b> One hero rolls, once. Either way, they get the map, and Pudding joins the crew, uninvited.</p>
<p><b>Success:</b> he likes them. Once today, he gives a hero Advantage on a roll: a peck, a warning, a well-timed insult.</p>
<p><b>Fail:</b> he sings the whole plan out loud, all the way to the ship.</p>
'''
    s2=READ('“Five golden coconuts shine in an old chest at the back of the cave. You lift the chest. Something clicks. Rocks fall across the way out, and the sea comes in.”')+f'''
<p>The heroes start at the chest. Each round they get 5 AP and act in any order. At the end of each round, <b>the tide fills one zone</b>. The chest floats along for free.</p>
<p><b>To clear the way out:</b> as many successes as heroes, over all rounds, from anyone in the tunnel, one zone up. 2 AP, any skill that fits, vs 10: move rocks (Force), rig a pulley (Technology), read the currents (Survival), direct the crew (Leadership), find a gap (Awareness). Once it opens, everyone is out. Still blocked after round 3? The sea shoots you out, with one coconut at most.</p>
<p style="display: flex; align-items: center; gap: 7px"><b style="white-space: nowrap">Coconuts</b><span style="display: inline-flex; gap: 4px">{BIG*5}</span><span>A fail costs one. Roll 1d4:</span></p>
<p><b>1</b> a giant clam closes on it · <b>2</b> a crab moves in · <b>3</b> it floats away, faster than you · <b>4</b> Pudding says it's an egg, and hides it</p>
<p style="color: #50678A"><b>Example turn:</b> Tilly changes zones (2 AP) and rigs a pulley (2 AP). A roll of 3 + 4 = 7 vs 10: a fail. A crab has a golden house now.</p>'''
    s3=READ('“Thump. A bigger ship bumps into yours. Captain Grimsby climbs over the rail: a shark in a very good coat, with an anchor on his shoulder. ‘Give me my treasure!’ he roars. He isn\'t looking at the chest. He is looking at the parrot.”')+f'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.12fr); gap: 14px">
<div style="display: flex; flex-direction: column; gap: 5px">
<div style="display: flex; gap: 4px">{ZB("Helm","heroes (cover)",True,1.6)}{ARR}{ZB("Main deck","Grimsby's crew",False,1.6)}{ARR}{ZB("Mast","lookout",False,.8)}</div>
<p><b>Surprise:</b> if Pudding didn't sing the plan, the party can hide and wait. Everyone rolls Reflex + Stealth vs 10; if at least half succeed, the boarders skip their first turn.</p>
<p><b>Coconuts are a weapon:</b> throw one (2 AP, Short range), Reflex + Ranged Attack vs 10: 1d4 damage or Prone.</p>
<p><b>How they fight:</b> all attack the closest hero (roll if there are several), but Grimsby prefers whoever hurt him last, each gremlin takes a different hero, and the lookout shoots one that nobody is fighting. Spare AP pays for Aim: +1 crit range each.</p>
<p><b>Grimsby wants his parrot, not blood.</b> Gremlins on their own give up. The last one gives up at half HP. Asked why, Grimsby tells them, even at 0 HP. Get Pudding to forgive him (4 AP), Social + Persuasion vs 10: the fight is over. Both plans cost a coconut: Pudding wants a gift.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<table class="t lv sk" style="font-size: 9.2px; white-space: nowrap">
<thead><tr><th scope="col" style="width: 13%">Heroes</th><th scope="col" style="width: 39%">Easy · first time</th><th scope="col" style="width: 48%">Normal</th></tr></thead>
<tbody>
<tr><th scope="row">3</th><td>Grimsby, Lookout</td><td>Grimsby, Shark, Lookout</td></tr>
<tr><th scope="row">4</th><td>Grimsby, Lookout, 2 Gremlins</td><td>Grimsby, Shark, Lookout, 3 Gremlins</td></tr>
<tr><th scope="row">5</th><td>Grimsby, Lookout, 4 Gremlins</td><td>Grimsby, Shark, Lookout, 6 Gremlins</td></tr>
</tbody>
</table>
<table class="t lv sk">
<thead><tr><th scope="col" style="width: 20%">Enemy</th><th scope="col" style="width: 7%">HP</th><th scope="col" style="width: 8%">Def</th><th scope="col" style="width: 8%">Atk</th><th scope="col" style="width: 9%">Dmg</th><th scope="col" style="width: 7%">AP</th><th scope="col" style="width: 41%">Weapon and special</th></tr></thead>
<tbody>
<tr><th scope="row" style="white-space: normal">Grimsby, Shark</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Anchor, 3 AP, Aim 1. Below half HP: +1d4 damage</td></tr>
<tr><th scope="row">Lookout</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Pistols, 3 AP, Medium range, Aim 2. 1/combat: Aim for free</td></tr>
<tr><th scope="row">Gremlin</th><td>6</td><td>10</td><td>+2</td><td>1d4</td><td>3</td><td>Fork, 2 AP, Aim 1. Moves without causing reactions (or Reach)</td></tr>
</tbody>
</table>
</div>
</div>
<div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 10px; border-top: 1px solid #C9D6EA; padding-top: 5px"><b>HP now</b>{HPW("Grimsby",20)}{HPW("Shark",20)}{HPW("Lookout",20)}{HPW("Gremlins",6,6,25)}</div>'''
    end='''<section style="display: flex; flex-direction: column; gap: 5px">
'''+H2('How did it go?','Count The Coconuts')+'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 5px 16px; align-items: start">
<table class="t lv sk">
<tbody>
<tr><th scope="row" style="width: 22%">5 coconuts</th><td>Pudding calls you “almost a crew”. Each hero gets a Lime Juice.</td></tr>
<tr><th scope="row">3 or 4</th><td>The ship is fixed. It now leaks in only two places.</td></tr>
<tr><th scope="row">1 or 2</th><td>Enough for new paint. It looks wonderful while it leaks.</td></tr>
<tr><th scope="row">0</th><td>Paint five normal coconuts yellow. Social + Performance vs 10 convinces the whole harbor that they are the real treasure.</td></tr>
</tbody>
</table>
<div style="background: #01132D; color: #ffffff; padding: 6px 9px; border-radius: 3px; display: flex; flex-direction: column; gap: 3px">
<p style="'''+SG+'''; font-weight: 700; font-size: 11px; text-transform: uppercase; letter-spacing: .03em; color: #FFB020">Reward</p>
<p>50 D for each hero if you sell a coconut, real or painted.</p>
<p>If Pudding forgives Grimsby, both owe the heroes a favor. Pudding will deny it.</p>
</div>
<p style="grid-column: 1 / -1; background: #E8F1FF; border-radius: 3px; padding: 5px 10px"><b>With Veteran Heroes:</b> roll vs 15 instead of 10, and use the enemy HP for their level. Grimsby fights as a Narwhal knight (Bestiary), with two Shark pirates and the Lookout at his side: about @R3@ rounds for the three level 3 heroes, @R5@ for the two level 5 heroes.</p>
</div>
</section>'''
    end=end.replace('@R3@',VET[0]).replace('@R5@',VET[1])
    head=band('GM ONLY','Level 1 · 3–5 heroes · three short scenes, one for each mode. Give every player a Starter Hero, keep How To Play on the table, and read the blue boxes aloud.')
    story='<section style="display: flex; flex-direction: column; gap: 5px">\n'+H2('The parrot who knew too much','Find The Coconuts, Keep The Parrot, Or Paint Something Yellow')+READ('“Your ship, the Leaky Duchess, has more holes than sail. The old sailors say that five golden coconuts are hidden in a sea cave nearby. They would fix the ship, with 50 Doubloons left for each of you. Only one sailor knows the way: a very rude parrot.”')+'\n<p><b>What\'s really going on:</b> Pudding was Captain Grimsby\'s parrot for twenty years. Then Grimsby ate the last biscuit, and Pudding left with the map. Grimsby tells everyone he wants the gold. He only wants his friend back.</p>'
    zones='<div style="display: flex; gap: 5px">'+ZB('Tavern','scene 1',True)+ARR+ZB('Chest','tide: round 1')+ARR+ZB('Tunnel','tide: round 2')+ARR+ZB('Way out','round 3, then whoosh!')+'</div>\n</section>'
    two='<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px">'+scene(1,'The tavern','Role Play',s1)+scene(2,'The sea cave','Dungeon Crawling',s2)+'</div>'
    save('PirateCompendium3',paint(page('First Mission',head,'\n'.join([story+zones,two,scene(3,'The deck','Combat',s3),end])),True))

def playtest():
    s=C.playtest()
    for a,b in (('Three Starter Heroes vs An Orc Warrior And An Archer','Three Starter Heroes vs A Shark Pirate And A Lookout'),('"font-weight: 700">Road<','"font-weight: 700">Deck<'),('"font-weight: 700">Bridge<','"font-weight: 700">Gangplank<'),('"font-weight: 700">Far bank<','"font-weight: 700">Enemy mast<'),
      ('casts Fire Bolt at the archer','casts Ghost Fire at the lookout'),('Disadvantage with its bow next turn','Disadvantage with the pistols next turn'),('Changes zones to the road','Changes zones to the deck'),
      ('The axe hits a road sign','The anchor hits a barrel of limes'),('minus 2 for chain mail','minus 2 for the chain shirt'),('swings her sword','swings her cutlass'),('Cake tiers left','Coconuts left'),('Potions and First Aid used','Healing items and First Aid used')): s=sub(s,a,b)
    s=words(s,{'Mira':'Coral','Nix':'Finn','Brunna':'Marge','Tomas':'Pip','Gerda':'Tilly','Orc':'Shark','orc':'shark','Archer':'Lookout','archer':'lookout','Shield Wall':'Hold the Deck'})
    save('PirateCompendium4',paint(s,True))
def data():
    K.write_data('buccaneering',ABIL_TEXT,lambda r:r,{'Gold':('Doubloons','D'),'Silver':('Pieces','P'),'Bronze':('Coppers','C')},lambda t:t.replace('Gold','Doubloons').replace('Silver','Pieces'),X=sys.modules[__name__])
if __name__=='__main__':
    your_hero(); challenges(); bestiary(); heroes(); mission(); playtest(); data(); print('Seven Buccaneering pages and data/settings/buccaneering.json written')
