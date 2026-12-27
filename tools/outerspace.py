"""Writes the seven Outer Space pages, made from the Medieval pages in design/, and data/settings/outer-space.json.
Every number is copied from Medieval, except the Scatter gun, which has Burst (see BURST_GUN in cyberpunk.py). One more thing plays differently: Raiders and Station guards have ray guns, so they can hit from the next zone.
Test that in the simulator with guns=1. The script stops if a Medieval text it needs to replace is no longer there.
It overwrites changes made by hand in those pages.
Usage: python3 tools/outerspace.py"""
import re,sys
import compendium as C
import cyberpunk as K
from cyberpunk import sub,words,low,paint,save,read
from heroes import B
NAME='Outer Space'
K.NAME=NAME; K.M,K.MP='#B9A2FF','#F0EBFF'
CLASSES={'Warrior':'Star Knight','Rogue':'Smuggler','Mystic':'Psychic','Leader':'Captain','Specialist':'Mechanic'}
ABIL={'Shield Wall':'Energy Wall','Brutal Strike':'Meteor Strike','Counter Attack':'Return to Sender','Unstoppable Charge':'Rocket Charge','Last Stand':'Not Today',
 'Backstab':'Cheap Shot','Shadow Step':'Vanish','Quick Hands':'Sticky Fingers','Evasion':'Lucky Dodge','Master Assassin':'One in a Million',
 'Fire Bolt':'Solar Flare','Telepathy':'Mind Link','Healing Wave':'Healing Hum','Arcane Shield':'Mind Shield','Elemental Storm':'Supernova',
 'Rally':'All Hands','Inspire':"That's an Order",'Tactical Command':'New Course','Motivation':"Captain's Speech",'Battlefield':'Full Power',
 'Field Expert':'Read the Manual','Quick Fix':'Quick Fix','Deploy Gadget':'Handy Gizmo','Exploit Weakness':'Find the Flaw','Master Plan':'Plan Z'}
WEAPONS={'Dagger':'Laser knife','Club':'Wrench','Handaxe':'Hull cutter','Shortsword':'Claw glove','Sword':'Laser sword','Axe':'Laser axe','Spear':'Energy spear','Staff':'Gravity staff','Mace':'Magnet mace',
 'Rapier':'Needle blade','Flail':'Comet flail','Greataxe':'Asteroid drill','Greatsword':'Giant laser sword','Halberd':'Docking hook','Throwing knives':'Throwing discs','Sling':'Dart gun','Hand crossbow':'Pocket laser',
 'Bolas':'Tangle orbs','Bow':'Laser rifle','Javelin':'Ray gun','Crossbow':'Plasma rifle','Throwing axe':'Scatter gun','Longbow':'Long laser','Heavy crossbow':'Plasma cannon'}
BURST='Scatter gun'  # the one gun with Burst
ARMOR={'Leather':'Flight jacket','Chain mail':'Space suit','Plate':'Battle suit','Shield':'Energy shield'}
UTIL={'Alchemy kit':'Chem set','Backpack':'Cargo pack','Grapnel':'Magnet hook',"Healer's kit":'Med scanner','Holy symbol':'Star crystal','Lantern':'Glow orb','Lockpicks':'Lock scrambler','Ration (Day)':'Space paste (Day)','Rope':'Tether',
 'Spellbook':'Thinking cap','Spyglass':'Star scope','Tinderbox':'Lighter','Tool kit':'Tool kit','Torch':'Flare','Waterskin':'Flask'}
CONS={'Minor Potion':'Smart Bandage','Healing Potion':'Healing Foam','Greater Potion':'Miracle Goo','Hot Broth':'Hot Cocoa','Smelling Salts':'Alarm Clock','Antidote':'Antitoxin','Burn Salve':'Frost Gel','Bull Tonic':'Moon Milk',
 "Cat's Draught":'Zip Juice','Focus Tonic':'Brain Candy','Courage Drink':'Party Punch','Stimulant':'Triple Espresso','Blessed Charm':'Lucky Star','Lockbreaker':'Door Popper','Repair Kit':'Duct Tape','Poison Vial':'Slug Slime',
 'Fire Bomb':'Plasma Grenade','Ice Bomb':'Comet Bomb','Flash Bomb':'Pocket Sun','Smoke Bomb':'Fog Canister'}
