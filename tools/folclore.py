"""Writes the seven Folclore (Brazilian folklore) pages, made from the Medieval pages in design/, and data/settings/folclore.json.
Every number is copied from Medieval, except the Rocket tube, which has Burst and is Medium, not Heavy (see BURST_GUN in cyberpunk.py).
The script stops if a Medieval text it needs to replace is no longer there. It overwrites changes made by hand in those pages.
Saci, Curupira, Caipora and Iara are neighbors, never enemies: keep them out of FOES.
Usage: python3 tools/folclore.py"""
import json,re,sys
import compendium as C
import cyberpunk as K
from cyberpunk import sub,words,low,paint,read
from heroes import B
NAME='Folclore'
K.NAME=NAME; K.M,K.MP='#FF8A75','#FFE9E4'
CLASSES={'Warrior':'Cowhand','Rogue':'Trickster','Mystic':'Storyteller','Leader':'Dance Caller','Specialist':'Tinkerer'}
ABIL={'Shield Wall':'Circle the Herd','Brutal Strike':'Bull Kick','Counter Attack':'Not Today','Unstoppable Charge':'Loose Bull','Last Stand':'Stubborn as a Mule',
 'Backstab':'Look Over There','Shadow Step':'Gone Like Wind','Quick Hands':'Light Fingers','Evasion':'Slippery','Master Assassin':'Last Laugh',
 'Fire Bolt':'Burning Gossip','Telepathy':'Between Us','Healing Wave':'Happy Ending','Arcane Shield':'Plot Twist','Elemental Storm':'Grand Finale',
 'Rally':'Grab a Partner','Inspire':'Up You Get','Tactical Command':'Change Partners','Motivation':'One More Song','Battlefield':'Faster, Faster',
 'Field Expert':'I Know a Trick','Quick Fix':'Quick Fix','Deploy Gadget':'Gambiarra','Exploit Weakness':'Loose Nail','Master Plan':'Meant to Do That'}
WEAPONS={'Dagger':'Pocket knife','Club':'Rolling pin','Handaxe':'Hatchet','Shortsword':'Machete','Sword':'Cane cutter','Axe':'Wood axe','Spear':'Fishing spear','Staff':'Walking stick','Mace':'Frying pan',
 'Rapier':'Umbrella','Flail':'Coconut on a rope','Greataxe':'Giant pestle','Greatsword':'Canoe paddle','Halberd':'Greasy pole','Throwing knives':'Spinning tops','Sling':'Slingshot','Hand crossbow':'Firecracker',
 'Bolas':'Boleadeira','Bow':'Bow','Javelin':'Harpoon','Crossbow':'Bottle rocket','Throwing axe':'Horseshoe','Longbow':'Longbow','Heavy crossbow':'Rocket tube'}
BURST='Rocket tube'  # the one gun with Burst
ARMOR={'Leather':'Cowhide coat','Chain mail':'Tin vest','Plate':'Iron-pot suit','Shield':'Washboard'}
UTIL={'Alchemy kit':'Herb kit','Backpack':'Straw basket','Grapnel':'Grapnel',"Healer's kit":'Home remedies','Holy symbol':'Garlic braid','Lantern':'Oil lamp','Lockpicks':'Hairpins','Ration (Day)':'Cheese bread (Day)','Rope':'Rope',
 'Spellbook':'Book of tales','Spyglass':'Spyglass','Tinderbox':'Matches','Tool kit':'Tool kit','Torch':'Torch','Waterskin':'Gourd'}
CONS={'Minor Potion':'Mint Tea','Healing Potion':'Chicken Soup','Greater Potion':"Grandma's Feijoada",'Hot Broth':'Corn Porridge','Smelling Salts':'Strong Coffee','Antidote':'Boldo Tea','Burn Salve':'Aloe Leaf','Bull Tonic':'Açaí Bowl',
 "Cat's Draught":'Cane Juice','Focus Tonic':'Lemongrass Tea','Courage Drink':'Ginger Punch','Stimulant':'Guaraná Powder','Blessed Charm':'Lucky Seed','Lockbreaker':'Greased Key','Repair Kit':'Wire and Tape','Poison Vial':'Toad Slime',
 'Fire Bomb':'Bonfire in a Jar','Ice Bomb':'Exploding Ice Pop','Flash Bomb':'Jar of Fireflies','Smoke Bomb':'Wet Firewood'}
