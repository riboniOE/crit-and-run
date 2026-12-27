"""Writes the seven Wild West pages, made from the Medieval pages in design/, and data/settings/wild-west.json.
Every number is copied from Medieval, except the Coach gun, which has Burst (see BURST_GUN in cyberpunk.py). One more thing plays differently: Outlaws and Deputies have revolvers, so they can hit from the next zone.
Test that in the simulator with guns=1. The script stops if a Medieval text it needs to replace is no longer there.
It overwrites changes made by hand in those pages.
Usage: python3 tools/wildwest.py"""
import re,sys
import compendium as C
import cyberpunk as K
from cyberpunk import sub,words,low,paint,save,read
from heroes import B
NAME='Wild West'
K.NAME=NAME; K.M,K.MP='#A3D977','#EDF7E1'
CLASSES={'Warrior':'Brawler','Rogue':'Gunslinger','Mystic':'Conjurer','Leader':'Sheriff','Specialist':'Inventor'}
ABIL={'Shield Wall':'Stand Behind Me','Brutal Strike':'Haymaker','Counter Attack':'Counter Punch','Unstoppable Charge':'Stampede','Last Stand':'Still Standing',
 'Backstab':'Easy Target','Shadow Step':'Slip Away','Quick Hands':'Quick Draw','Evasion':'Near Miss','Master Assassin':'Dead Shot',
 'Fire Bolt':'Flaming Ace','Telepathy':'Mind Reading','Healing Wave':'Miracle Cure','Arcane Shield':'Smoke and Mirrors','Elemental Storm':'Full House',
 'Rally':'Posse Up','Inspire':'On Your Feet','Tactical Command':'Move It','Motivation':'Big Speech','Battlefield':'Giddy Up',
 'Field Expert':'Jack of All Trades','Quick Fix':'Quick Fix','Deploy Gadget':'Contraption','Exploit Weakness':'Loose Screw','Master Plan':'Told You So'}
WEAPONS={'Dagger':'Boot knife','Club':'Billy club','Handaxe':'Hatchet','Shortsword':'Bowie knife','Sword':'Saber','Axe':'Wood axe','Spear':'Pitchfork','Staff':'Walking cane','Mace':'Branding iron',
 'Rapier':'Bullwhip','Flail':'Pickaxe','Greataxe':'Sledgehammer','Greatsword':'Two-man saw','Halberd':'Scythe','Throwing knives':'Throwing knives','Sling':'Slingshot','Hand crossbow':'Derringer',
 'Bolas':'Lasso','Bow':'Repeater','Javelin':'Revolver','Crossbow':'Carbine','Throwing axe':'Coach gun','Longbow':'Long rifle','Heavy crossbow':'Buffalo rifle'}
BURST='Coach gun'  # the one gun with Burst
ARMOR={'Leather':'Leather duster','Chain mail':'Iron vest','Plate':'Boilerplate suit','Shield':'Stove lid'}
UTIL={'Alchemy kit':'Tonic kit','Backpack':'Saddlebag','Grapnel':'Grapnel',"Healer's kit":"Doctor's bag",'Holy symbol':'Lucky horseshoe','Lantern':'Oil lantern','Lockpicks':'Lockpicks','Ration (Day)':'Jerky (Day)','Rope':'Rope',
 'Spellbook':'Trick deck','Spyglass':'Spyglass','Tinderbox':'Matches','Tool kit':'Tool kit','Torch':'Torch','Waterskin':'Canteen'}
CONS={'Minor Potion':'Clean Bandage','Healing Potion':"Doc's Tonic",'Greater Potion':'Miracle Elixir','Hot Broth':'Hot Coffee','Smelling Salts':'Smelling Salts','Antidote':'Snakebite Kit','Burn Salve':'Aloe Salve','Bull Tonic':'Pot of Beans',
 "Cat's Draught":'Quickhand Oil','Focus Tonic':'Peppermint Drops','Courage Drink':'Sarsaparilla','Stimulant':"Devil's Chili",'Blessed Charm':"Rabbit's Foot",'Lockbreaker':'Skeleton Key','Repair Kit':'Spare Parts','Poison Vial':'Rattler Venom',
 'Fire Bomb':'Dynamite','Ice Bomb':'Bottled Blizzard','Flash Bomb':'Flash Powder','Smoke Bomb':'Smoke Pot'}