# enemy: (new name, plural, weapon, special). None keeps the Medieval text
FOES={'Giant rat':('Cargo rat','Cargo rats',None,None),
 'Giant bat':('Hull bat','Hull bats',None,'Flies over difficult terrain. In darkness, Hidden until it attacks'),
 'Wolf':('Moon wolf','Moon wolves',None,None),
 'Giant spider':('Crystal spider','Crystal spiders',None,None),
 'Boar':('Crater boar','Crater boars',None,None),
 'Giant snake':('Snapping vine','Snapping vines',None,None),
 'Cave bear':('Asteroid bear','Asteroid bears',None,None),
 'Bandit':('Raider','Raiders','Ray gun · Medium','Short range. Flees at half HP unless the leader is standing'),
 'Cultist':('Comet cultist','Comet cultists','Laser knife · Light','1/combat: fireball, Medium range, 1d6 + 1 (1d20 + Attack)'),
 'Town guard':('Station guard','Station guards','Ray gun · Medium','Short range. Energy shield: +1 Defense. 1/combat for the whole group, 2 AP: an alarm, and 2 Minion guards arrive next round'),
 'Archer':('Raider gunner','Raider gunners','Laser rifle · Medium',None),
 'Hedge mage':('Rogue psychic','Rogue psychics','Gravity staff · Medium','1/combat: ice blast, 1d4 + Frozen to one zone (1d20 + Attack)'),
 'Mercenary':('Mercenary','Mercenaries','Docking hook · Heavy, Reach',None),
 'Assassin':('Shapeshifter','Shapeshifters','Laser knife · Light','Looks like a friend: starts Hidden. Its first hit each combat crits'),
 'Knight':('Battle suit duelist','Battle suit duelists','Laser sword · Medium','Battle suit: Armor −3. Return to Sender as a reaction'),
 'Skeleton':('Space skeleton','Space skeletons','Rusty wrench · Medium',None),
 'Zombie':('Frozen astronaut','Frozen astronauts',None,None),
 'Ghoul':('Battery ghoul','Battery ghouls',None,None),
 'Ghost':('Ghost passenger','Ghost passengers',None,'Normal weapons deal half damage; magic and charged ones deal full. A Star crystal charges a weapon for the scene (2 AP). Ending its haunting banishes it. Moves through walls'),
 'Wraith':('Void wraith','Void wraiths',None,None),
 'Goblin':('Space gremlin','Space gremlins','Screwdriver · Light',None),
 'Goblin shaman':('Gremlin medic','Gremlin medics','Gravity staff · Medium',None),
 'Orc warrior':('Four-armed brawler','Four-armed brawlers','Asteroid drill · Heavy',None),
 'Harpy':('Singing jellyfish','Singing jellyfish','Stingers · Light',None),
 'Ogre':('Rock giant','Rock giants','Fists · Heavy',None),
 'Troll':('Goo monster','Goo monsters','Goo arms · Heavy',None),
 'Minotaur':('Horned charger','Horned chargers','Horns · Heavy',None),
 'Bandit King':('Raider King','','Laser sword · Medium','Traits: Summon (Minion raiders), Relentless'),
 'Necromancer':('Ghost ship captain','','Gravity staff · Medium','Traits: Summon (space skeletons), Second phase'),
 'Young dragon':('Star dragon','',None,None),
 'Swamp hag':('Slime Empress','','Slime whip · Medium','Traits: Lair action (sticky slime: one zone is difficult terrain and Prone), Summon (cargo rats)')}
LEGEND=('Daybreak', 'Laser sword', 'Piercing', 'Guardian')  # the Legendary weapon that the level 5 boss carries: name, weapon, Special benefit, Legendary benefit
ENC={'Road ambush':'Dock ambush','Wolf pack':'Howling moon','Crypt':'The silent ship','Goblin camp':'Engine gremlins','Cult ritual':'Comet night','Spider nest':'Crystal cave','Sellswords':'Hired trouble',
 'Brute and band':'Quarry planet','Knife in the dark':'One of you is fake','The labyrinth':'Maze asteroid','Haunted mill':'Void station','Harpy roost':'Jellyfish reef'}