# enemy: (new name, plural, weapon, special). None keeps the Medieval text. Peaceful ways out: see bestiary()
FOES={'Giant rat':('Giant ant','Giant ants',None,'Swarm: +1 to hit for each other ant on the same target'),
 'Giant bat':('Vampire bat','Vampire bats',None,'Flies over difficult terrain. In darkness, Hidden until it attacks'),
 'Wolf':('Peccary','Peccaries','Tusks · Light','Pack: a hit knocks the target prone if another peccary is in the zone'),
 'Giant spider':('Giant banana spider','Giant banana spiders',None,None),
 'Boar':('Giant armadillo','Giant armadillos','Claws · Medium','Rolls into a charge: changing zones and attacking costs 1 AP less'),
 'Giant snake':('Anaconda','Anacondas',None,None),
 'Cave bear':('Jaguar','Jaguars',None,None),
 'Bandit':('Cattle thief','Cattle thieves','Big stick · Medium',None),
 'Cultist':('Forest burner','Forest burners','Pocket knife · Light','1/combat: burning branch, Medium range, 1d6 + 1 (1d20 + Attack)'),
 'Town guard':('Ranch guard','Ranch guards','Pitchfork · Medium, Reach','Washboard: +1 Defense. 1/combat for the whole group, 2 AP: a whistle, and 2 Minion guards arrive next round'),
 'Archer':('Poacher','Poachers',None,None),
 'Hedge mage':('Crooked ice-pop seller','Crooked ice-pop sellers','Walking stick · Medium','1/combat: ice-pop blast, 1d4 + Frozen to one zone (1d20 + Attack)'),
 'Mercenary':('Hired thug','Hired thugs','Scythe · Heavy, Reach',None),
 'Assassin':('Trapper','Trappers','Machete · Light',None),
 'Knight':('Tin Colonel','Tin Colonels','Cane cutter · Medium','Iron-pot suit: Armor −3. Not Today as a reaction'),
 'Skeleton':('Dancing skeleton','Dancing skeletons','Spare bone · Medium',None),
 'Zombie':('Corpo-seco','Corpos-secos',None,None),
 'Ghoul':('Pisadeira','Pisadeiras',None,'Sits on your chest. Hit: the target gets −1 AP next turn'),
 'Ghost':('Bradador','Bradadores',None,'Screams. Normal weapons deal half damage; magic and garlic deal full. A Garlic braid readies a weapon for the scene (2 AP). Ending its haunting banishes it. Moves through walls'),
 'Wraith':('Alamoa','Alamoas',None,None),
 'Goblin':('Little bogeyman','Little bogeymen','Teeth · Light',None),
 'Goblin shaman':('Bicho-papão','Bichos-papões','Claws · Medium',None),
 'Orc warrior':('Cabra Cabriola','Cabras Cabriolas','Horns · Heavy',None),
 'Harpy':('Matinta Pereira','Matintas Pereiras',None,'Flies over difficult terrain. 1/combat, whistle: one hero is Stunned unless they beat 15 with Social + Insight'),
 'Ogre':('Tutu Marambá','Tutus Marambás','Fists · Heavy',None),
 'Troll':('Mapinguari','Mapinguaris',None,None),
 'Minotaur':('Mula sem cabeça','Mulas sem cabeça','Hooves · Heavy',None),
 'Bandit King':('Land Baron','','Cane cutter · Medium','Traits: Summon (Minion cattle thieves), Relentless'),
 'Necromancer':('Lobisomem','','Claws · Medium','Traits: Summon (dancing skeletons), Second phase (as a wolf)'),
 'Young dragon':('Boitatá','',None,'Traits: Lair action (living fire: 1d6 + Burning to a zone), Thick hide. At 0 HP it calms down and goes home'),
 'Swamp hag':('Cuca','',None,'Traits: Lair action (sticky swamp: one zone is difficult terrain and Prone), Summon (giant ants)')}