# enemy: (new name, plural, weapon, special). None keeps the Medieval text
FOES={'Giant rat':('Prairie rat','Prairie rats',None,None),
 'Giant bat':('Mine bat','Mine bats',None,'Flies over difficult terrain. In darkness, Hidden until it attacks'),
 'Wolf':('Coyote','Coyotes',None,'Pack: a hit knocks the target prone if another coyote is in the zone'),
 'Giant spider':('Giant tarantula','Giant tarantulas',None,None),
 'Boar':('Angry longhorn','Angry longhorns','Horns · Medium',None),
 'Giant snake':('Giant rattlesnake','Giant rattlesnakes',None,None),
 'Cave bear':('Grizzly','Grizzlies',None,None),
 'Bandit':('Outlaw','Outlaws','Revolver · Medium','Short range. Flees at half HP unless the leader is standing'),
 'Cultist':('Firebug','Firebugs','Boot knife · Light','1/combat: burning bottle, Medium range, 1d6 + 1 (1d20 + Attack)'),
 'Town guard':('Deputy','Deputies','Revolver · Medium','Short range. Badge: +1 Defense. 1/combat for the whole group, 2 AP: a whistle, and 2 Minion deputies arrive next round'),
 'Archer':('Sharpshooter','Sharpshooters','Repeater · Medium',None),
 'Hedge mage':('Crooked conjurer','Crooked conjurers','Walking cane · Medium','1/combat: blizzard, 1d4 + Frozen to one zone (1d20 + Attack)'),
 'Mercenary':('Hired muscle','Hired muscle','Scythe · Heavy, Reach',None),
 'Assassin':('Bounty hunter','Bounty hunters','Boot knife · Light',None),
 'Knight':('Ironclad outlaw','Ironclad outlaws','Saber · Medium','Boilerplate suit: Armor −3. Counter Punch as a reaction'),
 'Skeleton':('Skeleton cowpoke','Skeleton cowpokes','Rusty saber · Medium',None),
 'Zombie':('Buried miner','Buried miners',None,None),
 'Ghoul':('Dust ghoul','Dust ghouls',None,None),
 'Ghost':('Saloon ghost','Saloon ghosts',None,'Normal weapons deal half damage; magic and lucky ones deal full. A Lucky horseshoe makes a weapon lucky for the scene (2 AP). Ending its haunting banishes it. Moves through walls'),
 'Wraith':('Phantom rider','Phantom riders',None,None),
 'Goblin':('Jackalope','Jackalopes','Antlers · Light',None),
 'Goblin shaman':('Jackalope elder','Jackalope elders','Antlers · Medium',None),
 'Orc warrior':('Wild prospector','Wild prospectors','Sledgehammer · Heavy',None),
 'Harpy':('Singing buzzard','Singing buzzards',None,None),
 'Ogre':('Giant lumberjack','Giant lumberjacks','Tree trunk · Heavy',None),
 'Troll':('Walking cactus','Walking cacti','Thorny arms · Heavy',None),
 'Minotaur':('Steam bull','Steam bulls','Iron horns · Heavy',None),
 'Bandit King':('Outlaw Queen','','Bullwhip · Medium','Traits: Summon (Minion outlaws), Relentless'),
 'Necromancer':('Crooked undertaker','','Shovel · Medium','Traits: Summon (skeleton cowpokes), Second phase'),
 'Young dragon':('Possessed locomotive','','Cowcatcher · Heavy','Traits: Lair action (boiler fire: 1d6 + Burning to a zone), Thick hide'),
 'Swamp hag':('Tar pit witch','',None,'Traits: Lair action (sticky tar: one zone is difficult terrain and Prone), Summon (prairie rats)')}
LEGEND=('High Noon', 'Revolver', 'Reliable', 'Perfect Strike')  # the Legendary weapon that the level 5 boss carries: name, weapon, Special benefit, Legendary benefit
ENC={'Road ambush':'Stagecoach ambush','Wolf pack':'Coyote pack','Crypt':'The ghost town','Goblin camp':'Jackalope burrow','Cult ritual':'Barn on fire','Spider nest':'Tarantula canyon','Sellswords':'Land grab',
 'Brute and band':'Lumber camp','Knife in the dark':'Dead or alive','The labyrinth':'Runaway steam bull','Haunted mill':'Midnight riders','Harpy roost':'Buzzard cliff'}