HEROES={'Brunna Oakhand':('Orla Ironmoon','Brought a shield to a laser fight. Won.'),'Nix Larkspur':('Zip Calder','It was missing when I got here.'),'Mira Cinder':('Luma Vey','Knows what you think. Would rather not.'),
 'Tomas Vale':('Bram Okoro','Never lost a ship. Misplaced two.'),'Gerda Cogwell':('Pim Gasket',"That's not smoke. It's extra steam."),'Silvain Reed':('Count Velo','Bows first. Wins second.'),
 'Marn Holloway':('Nurse Tanaka','This will sting. Mostly them.'),'Wren Ashdown':('Silent Ona','Waves hello from the next moon.'),'Hild Ravenhall':('Grandpa Gravity','In my day, we had one moon.'),
 'Alaric Quill':('Oona the Endless','Saw this fight coming. Packed snacks.')}
COINS={'Gold':'Stars','Silver':'Moons','Bronze':'Comets'}
# shorter words, so every class ability keeps 3 lines
ABIL_TEXT=(("+1 damage when Hidden or an ally is in the target's zone","Hidden, or an ally in the target's zone: +1 damage"),('3 AP magic attack, Medium','3 AP magic, Medium'),('get +2 on their next roll','get +2 next roll'),
      ('+2 on Technology','+2 Technology'),('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: this fight, −2 damage per hit'),('an extra Rally that gives Advantage','extra All Hands with Advantage'),('one Fire Bolt on','one Solar Flare on'))
GREY='<span style="color: #50678A">'
stars=lambda s: re.sub(r'\b(\d+) G\b',r'\1 S',s)

def your_hero():
    s=read('Main'); a=s.index('<div class="mod"'); b=s.index('</table>',a); g=s.rindex('<div class="mod"')
    head,ab,mid,gear=s[:a],s[a:b],s[b:g],s[g:]
    for k,v in CLASSES.items(): ab=sub(ab,f'text-align: center">{k}<br>',f'text-align: center">{v}<br>')
    for k,v in ABIL.items(): ab=sub(ab,f'<b>{k}.</b>',f'<b>{v}.</b>')
    for x,y in ABIL_TEXT: ab=sub(ab,x,y)
    ab=sub(ab,'(magic)','(mind magic)')
    # consumables, in alphabetical order again
    i,j=gear.index('<li>'),gear.index('</ul>'); li=gear[i:j].strip().split('\n'); assert len(li)==20
    name=lambda x: re.search(r'<b>(.*?)\.</b>',x).group(1)
    new=sorted((x.replace(f'<b>{name(x)}.</b>',f'<b>{CONS[name(x)]}.</b>') for x in li),key=name); gear=gear[:i]+'\n'.join(new)+'\n'+gear[j:]
    gear=sub(gear,'<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 10px">','<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9.6px">')
    for k,v in COINS.items(): gear=sub(gear,f'gap: 4px">{k}<span',f'gap: 4px">{v}<span')
    gear=stars(gear); gear=sub(gear,'5 Bronze each','5 Comets each')
    i,j=gear.index('<div style="display: flex; flex-direction: column; gap: 6px">'),gear.index('<td colspan="5"')
    t=words(gear[i:j],WEAPONS); t=sub(t,'attack and damage with Reflex','uses Reflex')
    t=t.replace('white-space: nowrap; margin-left: 3px"><span class="cb">','white-space: nowrap; margin-left: 1px"><span class="cb">')
    t=t.replace(' <span style="white-space: nowrap; margin-left: 3px; font-size: 8.5px; color: #50678A">All Two-Handed</span>','')
    mace=' <span style="white-space: nowrap; margin-left: 1px"><span class="cb"></span>Magnet mace</span>'
    t=sub(t,mace,''); t=sub(t,' <span style="font-size: 8.5px; color: #50678A">ignores 1 armor</span></span>','</span>'+mace)
    t=t.replace('margin-left: 0"><span class="cb">','margin-left: 1px"><span class="cb">').replace('flex-direction: column; gap: 6px">','flex-direction: column; gap: 4px">')
    t=sub(t,' <span style="font-size: 8.5px; color: #50678A">No shield</span>','')
    t=t.replace('class="t sk" style="font-size: 10px"','class="t sk" style="font-size: 9.6px"')
    gear=K.burst_row(gear[:i]+t+gear[j:],BURST); gear=sub(gear,'minmax(0, 1fr) 246px; gap: 10px','minmax(0, 1fr) 238px; gap: 8px')
    gear=sub(gear,'Light &amp; thrown Short · Medium Medium · Heavy Long · Crossbows ignore 1 armor','Light, Ray gun &amp; Scatter gun Short · other Medium Medium · Heavy Long · Laser rifle: no shield · All Heavy: Two-Handed · Comet flail &amp; Reload ignore 1 armor')
    i=gear.index('Armor</th>'); t=gear[i:]; gear=gear[:i].replace('width: 33%">','width: 41%">')
    x,y=t.split('</table>',1)
    for o,n in (('width: 20%','width: 19%'),('width: 29%','width: 25%'),('width: 18%','width: 17%')): x=sub(x,o,n)
    x=x.replace('<td>','<td style="white-space: nowrap; padding-left: 4px; padding-right: 0">'); t=x+'</table>'+y
    for k,v in ARMOR.items(): t=sub(t,f'>{k}<',f'>{v}<')
    t=sub(t,'>Held<','>Shield<')
    t=sub(t,'columns: 3; column-gap: 8px; font-size: 10px; line-height: 1.5">','display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9.3px; line-height: 1.6">')
    t=sub(t,'padding: 0 6px; list-style: none; display: grid','padding: 0 0 0 5px; list-style: none; display: grid')
    for k,v in UTIL.items(): t=sub(t,f'</span>{k}</li>',f'</span>{v}</li>')
    gear=sub(gear,'A Backpack','A Cargo Pack') if 'A Backpack' in gear else gear
    save('SpaceMain',paint(head+ab+mid+gear+t,False))