LEGEND=('Big River', 'Canoe paddle', 'Brutal', 'Zone Breaker')  # the Legendary weapon that the level 5 boss carries: name, weapon, Special benefit, Legendary benefit
ENC={'Road ambush':'Stolen cattle','Wolf pack':'Peccary stampede','Crypt':'Dance of the dead','Goblin camp':'Under the bed','Cult ritual':'Forest fire','Spider nest':'Banana grove','Sellswords':'The moved fence',
 'Brute and band':'Lullaby gone wrong','Knife in the dark':'Traps in the trees','The labyrinth':'Headless night','Haunted mill':'Lights on the rock','Harpy roost':'Whistle on the roof'}
HEROES={'Brunna Oakhand':('Dona Zefa','The bull apologized.'),'Nix Larkspur':('Tico Ventania','I was never here. Check your pockets.'),'Mira Cinder':('Grandma Candinha',"It's all true, except the boring parts."),
 'Tomas Vale':('Bento Sanfona','Look out, a snake! No, really this time.'),'Gerda Cogwell':('Nina Parafuso',"It's not broken. It's resting."),'Silvain Reed':('Duda Sombrinha','Never lost a duel. Or an umbrella.'),
 'Marn Holloway':('Tonho Raiz',"Drink this. Don't ask what's in it."),'Wren Ashdown':('Lia Coruja','Saw you coming. Made coffee.'),'Hild Ravenhall':('Dona Marlene','Rows upstream. The river lets her.'),
 'Alaric Quill':('Mestre Lorota','I was there. I was also somewhere else.')}
GREY='<span style="color: #50678A">'
COINS={'Gold':'Reais','Silver':'50¢','Bronze':'10¢'}
reais=lambda s: re.sub(r'\b(\d+) G\b',r'R$\1',s)
# shorter words, so every class ability keeps 3 lines
ABIL_TEXT=(("+1 damage when Hidden or an ally is in the target's zone","Hidden or ally in target's zone: +1 damage"),('3 AP magic attack, Medium','3 AP magic, Medium'),('get +2 on their next roll','get +2 next roll'),
      ('+2 on Technology','+2 Technology'),('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: this fight, −2 damage per hit'),('an extra Rally that gives Advantage','extra Partner with Advantage'),('one Fire Bolt on all','Burning Gossip, all'),('reveal a plan, gain a major advantage','a plan gives a major advantage'))