HEROES={'Brunna Oakhand':('Big Dolores','Ended four bar fights. Started five.'),'Nix Larkspur':('Dusty Malone',"Fastest draw in town. It's a small town."),'Mira Cinder':('Madame Zuzu','Nothing up my sleeve. Check the hat.'),
 'Tomas Vale':('Amos Bell','Swore to protect this town and its pies.'),'Gerda Cogwell':('Cricket Whitlock','It only exploded twice.'),'Silvain Reed':('Whip Calloway','Can take your hat off from across the bar.'),
 'Marn Holloway':('Doc Barrow','Heals you first. Asks questions later.'),'Wren Ashdown':('Quiet June','You heard the shot. You never heard June.'),'Hild Ravenhall':('Granny Thunder','The saw needs two people. Granny does not.'),
 'Alaric Quill':('The Great Fandango','For my next trick, please stand back.')}
# shorter words, so every class ability keeps 3 lines
ABIL_TEXT=(("+1 damage when Hidden or an ally is in the target's zone","Hidden, or an ally in the target's zone: +1 damage"),('3 AP magic attack, Medium','3 AP magic, Medium'),('get +2 on their next roll','get +2 next roll'),
      ('+2 on Technology','+2 Technology'),('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: this fight, −2 damage per hit'),('an extra Rally','extra Posse Up'),('one Fire Bolt on','one Flaming Ace on'))
COINS={'Gold':'Dollars','Silver':'Halves','Bronze':'Dimes'}
GREY='<span style="color: #50678A">'
dollars=lambda s: re.sub(r'\b(\d+) G\b',r'$\1',s)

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
    gear=sub(gear,'<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 10px">','<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap">')
    for k,v in COINS.items(): gear=sub(gear,f'gap: 4px">{k}<span',f'gap: 4px">{v}<span')
    gear=dollars(gear); gear=sub(gear,'5 Bronze each','5 Dimes each')
    i,j=gear.index('<div style="display: flex; flex-direction: column; gap: 6px">'),gear.index('<td colspan="5"')
    t=words(gear[i:j],WEAPONS); t=sub(t,'attack and damage with Reflex','uses Reflex')
    t=t.replace('white-space: nowrap; margin-left: 3px"><span class="cb">','white-space: nowrap; margin-left: 1px"><span class="cb">')
    t=t.replace(' <span style="white-space: nowrap; margin-left: 3px; font-size: 8.5px; color: #50678A">All Two-Handed</span>','')
    iron=' <span style="white-space: nowrap; margin-left: 1px"><span class="cb"></span>Branding iron</span>'
    t=sub(t,iron,''); t=sub(t,'ignores 1 armor</span></span>','ignores 1 armor</span></span>'+iron)
    t=t.replace('margin-left: 0"><span class="cb">','margin-left: 3px"><span class="cb">').replace('flex-direction: column; gap: 6px">','flex-direction: column; gap: 4px">')
    t=t.replace('class="t sk" style="font-size: 10px"','class="t sk" style="font-size: 9.6px"')
    gear=K.burst_row(gear[:i]+t+gear[j:],BURST); gear=sub(gear,'minmax(0, 1fr) 246px; gap: 10px','minmax(0, 1fr) 238px; gap: 8px')
    gear=sub(gear,'Light &amp; thrown Short · Medium Medium · Heavy Long · Crossbows ignore 1 armor','Light, Revolver &amp; Coach gun Short · other Medium Medium · Heavy Long · All Heavy: Two-Handed · Reload ignores 1 armor')
    i=gear.index('Armor</th>'); t=gear[i:]; gear=gear[:i].replace('width: 33%">','width: 39%">')
    x,y=t.split('</table>',1)
    for o,n in (('width: 20%','width: 19%'),('width: 29%','width: 25%'),('width: 18%','width: 17%')): x=sub(x,o,n)
    x=x.replace('<td>','<td style="white-space: nowrap; padding-left: 4px; padding-right: 0">'); t=x+'</table>'+y
    for k,v in ARMOR.items(): t=sub(t,f'>{k}<',f'>{v}<')
    t=sub(t,'>Held<','>Shield<')
    t=sub(t,'columns: 3; column-gap: 8px; font-size: 10px; line-height: 1.5">','display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 10px; line-height: 1.5">')
    for k,v in UTIL.items(): t=sub(t,f'</span>{k}</li>',f'</span>{v}</li>')
    gear=sub(gear,'A Backpack','A Saddlebag') if 'A Backpack' in gear else gear
    save('WestMain',paint(head+ab+mid+gear+t,False))