def challenges():
    s=read('Monsters1'); s=sub(s,'belong to the medieval pack','belong to the Outer Space pack')
    i=s.rindex('<div class="mod"'); h,t=s[:i],s[i:]
    for k,v in ENC.items(): t=sub(t,f'<b>{k}</b>',f'<b>{v}</b>')
    t=words(t,K.foe_words(FOES))
    t=t.replace('gap: 6px">\n<div style="background: #E8F1FF;','gap: 4px; font-size: 9.7px">\n<div style="background: #E8F1FF;')
    t=sub(sub(t,'width: 32%">Encounter','width: 26%">Encounter'),'width: 60%">Enemies (B','width: 66%">Enemies (B')
    save('SpaceMonsters1',paint(h+t,False))

def bestiary():
    s=read('Monsters2')
    s=sub(s,"The medieval pack's enemies. Numbers come from each tier's template column, Threat from the table below. Other settings swap this page.",
      "The galaxy's enemies. Numbers come from each tier's template column, Threat from the table below. Most aliens are friendly. These are the ones who are having a bad day.")
    for k,v in (('Beasts','Space beasts'),('Undead','Ghost ship'),('Monsters','Aliens')): s=sub(s,f'letter-spacing: .03em">{k}</td>',f'letter-spacing: .03em">{v}</td>')
    for k,(n,_,w,sp) in FOES.items():
        r=re.search(rf'<tr><th scope="row">{re.escape(k)}</th>(<td[^>]*>)(.*?)</td>(<td[^>]*>)(.*?)</td><td>(.*?)</td></tr>',s); assert r,k
        a,tier,b,ow,os_=r.groups(); kind=lambda x: x.split('·')[1].split(',')[0].strip()
        if w: assert kind(w)==kind(ow),(k,w,ow)
        s=s.replace(r.group(0),f'<tr><th scope="row">{n}</th>{a}{tier}</td>{b}{w or ow}</td><td>{sp or os_}</td></tr>')
    s=sub(s,'1d6 Silver','1d6 Moons'); s=sub(s,'<b>Standard:</b> 1d6 Gold','<b>Standard:</b> 1d6 Stars'); s=sub(s,'2d6 Gold +','2d6 Stars +'); s=sub(s,'5d6 Gold,','5d6 Stars,'); s=K.legend(s,FOES,LEGEND)
    save('SpaceMonsters2',paint(s,True))

def hero_words():
    m={}
    for x in (ABIL,WEAPONS,CONS): m.update(x)
    for x in (WEAPONS,ARMOR,UTIL): m.update(low(x))
    m.update({k:v for k,v in ARMOR.items() if k!='Shield'}); m.update(CLASSES)
    m.update({'leather armor':'flight jacket','Leather armor':'Flight jacket','ration':'space paste','Warden':"Ship's Medic",'Archmage':'Master Psychic','Charge':'Rocket Charge',
      'Knives':'Discs','Two knives':'Two discs','knife':'disc','magic, legends':'aliens, legends','your magic attack':'your mind attack'})
    for k,(n,_) in HEROES.items(): m[k]=n
    return m