def save(f,s): # like the one in cyberpunk.py, but Folclore has bows too
    left=sorted(set(re.findall(r"\b(?:Medieval|medieval|[Gg]oblins?|[Oo]rcs?|[Pp]otions?|[Ss]pells?|[Cc]rossbows?|[Dd]aggers?|[Bb]andits?|Grosh|Gold|Silver|Bronze|\d+ G|"+'|'.join(n.split()[0] for n in HEROES)+r")\b",re.sub(r'<script.*?</script>|<style>.*?</style>','',s,flags=re.S))))
    assert not left,f'{f}: still Medieval: {left}'
    open(f'{K.D}/{f}.dc.html','w',encoding='utf-8').write(s)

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
    gear=sub(gear,'<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 10px">','<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9.6px">')
    for k,v in COINS.items(): gear=sub(gear,f'gap: 4px">{k}<span',f'gap: 4px">{v}<span')
    gear=reais(gear); gear=sub(gear,'5 Bronze each','50 centavos each')
    i,j=gear.index('<div style="display: flex; flex-direction: column; gap: 6px">'),gear.index('<td colspan="5"')
    t=words(gear[i:j],WEAPONS); t=sub(t,'attack and damage with Reflex','uses Reflex')
    t=t.replace('white-space: nowrap; margin-left: 3px"><span class="cb">','white-space: nowrap; margin-left: 1px"><span class="cb">')
    t=t.replace(' <span style="white-space: nowrap; margin-left: 3px; font-size: 8.5px; color: #50678A">All Two-Handed</span>','')
    pan=' <span style="white-space: nowrap; margin-left: 1px"><span class="cb"></span>Frying pan</span>'
    t=sub(t,pan,''); t=sub(t,' <span style="font-size: 8.5px; color: #50678A">ignores 1 armor</span></span>','</span>'+pan)
    t=t.replace('margin-left: 0"><span class="cb">','margin-left: 3px"><span class="cb">').replace('flex-direction: column; gap: 6px">','flex-direction: column; gap: 4px">')
    t=t.replace('class="t sk" style="font-size: 10px"','class="t sk" style="font-size: 9.6px"')
    gear=K.burst_row(gear[:i]+t+gear[j:],BURST); gear=sub(gear,'minmax(0, 1fr) 246px; gap: 10px','minmax(0, 1fr) 238px; gap: 8px')
    gear=sub(gear,'Light &amp; thrown Short · Medium Medium · Heavy Long · Crossbows ignore 1 armor','Light, Harpoon, Horseshoe &amp; Rocket tube Short · other Medium Medium · Heavy Long · All Heavy: Two-Handed · Coconut &amp; Reload ignore 1 armor')
    i=gear.index('Armor</th>'); t=gear[i:]; gear=gear[:i].replace('width: 33%">','width: 39%">')
    x,y=t.split('</table>',1)
    for o,n in (('width: 20%','width: 19%'),('width: 29%','width: 25%'),('width: 18%','width: 17%')): x=sub(x,o,n)
    x=x.replace('<td>','<td style="white-space: nowrap; padding-left: 4px; padding-right: 0">'); t=x+'</table>'+y
    for k,v in ARMOR.items(): t=sub(t,f'>{k}<',f'>{v}<')
    t=sub(t,'>Held<','>Shield<')
    t=sub(t,'columns: 3; column-gap: 8px; font-size: 10px; line-height: 1.5">','display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9.2px; line-height: 1.63">')
    for k,v in UTIL.items(): t=sub(t,f'</span>{k}</li>',f'</span>{v}</li>')
    t=sub(t,'</span>Grapnel</li>','@@'); t=sub(t,'</span>Cheese bread (Day)</li>','</span>Grapnel</li>'); t=sub(t,'@@','</span>Cheese bread (Day)</li>') # the two longest names share a column
    gear=sub(gear,'A Backpack','A Straw Basket') if 'A Backpack' in gear else gear
    save('FolkMain',paint(head+ab+mid+gear+t,False))

def challenges():
    s=read('Monsters1'); s=sub(s,'belong to the medieval pack','belong to the Folclore pack')
    i=s.rindex('<div class="mod"'); h,t=s[:i],s[i:]
    for k,v in ENC.items(): t=sub(t,f'<b>{k}</b>',f'<b>{v}</b>')
    t=words(t,K.foe_words(FOES))
    t=t.replace('gap: 6px">\n<div style="background: #E8F1FF;','gap: 4px; font-size: 9.7px">\n<div style="background: #E8F1FF;')
    t=sub(sub(t,'width: 32%">Encounter','width: 24%">Encounter'),'width: 60%">Enemies (B','width: 68%">Enemies (B')
    t=t.replace('<table class="t','<table style="font-size: 9.8px" class="t',1)
    save('FolkMonsters1',paint(h+t,False))

def bestiary():
    s=read('Monsters2')
    s=sub(s,"The medieval pack's enemies. Numbers come from each tier's template column, Threat from the table below. Other settings swap this page.",
      "The town's enemies. Numbers come from each tier's template column, Threat from the table below. Beaten animals run away. <b>Saci, Curupira, Caipora and Iara</b> are not here: they are neighbors, who help, trick or test the heroes.")
    for k,v in (('Beasts','Wild animals'),('Undead','Night frights'),('Monsters','Legends')): s=sub(s,f'letter-spacing: .03em">{k}</td>',f'letter-spacing: .03em">{v}</td>')
    for k,(n,_,w,sp) in FOES.items():
        r=re.search(rf'<tr><th scope="row">{re.escape(k)}</th>(<td[^>]*>)(.*?)</td>(<td[^>]*>)(.*?)</td><td>(.*?)</td></tr>',s); assert r,k
        a,tier,b,ow,os_=r.groups(); kind=lambda x: x.split('·')[1].split(',')[0].strip()
        if w: assert kind(w)==kind(ow),(k,w,ow)
        s=s.replace(r.group(0),f'<tr><th scope="row">{n}</th>{a}{tier}</td>{b}{w or ow}</td><td>{sp or os_}</td></tr>')
    s=sub(s,'1d6 Silver','1d6 × 50 centavos'); s=sub(s,'<b>Standard:</b> 1d6 Gold','<b>Standard:</b> R$1d6'); s=sub(s,'2d6 Gold +','R$2d6 +'); s=sub(s,'5d6 Gold,','R$5d6,'); s=K.legend(s,FOES,LEGEND)
    # only below half HP, so they never skip a whole fight
    s=sub(s,'</table>\n</section>','</table>\n<p style="margin-top: 5px"><b>Another way out:</b> below half HP, a hero can end some fights like in the old stories (2 AP, vs 15). Promise Matinta Pereira a gift (Persuasion), show the Mapinguari a sloth, real or fake (Deception), or pull off the bridle of the Mula sem cabeça to end her curse (Grappling).</p>\n</section>')
    s=sub(s,'padding-top:1.8px;padding-bottom:1.7px','padding-top:1.2px;padding-bottom:1.2px')
    save('FolkMonsters2',paint(s,True))