def challenges():
    s=read('Monsters1'); s=sub(s,'belong to the medieval pack','belong to the Wild West pack')
    i=s.rindex('<div class="mod"'); h,t=s[:i],s[i:]
    for k,v in ENC.items(): t=sub(t,f'<b>{k}</b>',f'<b>{v}</b>')
    t=words(t,K.foe_words(FOES))
    t=t.replace('gap: 6px">\n<div style="background: #E8F1FF;','gap: 4px; font-size: 9.7px">\n<div style="background: #E8F1FF;')
    t=sub(sub(t,'width: 32%">Encounter','width: 26%">Encounter'),'width: 60%">Enemies (B','width: 66%">Enemies (B')
    save('WestMonsters1',paint(h+t,False))

def bestiary():
    s=read('Monsters2')
    s=sub(s,"The medieval pack's enemies. Numbers come from each tier's template column, Threat from the table below. Other settings swap this page.",
      "The frontier's enemies. Numbers come from each tier's template column, Threat from the table below. Deputies are for towns with a crooked sheriff. Out here every tall tale is true, and some only want to be left alone.")
    for k,v in (('Beasts','Wild animals'),('Undead','Ghost town'),('Monsters','Tall tales')): s=sub(s,f'letter-spacing: .03em">{k}</td>',f'letter-spacing: .03em">{v}</td>')
    for k,(n,_,w,sp) in FOES.items():
        r=re.search(rf'<tr><th scope="row">{re.escape(k)}</th>(<td[^>]*>)(.*?)</td>(<td[^>]*>)(.*?)</td><td>(.*?)</td></tr>',s); assert r,k
        a,tier,b,ow,os_=r.groups(); kind=lambda x: x.split('·')[1].split(',')[0].strip()
        if w: assert kind(w)==kind(ow),(k,w,ow)
        s=s.replace(r.group(0),f'<tr><th scope="row">{n}</th>{a}{tier}</td>{b}{w or ow}</td><td>{sp or os_}</td></tr>')
    s=sub(s,'1d6 Silver','1d6 Halves'); s=sub(s,'<b>Standard:</b> 1d6 Gold','<b>Standard:</b> $1d6'); s=sub(s,'2d6 Gold +','$2d6 +'); s=sub(s,'5d6 Gold,','$5d6,'); s=K.legend(s,FOES,LEGEND)
    save('WestMonsters2',paint(s,True))

def hero_words():
    m={}
    for x in (ABIL,WEAPONS,CONS): m.update(x)
    for x in (WEAPONS,ARMOR,UTIL): m.update(low(x))
    m.update({k:v for k,v in ARMOR.items() if k!='Shield'}); m.update(CLASSES)
    m.update({'leather armor':'leather duster','Leather armor':'Leather duster','ration':'jerky','Warden':'Frontier Doctor','Archmage':'Master Conjurer','Charge':'Stampede'})
    for k,(n,_) in HEROES.items(): m[k]=n
    return m