def heroes():
    m=hero_words()
    for f,title,lab,txt,L in (('SpaceCompendium1','Starter Heroes','PICK &amp; PLAY',"Pick a hero, cut out the card and play. The numbers are already added up. Tick a box when it's used up.",{1}),
       ('SpaceCompendium2','Veteran Heroes','LEVEL 3 &amp; 5',"For bigger missions or late arrivals. Tick a box when it's used up, and clear the 1/combat ones after every 5 rounds. Mixed levels are fine: add up each hero's Threat and use the enemy HP that fits most heroes.",{3,5})):
        cards=[]
        for b in B:
            if b['h']['lvl'] not in L: continue
            c=C.card(b); n,tag=HEROES[b['h']['name']]
            c=words(sub(c,C.E(b['h']['tag']),'@TAG@'),m).replace('@TAG@',C.E(tag))
            c=c.replace('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: −2 damage per hit')
            staff='Gravity staff</b> '+C.SM('ignores 1 armor')
            if staff in c: c=sub(c,staff,staff.replace('Gravity staff','Staff'))
            cards.append(K.burst_card(re.sub(r'\b(\d+) G</b>',r'\1 S</b>',c).replace('Energy spear, Reach: as','Energy spear: as').replace(', next turn Reload (1) first',', Reload (1) next turn').replace('only your first hit adds the +3','the first hit adds +3').replace('+2 Mind, one roll','+2 Mind, 1 roll').replace('>magic · Health','>mind magic · Health').replace('zone: 2d4 + Frozen','2d4 + Frozen'),BURST))
        save(f,paint(C.page(title,C.band(lab,txt),'\n'.join(cards)),True),ok=('Bows',))  # Count Velo bows politely

VET=('10','14')  # rounds, from the simulator: vet aid=6 bess=1
def mission():
    from compendium import READ,BIG,scene,ZB,ARR,H2,HPW,SG,band,page
    G=GREY
    s1=READ('“The parking officer is a blue jelly in a very small hat. He points at a sign: take a number. You are number 4,012. He is now serving number 6.”')+f'''
<p><b>Mr. Oom</b> has the key to the old ship. He is proud of his hat, and in twenty years nobody has said a word about it. How do the heroes get the key?</p>
<ul>
<li><b>Praise the hat or fix the number machine:</b> Social + Persuasion {G}vs 10</span>, Advantage with a tool kit (Pim carries one)</li>
<li><b>Find the right form to fill in:</b> Mind + Knowledge {G}vs 10</span></li>
<li><b>Sneak the key off its hook:</b> Reflex + Stealth or Sleight of Hand {G}vs 15</span></li>
<li><b>Any other fun plan:</b> {G}vs 10.</span> A good time for a Hero Moment.</li>
</ul>
<p><b>Agree on one plan.</b> One hero rolls, once. They always get the key.</p>
<p><b>Success:</b> Mr. Oom likes them. Once today, he gives a hero Advantage on a roll: a door, a light, a very loud horn.</p>
<p><b>Fail:</b> he calls their number on every speaker, and Mags hears it.</p>
'''
    s2=READ('“The key turns. The lights come on. The gravity goes off. Then the parking clamps open, and the old ship starts to drift, tail first, toward the sun.”')+f'''
<p>The heroes start in the cargo bay. Each round they get 5 AP and act in any order. With no gravity, changing zones costs 3 AP (difficult terrain). After each round, <b>the ship drifts one zone</b>.</p>
<p><b>To save the ship:</b> as many successes as heroes, over all rounds, from anyone on the bridge, one zone up. 2 AP, any skill that fits, vs 10: start the engine (Technology), steer (Riding / Driving / Piloting), pull the stuck lever (Force), direct the crew (Leadership), spot the loose wire (Awareness). Then fly it back. Still drifting after round 3? It gets toasted.</p>
<p style="display: flex; align-items: center; gap: 7px"><b style="white-space: nowrap">Ship parts</b><span style="display: inline-flex; gap: 4px">{BIG*5}</span><span>A fail costs one. Roll 1d4:</span></p>
<p><b>1</b> a wing says goodbye · <b>2</b> the horn comes off, still honking · <b>3</b> a door leaves without you · <b>4</b> the coffee machine escapes</p>
<p style="color: #50678A"><b>Example turn:</b> Pim floats to the bridge (3 AP) and starts the engine (2 AP). A roll of 3 + 4 = 7 vs 10: a fail. Goodbye, wing.</p>'''
    s3=READ('“The last parking spot is free. For four seconds. Then a raider with four arms puts down a folding chair, sits on it, and takes out a ray gun. ‘Eleven years,’ says Captain Mags. ‘Eleven years I have had a permit for this spot.’”')+f'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.12fr); gap: 14px">