def hero_words():
    m={}
    for x in (ABIL,WEAPONS,CONS): m.update(x)
    for x in (WEAPONS,ARMOR,UTIL): m.update(low(x))
    m.update({k:v for k,v in ARMOR.items() if k!='Shield'}); m.update(CLASSES)
    m.update({'leather armor':'cowhide coat','Leather armor':'Cowhide coat','ration':'cheese bread','Warden':'Herb Doctor','Archmage':'Master Storyteller','Hunter':'Lookout','Charge':'Loose Bull','Knives':'Tops','Two knives':'Two tops','knife':'top'})
    for k,(n,_) in HEROES.items(): m[k]=n
    return m
def heroes():
    m=hero_words()
    for f,title,lab,txt,L in (('FolkCompendium1','Starter Heroes','PICK &amp; PLAY',"Pick a hero, cut out the card and play. The numbers are already added up. Tick a box when it's used up.",{1}),
       ('FolkCompendium2','Veteran Heroes','LEVEL 3 &amp; 5',"For bigger missions or late arrivals. Tick a box when it's used up, and clear the 1/combat ones after every 5 rounds. Mixed levels are fine: add up each hero's Threat and use the enemy HP that fits most heroes.",{3,5})):
        cards=[]
        for b in B:
            if b['h']['lvl'] not in L: continue
            c=C.card(b); n,tag=HEROES[b['h']['name']]
            c=words(sub(c,C.E(b['h']['tag']),'@TAG@'),m).replace('@TAG@',C.E(tag))
            c=c.replace('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: −2 damage per hit')
            tag=' <span style="font-size: 8.5px; color: #50678A">ignores 1 armor</span>'
            if 'Coconut on a rope</b>'+tag in c: c=sub(sub(c,'Coconut on a rope</b>'+tag,'Coconut on a rope</b>'),'Coconut on a rope (3) + Quick Fix (2)','Coconut on a rope (3) + Quick Fix (2) · The coconut ignores 1 armor')
            c=c.replace('or Not Today a miss','or use Not Today on a miss')
            cane='Walking stick</b> '+C.SM('ignores 1 armor')
            if cane in c: c=sub(c,cane,cane.replace('Walking stick','Stick'))
            c=c.replace('First Aid (2) + bottle rocket (3), next turn Reload (1) first','First Aid (2) + rocket (3), Reload (1) next turn').replace('Ice Pop (2) + bottle rocket','Ice Pop (2) + rocket')
            cards.append(K.burst_card(re.sub(r'\b(\d+) G</b>',r'R$\1</b>',c).replace('Fishing spear, Reach: as','Fishing spear: as').replace('+2 Mind, one roll','+2 Mind, 1 roll').replace('zone: 2d4 + Frozen','2d4 + Frozen'),BURST))
        save(f,paint(C.page(title,C.band(lab,txt),'\n'.join(cards)),True))