def heroes():
    m=hero_words()
    for f,title,lab,txt,L in (('WestCompendium1','Starter Heroes','PICK &amp; PLAY',"Pick a hero, cut out the card and play. The numbers are already added up. Tick a box when it's used up.",{1}),
       ('WestCompendium2','Veteran Heroes','LEVEL 3 &amp; 5',"For bigger missions or late arrivals. Tick a box when it's used up, and clear the 1/combat ones after every 5 rounds. Mixed levels are fine: add up each hero's Threat and use the enemy HP that fits most heroes.",{3,5})):
        cards=[]
        for b in B:
            if b['h']['lvl'] not in L: continue
            c=C.card(b); n,tag=HEROES[b['h']['name']]
            c=words(sub(c,C.E(b['h']['tag']),'@TAG@'),m).replace('@TAG@',C.E(tag))
            c=c.replace('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: −2 damage per hit')
            cane='Walking cane</b> '+C.SM('ignores 1 armor')
            if cane in c: c=sub(c,cane,cane.replace('Walking cane','Cane'))
            cards.append(K.burst_card(re.sub(r'\b(\d+) G</b>',r'$\1</b>',c).replace('Pitchfork, Reach: as','Pitchfork: as').replace('+2 Mind, one roll','+2 Mind, 1 roll').replace('zone: 2d4 + Frozen','2d4 + Frozen'),BURST))
        save(f,paint(C.page(title,C.band(lab,txt),'\n'.join(cards)),True))

VET=('10','15')  # rounds, from the simulator: vet aid=6 bess=1
def mission():
    from compendium import READ,BIG,scene,ZB,ARR,H2,HPW,SG,band,page
    G=GREY
    s1=READ('“The saloon goes quiet when you walk in. Only the piano plays on, badly. Behind the bar, Old Pearl polishes the same glass she was polishing yesterday.”')+f'''
<p><b>Old Pearl</b> saw who took the clock. She is proud of her saloon, and nobody ever says anything nice about it. How do the heroes get the story?</p>
<ul>
<li><b>Charm her or tune the piano:</b> Social + Persuasion {G}vs 10</span>, Advantage with a tool kit (Cricket carries one)</li>
<li><b>Follow the wheel tracks on the floor:</b> Mind + Awareness {G}vs 10</span></li>
<li><b>Sneak a look in her diary:</b> Reflex + Stealth or Sleight of Hand {G}vs 15</span></li>
<li><b>Any other fun plan:</b> {G}vs 10.</span> A good time for a Hero Moment.</li>
</ul>
<p><b>Agree on one plan.</b> One hero rolls, once. Either way, they learn that the clock went into the old mine.</p>
<p><b>Success:</b> Pearl likes them. Once today, she gives a hero Advantage on a roll: a shout, a lamp, a well-thrown pie.</p>
<p><b>Fail:</b> the whole saloon hears it too, and somebody runs to tell Bess.</p>
'''
    s2=READ('“At the end of the tunnel stands the clock, on a mine cart. It strikes. BONG. Two hundred jackalopes open their eyes. Behind you, the mine gate falls shut.”')+f'''
<p>The heroes start at the clock. Each round they get 5 AP and act in any order. At the end of each round, <b>the stampede moves up one zone</b>. They don't fight. The cart rolls along for free.</p>
<p><b>To open the gate:</b> as many successes as heroes, over all rounds, from anyone in the tunnel, one zone up. 2 AP, any skill that fits, vs 10: lift it (Force), fix the winch (Technology), calm the first jackalopes (Survival), direct the crew (Leadership), find the lever (Awareness). Once it opens, everyone is out. Still shut after round 3? The stampede goes through it, with you on top.</p>
<p style="display: flex; align-items: center; gap: 7px"><b style="white-space: nowrap">Clock parts</b><span style="display: inline-flex; gap: 4px">{BIG*5}</span><span>A fail costs one. Roll 1d4:</span></p>
<p><b>1</b> the big hand falls off · <b>2</b> the cuckoo resigns · <b>3</b> the bell rolls away, loudly · <b>4</b> a jackalope now wears a gear as a hat</p>
<p style="color: #50678A"><b>Example turn:</b> Cricket changes zones (2 AP) and fixes the winch (2 AP). A roll of 3 + 4 = 7 vs 10: a fail. There goes the big hand.</p>'''
    s3=READ('“The clock is back, and it says one minute to noon. Bess Blackhat stands in the middle of Main Street, hand over her revolver. The street is empty, except for you. Sheriff Tuck is behind you. He is holding your sleeve.”')+f'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.12fr); gap: 14px">