<div style="display: flex; flex-direction: column; gap: 5px">
<div style="display: flex; gap: 4px">{ZB("Ramp","heroes, ship (cover)",True,1.6)}{ARR}{ZB("Parking spot","Mags, Dent, gremlins",False,1.6)}{ARR}{ZB("Booth","gunner",False,.8)}</div>
<p><b>Surprise:</b> if Mags didn't hear their number, the party can sneak up. Everyone rolls Reflex + Stealth vs 10; if at least half succeed, her crew skips its first turn.</p>
<p><b>The ship is a weapon:</b> throw a part (2 AP, Short range), Reflex + Ranged Attack vs 10: 1d4 damage or Prone.</p>
<p><b>How they fight:</b> all attack the closest hero (roll if there are several), but Mags prefers whoever hurt her last, each gremlin takes a different hero, and the gunner picks one that nobody is fighting. Spare AP pays for Aim: +1 crit range each.</p>
<p><b>Mags wants a parking spot, not a war.</b> Gremlins on their own give up. The last one gives up at half HP. If asked why, even at 0 HP, Mags tells them. Get Mr. Oom to stamp her permit for tomorrow (4 AP), Social + Persuasion vs 10: the fight is over. Both plans cost a part: he wants a souvenir.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<table class="t lv sk" style="font-size: 9.6px; white-space: nowrap">
<thead><tr><th scope="col" style="width: 13%">Heroes</th><th scope="col" style="width: 39%">Easy · first time</th><th scope="col" style="width: 48%">Normal</th></tr></thead>
<tbody>
<tr><th scope="row">3</th><td>Mags, Gunner</td><td>Mags, Dent, Gunner</td></tr>
<tr><th scope="row">4</th><td>Mags, Gunner, 2 Gremlins</td><td>Mags, Dent, Gunner, 3 Gremlins</td></tr>
<tr><th scope="row">5</th><td>Mags, Gunner, 4 Gremlins</td><td>Mags, Dent, Gunner, 6 Gremlins</td></tr>
</tbody>
</table>
<table class="t lv sk">
<thead><tr><th scope="col" style="width: 15%">Enemy</th><th scope="col" style="width: 7%">HP</th><th scope="col" style="width: 8%">Def</th><th scope="col" style="width: 8%">Atk</th><th scope="col" style="width: 9%">Dmg</th><th scope="col" style="width: 7%">AP</th><th scope="col" style="width: 46%">Weapon and special</th></tr></thead>
<tbody>
<tr><th scope="row">Mags</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Ray gun, 3 AP, Short range, Aim 2. Below half HP: +1d4</td></tr>
<tr><th scope="row">Dent</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Asteroid drill, 3 AP, Aim 1. Below half HP: +1d4</td></tr>
<tr><th scope="row">Gunner</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Laser rifle, 3 AP, Medium range, Aim 2. 1/combat: Aim for free</td></tr>
<tr><th scope="row">Gremlin</th><td>6</td><td>10</td><td>+2</td><td>1d4</td><td>3</td><td>Screwdriver, 2 AP, Aim 1. Moves without causing reactions (or Reach)</td></tr>
</tbody>
</table>
</div>
</div>
<div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 10px; border-top: 1px solid #C9D6EA; padding-top: 5px"><b>HP now</b>{HPW("Mags",20)}{HPW("Dent",20)}{HPW("Gunner",20)}{HPW("Gremlins",6,6,25)}</div>'''
    end='''<section style="display: flex; flex-direction: column; gap: 5px">
'''+H2('How did it go?','Count The Ship Parts')+'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 5px 16px; align-items: start">
<table class="t lv sk">
<tbody>
<tr><th scope="row" style="width: 22%">5 parts</th><td>Both queens want one just like it. Each hero gets a royal cookie: it works like a Smart Bandage.</td></tr>
<tr><th scope="row">3 or 4</th><td>It flies. Mostly forward.</td></tr>
<tr><th scope="row">1 or 2</th><td>It is now two ships, so it needs two parking spots.</td></tr>
<tr><th scope="row">0, or toasted</th><td>Is it modern art? Social + Performance vs 10 convinces both queens it was all part of the show.</td></tr>
</tbody>
</table>
<div style="background: #01132D; color: #ffffff; padding: 6px 9px; border-radius: 3px; display: flex; flex-direction: column; gap: 3px">
<p style="'''+SG+'''; font-weight: 700; font-size: 11px; text-transform: uppercase; letter-spacing: .03em; color: #FFB020">Reward</p>
<p>50 S for each hero if the queens can land.</p>
<p>If Mags gets her stamp, she owes the heroes a favor. And the old ship? It's theirs. It always was.</p>
</div>
<p style="grid-column: 1 / -1; background: #E8F1FF; border-radius: 3px; padding: 5px 10px"><b>With Veteran Heroes:</b> roll vs 15 instead of 10, and use the enemy HP for their level. Mags is a Battle suit duelist (Bestiary), with two Four-armed brawlers and a Raider gunner at her side: about @R3@ rounds for the three level 3 heroes, @R5@ for the two level 5 heroes.</p>
</div>
</section>'''
    end=end.replace('@R3@',VET[0]).replace('@R5@',VET[1])
    head=band('GM ONLY','Level 1 · 3–5 heroes · three short scenes, one for each mode. Give every player a Starter Hero, keep How To Play on the table, and read the blue boxes aloud.')
    story='<section style="display: flex; flex-direction: column; gap: 5px">\n'+H2('The last parking spot','Free The Spot, Stop The Raiders, Or Make It Look Like Part Of The Show')+READ('“Two alien queens are coming to Pancake Station to sign a peace deal, but an old ship stands in the last parking spot. No spot, no peace. The station boss pays each of you 50 Stars to move that ship in one hour.”')+'\n<p><b>What\'s really going on:</b> the old ship belongs to the heroes. They forgot where they parked. Drop hints until they notice: a mug with a hero\'s name, a seat that fits perfectly. And Captain Mags, a raider, has waited eleven years for this spot.</p>'
    zones='<div style="display: flex; gap: 5px">'+ZB('Parking office','scene 1',True)+ARR+ZB('Dock','ship: round 1')+ARR+ZB('Open space','ship: round 2')+ARR+ZB('Too close to the sun','round 3, then toasted!')+'</div>\n</section>'
    two='<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px">'+scene(1,'The parking office','Role Play',s1)+scene(2,'The old ship','Dungeon Crawling',s2)+'</div>'
    save('SpaceCompendium3',paint(page('First Mission',head,'\n'.join([story+zones,two,scene(3,'The last spot','Combat',s3),end])),True))

def playtest():
    s=C.playtest()
    for a,b in (('Three Starter Heroes vs An Orc Warrior And An Archer','Three Starter Heroes vs A Four-armed Brawler And A Raider Gunner'),('"font-weight: 700">Road<','"font-weight: 700">Ramp<'),('"font-weight: 700">Bridge<','"font-weight: 700">Dock<'),('"font-weight: 700">Far bank<','"font-weight: 700">Booth<'),
      ('casts Fire Bolt at the archer','throws a Solar Flare at the gunner'),('Disadvantage with its bow next turn','Disadvantage with the rifle next turn'),('Changes zones to the road','Changes zones to the ramp'),
      ('The axe hits a road sign','The drill hits a vending machine'),('minus 2 for chain mail','minus 2 for the space suit'),('swings her sword','swings her laser sword'),('Cake tiers left','Ship parts left'),('Potions and First Aid used','Healing items and First Aid used')): s=sub(s,a,b)
    s=words(s,{'Mira':'Luma','Nix':'Zip','Brunna':'Orla','Tomas':'Bram','Gerda':'Pim','Orc':'Brawler','orc':'brawler','Archer':'Gunner','archer':'gunner','Shield Wall':'Energy Wall','Throws two knives':'Throws two discs'})
    save('SpaceCompendium4',paint(s,True))
def data():
    K.write_data('outer-space',ABIL_TEXT,lambda r:r.replace('magic','mind magic'),{'Gold':('Stars','S'),'Silver':('Moons','M'),'Bronze':('Comets','C')},lambda t:words(t,COINS),lambda r:r.replace('magic','mind magic'),X=sys.modules[__name__])
if __name__=='__main__':
    your_hero(); challenges(); bestiary(); heroes(); mission(); playtest(); data(); print('Seven Outer Space pages and data/settings/outer-space.json written')