VET=('9','14')  # rounds, from the simulator: vet aid=6
def mission():
    from compendium import READ,BIG,scene,ZB,ARR,H2,HPW,SG,band,page
    G=GREY
    s1=READ('“The accordion has been playing for nine hours. The player saw everything. He is not going to stop playing to tell you.”')+f'''
<p><b>Totonho</b> saw who took the cap. He swore to play until somebody claps, but everybody is too busy dancing. How do the heroes get the story?</p>
<ul>
<li><b>Clap or fix the squeaky key:</b> Social + Persuasion {G}vs 10</span>, Advantage with a tool kit (Nina carries one)</li>
<li><b>Follow the wet claw prints:</b> Mind + Awareness {G}vs 10</span></li>
<li><b>Search behind the food stalls, unseen:</b> Reflex + Stealth or Sleight of Hand {G}vs 15</span></li>
<li><b>Any other fun plan:</b> {G}vs 10.</span> A good time for a Hero Moment.</li>
</ul>
<p><b>Agree on one plan.</b> One hero rolls, once. Either way, they learn that the Cuca took the cap to her cave in the forest.</p>
<p><b>Success:</b> Totonho likes them. Once today, he gives a hero Advantage on a roll: a chord, a cheer, a very loud wrong note.</p>
<p><b>Fail:</b> he tells the story as a song. The whole forest hears it, and so does the Cuca.</p>
'''
    s2=READ('“The path is full of footprints. They all lead out of the forest, but nobody ever came out. Something giggles. Behind you, the whirlwinds have found the path too.”')+f'''
<p><b>Curupira</b>, whose feet point backward, guards this forest. He won't hurt the heroes: he wants to see if they are clever. They start at the forest edge. Each round they get 5 AP and act in any order. At the end of each round, <b>the whirlwinds move up one zone</b>.</p>
<p><b>To find the cave:</b> as many successes as heroes, over all rounds, from anyone on the path, one zone up. 2 AP, any skill that fits, vs 10: read the tracks backward (Awareness), ask Curupira nicely (Persuasion), look from a tree (Athletics), remember an old tale (Knowledge). Then everyone is there. Still lost after round 3? The wind throws you in.</p>
<p style="display: flex; align-items: center; gap: 7px"><b>Sweets</b><span style="display: inline-flex; gap: 4px">{BIG*5}</span><span>Every failed roll costs one. Roll 1d4:</span></p>
<p><b>1</b> the wind eats it · <b>2</b> a monkey says thank you · <b>3</b> you sat on it · <b>4</b> Curupira takes a toll</p>
<p style="color: #50678A"><b>Example turn:</b> Nina changes zones (2 AP) and reads the tracks (2 AP). A roll of 3 + 2 = 5 vs 10: a fail. She sat on it.</p>'''
    s3=READ('“A cave, a pot, and a bed with seven pillows. The Cuca has the head of an alligator and very red eyes. Saci\'s cap is pulled down over her ears. ‘One night,’ she says. ‘I sleep ONE night every seven years. And you people bought an accordion.’”')+f'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.12fr); gap: 14px">