<div style="display: flex; flex-direction: column; gap: 5px">
<div style="display: flex; gap: 4px">{ZB("Porch","heroes (cover)",True,1.6)}{ARR}{ZB("Main Street","Bess, Buck, rowdies",False,1.6)}{ARR}{ZB("Rooftop","shooter",False,.8)}</div>
<p><b>Surprise:</b> if nobody told Bess, the party can sneak up. Everyone rolls Reflex + Stealth vs 10; if at least half succeed, her gang skips its first turn.</p>
<p><b>The clock is a weapon:</b> throw a part (2 AP, Short range), Reflex + Ranged Attack vs 10: 1d4 damage or Prone.</p>
<p><b>How they fight:</b> all attack the closest hero (roll if there are several), but Bess prefers whoever hurt her last, each rowdy takes a different hero, and the shooter picks one that nobody is fighting. Spare AP pays for Aim: +1 crit range each.</p>
<p><b>Bess wants a sorry, not a funeral.</b> Rowdies on their own give up. The last one gives up at half HP. If asked why, even at 0 HP, Bess tells them. Make Tuck say sorry (4 AP), Social + Persuasion vs 10: the fight is over. Both plans cost a clock part: Tuck trips over it.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<table class="t lv sk" style="font-size: 9.6px; white-space: nowrap">
<thead><tr><th scope="col" style="width: 13%">Heroes</th><th scope="col" style="width: 39%">Easy · first time</th><th scope="col" style="width: 48%">Normal</th></tr></thead>
<tbody>
<tr><th scope="row">3</th><td>Bess, Shooter</td><td>Bess, Buck, Shooter</td></tr>
<tr><th scope="row">4</th><td>Bess, Shooter, 2 Rowdies</td><td>Bess, Buck, Shooter, 3 Rowdies</td></tr>
<tr><th scope="row">5</th><td>Bess, Shooter, 4 Rowdies</td><td>Bess, Buck, Shooter, 6 Rowdies</td></tr>
</tbody>
</table>
<table class="t lv sk">
<thead><tr><th scope="col" style="width: 15%">Enemy</th><th scope="col" style="width: 7%">HP</th><th scope="col" style="width: 8%">Def</th><th scope="col" style="width: 8%">Atk</th><th scope="col" style="width: 9%">Dmg</th><th scope="col" style="width: 7%">AP</th><th scope="col" style="width: 46%">Weapon and special</th></tr></thead>
<tbody>
<tr><th scope="row">Bess</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Revolver, 3 AP, Short range, Aim 2. Below half HP: +1d4</td></tr>
<tr><th scope="row">Buck</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Sledgehammer, 3 AP, Aim 1. Below half HP: +1d4</td></tr>
<tr><th scope="row">Shooter</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Rifle, 3 AP, Medium range, Aim 2. 1/combat: Aim for free</td></tr>
<tr><th scope="row">Rowdy</th><td>6</td><td>10</td><td>+2</td><td>1d4</td><td>3</td><td>Knife, 2 AP, Aim 1. Moves without causing reactions (or Reach)</td></tr>
</tbody>
</table>
</div>
</div>
<div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 10px; border-top: 1px solid #C9D6EA; padding-top: 5px"><b>HP now</b>{HPW("Bess",20)}{HPW("Buck",20)}{HPW("Shooter",20)}{HPW("Rowdies",6,6,25)}</div>'''
    end='''<section style="display: flex; flex-direction: column; gap: 5px">
'''+H2('How did it go?','Count The Clock Parts')+'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 5px 16px; align-items: start">
<table class="t lv sk">
<tbody>
<tr><th scope="row" style="width: 22%">5 parts</th><td>Pearl gives each hero a pie: it works like a Clean Bandage.</td></tr>
<tr><th scope="row">3 or 4</th><td>The clock runs again. Backwards, but it runs.</td></tr>
<tr><th scope="row">1 or 2</th><td>It is now always ten past four. The town likes it: that's pie time.</td></tr>
<tr><th scope="row">0, or trampled</th><td>Somebody has to shout the hours. Social + Performance vs 10 convinces everyone it was all part of the show.</td></tr>
</tbody>
</table>
<div style="background: #01132D; color: #ffffff; padding: 6px 9px; border-radius: 3px; display: flex; flex-direction: column; gap: 3px">
<p style="'''+SG+'''; font-weight: 700; font-size: 11px; text-transform: uppercase; letter-spacing: .03em; color: #FFB020">Reward</p>
<p>$50 for each hero if the clock is back in town.</p>
<p>If Tuck says sorry, Bess and her horse owe the heroes a favor.</p>
</div>
<p style="grid-column: 1 / -1; background: #E8F1FF; border-radius: 3px; padding: 5px 10px"><b>With Veteran Heroes:</b> roll vs 15 instead of 10, and use the enemy HP for their level. Bess is an Ironclad outlaw (Bestiary), with two Wild prospectors and a Sharpshooter at her side: about @R3@ rounds for the three level 3 heroes, @R5@ for the two level 5 heroes.</p>
</div>
</section>'''
    end=end.replace('@R3@',VET[0]).replace('@R5@',VET[1])
    head=band('GM ONLY','Level 1 · 3–5 heroes · three short scenes, one for each mode. Give every player a Starter Hero, keep How To Play on the table, and read the blue boxes aloud.')
    story='<section style="display: flex; flex-direction: column; gap: 5px">\n'+H2('The noon that never came','Find The Clock, Stop The Duel, Or Make It Look Like Part Of The Show')+READ('“At noon, the outlaw Bess Blackhat will duel Sheriff Tuck. But somebody stole the town clock, so it has been almost noon since Tuesday. Nobody dares to have lunch. The mayor is hungry, and she pays each of you 50 Dollars to bring the clock back.”')+'\n<p><b>What\'s really going on:</b> Sheriff Tuck hid the clock himself. He can\'t shoot, and without a clock there is no noon. Bess doesn\'t even want a duel. Tuck arrested her horse for bad parking, and she wants him to say sorry.</p>'
    zones='<div style="display: flex; gap: 5px">'+ZB('Saloon','scene 1',True)+ARR+ZB('Clock','stampede: round 1')+ARR+ZB('Tunnel','stampede: round 2')+ARR+ZB('Mine gate','round 3, then trampled!')+'</div>\n</section>'
    two='<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px">'+scene(1,'The saloon','Role Play',s1)+scene(2,'The old mine','Dungeon Crawling',s2)+'</div>'
    save('WestCompendium3',paint(page('First Mission',head,'\n'.join([story+zones,two,scene(3,'Main Street','Combat',s3),end])),True))

def playtest():
    s=C.playtest()
    for a,b in (('Three Starter Heroes vs An Orc Warrior And An Archer','Three Starter Heroes vs A Wild Prospector And A Sharpshooter'),('"font-weight: 700">Road<','"font-weight: 700">Porch<'),('"font-weight: 700">Bridge<','"font-weight: 700">Street<'),('"font-weight: 700">Far bank<','"font-weight: 700">Rooftop<'),
      ('casts Fire Bolt at the archer','throws a Flaming Ace at the sharpshooter'),('Disadvantage with its bow next turn','Disadvantage with the rifle next turn'),('Changes zones to the road','Changes zones to the porch'),
      ('The axe hits a road sign','The sledgehammer hits a rain barrel'),('minus 2 for chain mail','minus 2 for the iron vest'),('swings her sword','swings her saber'),('Cake tiers left','Clock parts left'),('Potions and First Aid used','Healing items and First Aid used')): s=sub(s,a,b)
    s=words(s,{'Mira':'Zuzu','Nix':'Dusty','Brunna':'Dolores','Tomas':'Amos','Gerda':'Cricket','Orc':'Prospector','orc':'prospector','Archer':'Sharpshooter','archer':'sharpshooter','Shield Wall':'Stand Behind Me'})
    save('WestCompendium4',paint(s,True))
def data():
    K.write_data('wild-west',ABIL_TEXT,lambda r:r,{'Gold':('Dollars','$'),'Silver':('Halves','H'),'Bronze':('Dimes','D')},lambda t:re.sub(r'(\d+d6) Gold',r'$\1',t).replace('Silver','Halves'),X=sys.modules[__name__])
if __name__=='__main__':
    your_hero(); challenges(); bestiary(); heroes(); mission(); playtest(); data(); print('Seven Wild West pages and data/settings/wild-west.json written')