<div style="display: flex; flex-direction: column; gap: 5px">
<div style="display: flex; gap: 4px">{ZB("Cave mouth","heroes (cover)",True,1.6)}{ARR}{ZB("Bed","Cuca, Cabra, bogeys",False,1.6)}{ARR}{ZB("Ledge","poacher",False,.8)}</div>
<p><b>Surprise:</b> if no song warned her, everyone rolls Reflex + Stealth vs 10. If half succeed, her friends skip their first turn.</p>
<p><b>Sweets are a weapon:</b> throw one (2 AP, Short range), Reflex + Ranged Attack vs 10: 1d4 damage or Prone.</p>
<p><b>How they fight:</b> all attack the closest hero (roll if there are several), but the Cuca prefers whoever hurt her last, each bogey takes a different hero, and the poacher shoots one that nobody is fighting. Spare AP pays for Aim: +1 crit range each.</p>
<p><b>She wants sleep, not a fight.</b> Bogeys on their own give up. The last one gives up at half HP. Asked why, even at 0 HP, she tells them. Bring a sweet and sing a lullaby (4 AP), Social + Performance vs 10: she snores, the fight is over. Both plans cost a sweet.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<table class="t lv sk" style="font-size: 9.6px; white-space: nowrap">
<thead><tr><th scope="col" style="width: 13%">Heroes</th><th scope="col" style="width: 39%">Easy · first time</th><th scope="col" style="width: 48%">Normal</th></tr></thead>
<tbody>
<tr><th scope="row">3</th><td>Cuca, Poacher</td><td>Cuca, Cabra, Poacher</td></tr>
<tr><th scope="row">4</th><td>Cuca, Poacher, 2 Bogeys</td><td>Cuca, Cabra, Poacher, 3 Bogeys</td></tr>
<tr><th scope="row">5</th><td>Cuca, Poacher, 4 Bogeys</td><td>Cuca, Cabra, Poacher, 6 Bogeys</td></tr>
</tbody>
</table>
<table class="t lv sk" style="font-size: 9.6px">
<thead><tr><th scope="col" style="width: 15%">Enemy</th><th scope="col" style="width: 7%">HP</th><th scope="col" style="width: 8%">Def</th><th scope="col" style="width: 8%">Atk</th><th scope="col" style="width: 9%">Dmg</th><th scope="col" style="width: 7%">AP</th><th scope="col" style="width: 46%">Weapon and special</th></tr></thead>
<tbody>
<tr><th scope="row">Cuca</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Claws, 3 AP, Aim 1. Below half HP: +1d4 damage</td></tr>
<tr><th scope="row">Cabra</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Horns, 3 AP, Aim 1. Below half HP: +1d4 damage</td></tr>
<tr><th scope="row">Poacher</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Bow, 3 AP, Medium range, Aim 2. 1/combat: Aim for free</td></tr>
<tr><th scope="row">Bogey</th><td>6</td><td>10</td><td>+2</td><td>1d4</td><td>3</td><td>Teeth, 2 AP, Aim 1. Moves without causing reactions (or Reach)</td></tr>
</tbody>
</table>
<p style="color: #50678A">The Cuca is too tired to fight like the Boss in the Bestiary.</p>
</div>
</div>
<div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 10px; border-top: 1px solid #C9D6EA; padding-top: 5px"><b>HP now</b>{HPW("Cuca",20)}{HPW("Cabra",20)}{HPW("Poacher",20)}{HPW("Bogeys",6,6,25)}</div>'''
    end='''<section style="display: flex; flex-direction: column; gap: 5px">
'''+H2('How did it go?','Count The Sweets')+'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 5px 16px; align-items: start">
<table class="t lv sk">
<tbody>
<tr><th scope="row" style="width: 22%">5 sweets</th><td>Each hero gets one to keep: it works like a Mint Tea.</td></tr>
<tr><th scope="row">3 or 4</th><td>One for the mayor. He asks for two.</td></tr>
<tr><th scope="row">1 or 2</th><td>The mayor gets half a sweet and gives half a speech.</td></tr>
<tr><th scope="row">0, or thrown in</th><td>You must explain this to the cook. Social + Performance vs 10 convinces everyone it was all part of the show.</td></tr>
</tbody>
</table>
<div style="background: #01132D; color: #ffffff; padding: 6px 9px; border-radius: 3px; display: flex; flex-direction: column; gap: 3px">
<p style="'''+SG+'''; font-weight: 700; font-size: 11px; text-transform: uppercase; letter-spacing: .03em; color: #FFB020">Reward</p>
<p>R$50 for each hero if Saci has his cap.</p>
<p>If the Cuca got to sleep, she owes them a favor. Ask in seven years.</p>
</div>
<p style="grid-column: 1 / -1; background: #E8F1FF; border-radius: 3px; padding: 5px 10px"><b>With Veteran Heroes:</b> roll vs 15 instead of 10, and use the enemy HP for their level. The Cuca fights like a Mula sem cabeça (Bestiary), with two Cabras Cabriolas and the Poacher at her side: about @R3@ rounds for the three level 3 heroes, @R5@ for the two level 5 heroes.</p>
</div>
</section>'''
    end=end.replace('@R3@',VET[0]).replace('@R5@',VET[1])
    head=band('GM ONLY','Level 1 · 3–5 heroes · three short scenes, one for each mode. Give every player a Starter Hero, keep How To Play on the table, and read the blue boxes aloud.')
    story='<section style="display: flex; flex-direction: column; gap: 5px">\n'+H2('The missing red cap','Find The Cap, Sing A Lullaby, Or Make It Look Like Part Of The Show')+READ('“It\'s the night of the June festival, and a whirlwind has just eaten the cake table. Saci hops out of the dust on his one leg, with nothing on his head. ‘Somebody took my cap! Without it, my whirlwinds do what they want.’ The cook gives you five coconut sweets for the road, and promises each of you 50 Reais.”')+'\n<p><b>What\'s really going on:</b> the Cuca, a witch, sleeps only one night every seven years. It\'s tonight, and the party is too loud. She thinks that if Saci stays home, the party will stop. Saci is the biggest prankster in town, so nobody believes him. This time he is telling the truth.</p>'
    zones='<div style="display: flex; gap: 5px">'+ZB('Festival','scene 1',True)+ARR+ZB('Forest edge','whirlwinds: round 1')+ARR+ZB('Backward path','whirlwinds: round 2')+ARR+ZB('Cave mouth','round 3, then thrown in!')+'</div>\n</section>'
    two='<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px">'+scene(1,'The festival','Role Play',s1)+scene(2,'The forest','Dungeon Crawling',s2)+'</div>'
    save('FolkCompendium3',paint(page('First Mission',head,'\n'.join([story+zones,two,scene(3,'The cave','Combat',s3),end])),True))

def playtest():
    s=C.playtest()
    for a,b in (('Three Starter Heroes vs An Orc Warrior And An Archer','Three Starter Heroes vs A Cabra Cabriola And A Poacher'),('"font-weight: 700">Road<','"font-weight: 700">Square<'),('"font-weight: 700">Bridge<','"font-weight: 700">Bonfire<'),('"font-weight: 700">Far bank<','"font-weight: 700">Bandstand<'),
      ('casts Fire Bolt at the archer','throws Burning Gossip at the poacher'),('Throws two knives','Throws two spinning tops'),('Changes zones to the road','Changes zones to the square'),
      ('The axe hits a road sign','The horns hit the corn cake stall'),('minus 2 for chain mail','minus 2 for the tin vest'),('swings her sword','swings her cane cutter'),('Cake tiers left','Sweets left'),('Potions and First Aid used','Healing items and First Aid used')): s=sub(s,a,b)
    s=words(s,{'Mira':'Candinha','Nix':'Tico','Brunna':'Zefa','Tomas':'Bento','Gerda':'Nina','Orc':'Cabra','orc':'Cabra','Archer':'Poacher','archer':'poacher','Shield Wall':'Circle the Herd'})
    save('FolkCompendium4',paint(s,True))
# enemy: the peaceful way out that bestiary() prints, for the data
WAY_OUT={'Harpy':('Promise Matinta Pereira a gift (Persuasion)','persuasion'),'Troll':('show the Mapinguari a sloth, real or fake (Deception)','deception'),'Minotaur':('pull off the bridle of the Mula sem cabeça to end her curse (Grappling)','grappling')}
def data():
    K.write_data('folclore',ABIL_TEXT,lambda r:r,{'Gold':('Reais','R$'),'Silver':('50¢','50¢'),'Bronze':('10¢','10¢')},lambda t:re.sub(r'(\d+d6) Gold',r'R$\1',t).replace('1d6 Silver','1d6 × 50 centavos'),X=sys.modules[__name__])
    from layout import dump
    f=K.ROOT+'/data/settings/folclore.json'; o=json.load(open(f,encoding='utf-8')); ids={x['name']:x['id'] for x in json.load(open(K.ROOT+'/data/enemies.json',encoding='utf-8'))['bestiary']}
    for k,(text,skill) in WAY_OUT.items(): next(x for x in o['enemies']['bestiary'] if x['id']==ids[k])['peacefulEnd']={'text':text,'skill':skill,'ap':2,'difficulty':15,'when':'belowHalfHp'}
    open(f,'w',encoding='utf-8').write(dump(o)+'\n')
if __name__=='__main__':
    your_hero(); challenges(); bestiary(); heroes(); mission(); playtest(); data(); print('Seven Folclore pages and data/settings/folclore.json written')
