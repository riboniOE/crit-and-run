"""Writes the seven Nightmare (Victorian London) pages, made from the Medieval pages in design/, and data/settings/nightmare.json.
Every number is copied from Medieval, except the Sawed-off, which has Burst (see BURST_GUN in cyberpunk.py), and the Sanity rule, which only this setting has.
The script stops if a Medieval text it needs to replace is no longer there. It overwrites changes made by hand in those pages.
Keep out: children, the 1980s, gore, real victims, real religions, patients as monsters, and names from games or movies we would have to pay for.
Usage: python3 tools/nightmare.py"""
import json,re,sys
import compendium as C
import cyberpunk as K
from cyberpunk import sub,words,low,paint,read
from heroes import B
NAME='Nightmare'
DRAFT=False  # True writes DRAFT in place of the version
K.NAME=NAME; K.M,K.MP='#C9BFA8','#F5F1E8'
if DRAFT: K.LABEL='DRAFT'
CLASSES={'Warrior':'Survivor','Rogue':'Cat Burglar','Mystic':'Occultist','Leader':'Detective','Specialist':'Professor'}
ABIL={'Shield Wall':'Nobody Gets Left','Brutal Strike':'Slam the Door','Counter Attack':'Fight Back','Unstoppable Charge':'Through the Wall','Last Stand':'Still Breathing',
 'Backstab':'Behind You','Shadow Step':'Silent Steps','Quick Hands':'Quick Fingers','Evasion':'Just a Shadow','Master Assassin':'Lights Out',
 'Fire Bolt':'Words That Burn','Telepathy':'Voices in Your Head','Healing Wave':'Kind Spirit','Arcane Shield':'Salt Circle','Elemental Storm':'The Last Page',
 'Rally':"Don't Split Up",'Inspire':'Wake Up','Tactical Command':'Run for It','Motivation':'Only the Wind','Battlefield':'Move, Move',
 'Field Expert':'I Read About This','Quick Fix':'Quick Fix','Deploy Gadget':'Strange Device','Exploit Weakness':'Silver Bullet','Master Plan':'It Was a Trap'}
WEAPONS={'Dagger':'Letter opener','Club':'Candlestick','Handaxe':'Cleaver','Shortsword':'Big knife','Sword':'Saber','Axe':'Fire axe','Spear':'Pitchfork','Staff':'Shovel','Mace':'Fire poker',
 'Rapier':'Sword cane','Flail':'Crowbar','Greataxe':"Ship's anchor",'Greatsword':'Museum sword','Halberd':'Whaling lance','Throwing knives':'Silver knives','Sling':'Slingshot','Hand crossbow':'Pocket pistol',
 'Bolas':'Curtain rope','Bow':'Hunting rifle','Javelin':'Revolver','Crossbow':'Army rifle','Throwing axe':'Sawed-off','Longbow':'Elephant gun','Heavy crossbow':'Harpoon gun'}
BURST='Sawed-off'  # the one gun with Burst
ARMOR={'Leather':'Overcoat','Chain mail':'Padded vest','Plate':'Diving suit','Shield':'Silver tray'}
UTIL={'Alchemy kit':'Chemistry set','Backpack':'Suitcase','Grapnel':'Grapnel',"Healer's kit":'First aid kit','Holy symbol':'Silver charm','Lantern':'Police lantern','Lockpicks':'Lockpicks','Ration (Day)':'Sandwich (Day)','Rope':'Rope',
 'Spellbook':'Forbidden book','Spyglass':'Binoculars','Tinderbox':'Matches','Tool kit':'Tool kit','Torch':'Candle','Waterskin':'Flask'}
CONS={'Minor Potion':'Warm Milk','Healing Potion':'Nerve Tonic','Greater Potion':"Doctor's Secret Syrup",'Hot Broth':'Hot Cocoa','Smelling Salts':'Smelling Salts','Antidote':'Charcoal Pills','Burn Salve':'Cold Cream','Bull Tonic':'Beef Tea',
 "Cat's Draught":'Black Coffee','Focus Tonic':'Strong Tea','Courage Drink':'Ginger Beer','Stimulant':'Electric Tonic','Blessed Charm':'Lucky Clover','Lockbreaker':'Stolen Key','Repair Kit':'Spare Gears','Poison Vial':'Rat Poison',
 'Fire Bomb':'Lamp Oil Bomb','Ice Bomb':'Bottled Cold Spot','Flash Bomb':'Camera Flash','Smoke Bomb':'Bottled Fog'}
# enemy: (new name, plural, weapon, special). None keeps the Medieval text
FOES={'Giant rat':('Cellar rat','Cellar rats',None,None),
 'Giant bat':('Raven','Ravens','Beak · Light','Flies over difficult terrain. In darkness, Hidden until it attacks'),
 'Wolf':('Fog hound','Fog hounds',None,'Pack: a hit knocks the target prone if another hound is in the zone'),
 'Giant spider':('Cellar spider','Cellar spiders',None,None),
 'Boar':('Black goat','Black goats','Horns · Medium',None),
 'Giant snake':('Tentacle','Tentacles','Slap · Light',None),
 'Cave bear':('Runaway orangutan','Runaway orangutans','Fists · Heavy',None),
 'Bandit':('Grave robber','Grave robbers','Shovel · Medium',None),
 'Cultist':('Cult singer','Cult singers','Candlestick · Light','1/combat: a burning high note, 1d6 + 1 (1d20 + Attack)'),
 'Town guard':('Night watchman','Night watchmen','Long hook · Medium, Reach','Thick cloak: +1 Defense. 1/combat for the whole group, 2 AP: a whistle, and 2 Minion watchmen arrive next round'),
 'Archer':('Cult lookout','Cult lookouts','Rifle · Medium',None),
 'Hedge mage':('Fake medium','Fake mediums','Cane · Medium','1/combat: real cold, 1d4 + Frozen to one zone (1d20 + Attack)'),
 'Mercenary':('Sinister butler','Sinister butlers','Curtain pole · Heavy, Reach','Perfect service: allies in its zone get +1 Defense'),
 'Assassin':('Masked guest','Masked guests','Letter opener · Light','Not on the list. Starts Hidden. Its first hit each combat crits'),
 'Knight':('Empty armor','Empty armors',None,'Nobody inside: Armor −3. Fight Back as a reaction'),
 'Skeleton':('Porcelain doll','Porcelain dolls','Big scissors · Medium',None),
 'Zombie':('Drowned sailor','Drowned sailors',None,None),
 'Ghoul':('Mummy','Mummies','Bandages · Light',None),
 'Ghost':('Weeping bride','Weeping brides',None,'Normal weapons deal half damage; magic and silver deal full. A Silver charm readies a weapon for the scene (2 AP). Ending her haunting frees her. Moves through walls'),
 'Wraith':('Vampire','Vampires','Bite · Medium',None),
 'Goblin':('Fishling','Fishlings','Teeth · Light',None),
 'Goblin shaman':('Fish priest','Fish priests','Hook · Medium',None),
 'Orc warrior':('Fish brute','Fish brutes','Anchor · Heavy',None),
 'Harpy':('Banshee','Banshees','Nails · Light','Flies over difficult terrain. 1/combat, scream: one hero is Stunned unless they beat 15 with Social + Insight'),
 'Ogre':('Stitched giant','Stitched giants','Fists · Heavy',None),
 'Troll':('Crawling ooze','Crawling oozes','Splash · Heavy',None),
 'Minotaur':('Werewolf','Werewolves','Claws · Heavy',None),
 'Bandit King':('Jack the Ripper','','Long knife · Medium','An empty coat that rips holes in the night. Traits: Summon (porcelain dolls, through a hole), Relentless'),
 'Necromancer':('Dr. Jekyll','','Cane · Medium','Traits: Summon (porcelain dolls), Second phase (one sip, and he is Mr. Hyde)'),
 'Young dragon':('The Great One','','Tentacles · Heavy','Traits: Lair action (the river boils: 1d6 + Burning to a zone), Thick hide. At 0 HP it goes back to sleep'),
 'Swamp hag':('Witch in the Walls','',None,'Traits: Lair action (grabbing floorboards: one zone is difficult terrain and Prone), Summon (cellar rats)')}
# Horror: the first one in a scene costs every hero 1 Sanity. The same list is in horror() in simulator/fight_sim.cpp
HORROR={'Giant snake','Assassin','Knight','Skeleton','Zombie','Ghoul','Ghost','Wraith','Goblin','Goblin shaman','Orc warrior','Harpy','Ogre','Troll','Minotaur','Bandit King','Necromancer','Young dragon','Swamp hag'}
SANITY=('Every hero starts a mission with 5. Lose 1 when the first Horror (H) of a scene shows up, and each time an ally drops to 0 HP. Once per mission, the GM can take 1 from everyone for a good scare. '
 'A short rest gives 1 back. At 0 you flee the scene, but the last hero there never does. A friend can bring you back with 1 Sanity (2 AP, Social + Persuasion vs 10).')
LEGEND=('Lullaby', 'Sword cane', 'Accurate', 'Mythic Critical')  # the Legendary weapon that the level 5 boss carries: name, weapon, Special benefit, Legendary benefit
ENC={'Road ambush':'Fresh graves','Wolf pack':'Hounds in the fog','Crypt':'Museum night','Goblin camp':'Low tide','Cult ritual':'Choir practice','Spider nest':'Under the stairs','Sellswords':'Dinner is served',
 'Brute and band':'The fish market','Knife in the dark':'Masked ball','The labyrinth':'Full moon','Haunted mill':'The doll shop','Harpy roost':'Rooftop wails'}
HEROES={'Brunna Oakhand':('Nora Grimshaw','Last one out of three haunted houses.'),'Nix Larkspur':('Felix Nightly','The door was open. The safe was shy.'),'Mira Cinder':('Ivy Thorne','Read the last page first. Regrets it.'),
 'Tomas Vale':('Barnaby Crane',"It's only the wind. It's always the wind."),'Gerda Cogwell':('Edith Moth',"I have a theory. You won't like it."),'Silvain Reed':('Vesper Lane',"It's only a cane. Until it isn't."),
 'Marn Holloway':('Hattie Graves','Night shift. You get used to it.'),'Wren Ashdown':('Silas Fenn',"Missed once. Never again."),'Hild Ravenhall':('Mabel Stone','The sword is on loan. Forever.'),
 'Alaric Quill':('Osric Hale','I can stop reading whenever I want.')}
GREY='<span style="color: #50678A">'
COINS={'Gold':'Pounds','Silver':'10 bob','Bronze':'Florins'}
pounds=lambda s: re.sub(r'\b(\d+) G\b',r'£\1',s)
# shorter words, so every class ability keeps 3 lines
ABIL_TEXT=(("+1 damage when Hidden or an ally is in the target's zone","Hidden or ally in target's zone: +1 damage"),('3 AP magic attack, Medium range','3 AP magic, Medium'),('get +2 on their next roll','get +2 next roll'),
      ('+2 on Technology','+2 Technology'),('2 AP, 1/combat: −2 damage per hit this combat','2 AP, 1/combat: this fight, −2 damage per hit'),('an extra Rally that gives Advantage',"extra Don't Split Up with Advantage"),('one Fire Bolt on all foes','Words That Burn, all foes'),('reveal a plan, gain a major advantage','a plan gives a major advantage'))
def save(f,s): # like the one in cyberpunk.py, but silver is a thing here, not a coin
    t=re.sub(r'<script.*?</script>|<style>.*?</style>','',s,flags=re.S); t=re.sub('Silver (tray|charm|knives|Bullet)','',t)
    left=sorted(set(re.findall(r"\b(?:Medieval|medieval|[Gg]oblins?|[Oo]rcs?|[Pp]otions?|[Ss]pells?|[Bb]ows?|[Cc]rossbows?|[Dd]aggers?|[Bb]andits?|Grosh|[Cc]ake|Gold|Silver|Bronze|\d+ G|"+'|'.join(n.split()[0] for n in HEROES)+r")\b",t)))
    assert not left,f'{f}: still Medieval: {left}'
    open(f'{K.D}/{f}.dc.html','w',encoding='utf-8').write(s)

SBOX='<span style="display: inline-block; width: 11px; height: 11px; border: 1.5px solid #01132D; border-radius: 3px; background: #ffffff"></span>'
SAN=f'''<div style="background: {K.MP}; border-radius: 3px; padding: 1px 6px; display: flex; align-items: center; gap: 6px; font-size: 9.6px; white-space: nowrap"><span style="{C.SG}; font-weight: 700; font-size: 11px">SANITY</span><span style="display: inline-flex; gap: 3px">{SBOX*5}</span><span>Lose 1: the first Horror of a scene, or an ally drops. Short rest: +1. At 0 you flee; a friend brings you back (2 AP, Persuasion vs 10)</span></div>
'''

def your_hero():
    s=read('Main'); a=s.index('<div class="mod"'); b=s.index('</table>',a); g=s.rindex('<div class="mod"')
    head,ab,mid,gear=s[:a],s[a:b],s[b:g],s[g:]
    for k,v in CLASSES.items(): ab=sub(ab,f'text-align: center">{k}<br>',f'text-align: center">{v}<br>')
    for k,v in ABIL.items(): ab=sub(ab,f'<b>{k}.</b>',f'<b>{v}.</b>')
    for x,y in ABIL_TEXT: ab=sub(ab,x,y)
    assert mid.startswith('</table>\n'); mid='</table>\n'+SAN+mid[9:]  # inside the module's frame, below the class abilities
    # consumables, in alphabetical order again
    i,j=gear.index('<li>'),gear.index('</ul>'); li=gear[i:j].strip().split('\n'); assert len(li)==20
    name=lambda x: re.search(r'<b>(.*?)\.</b>',x).group(1)
    new=sorted((x.replace(f'<b>{name(x)}.</b>',f'<b>{CONS[name(x)]}.</b>') for x in li),key=name); gear=gear[:i]+'\n'.join(new)+'\n'+gear[j:]
    gear=sub(gear,'<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 10px">','<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9.6px">')
    for k,v in COINS.items(): gear=sub(gear,f'gap: 4px">{k}<span',f'gap: 4px">{v}<span')
    gear=pounds(gear); gear=sub(gear,'5 Bronze each','5 florins each')
    i,j=gear.index('<div style="display: flex; flex-direction: column; gap: 6px">'),gear.index('<td colspan="5"')
    t=words(gear[i:j],WEAPONS); t=sub(t,'attack and damage with Reflex','uses Reflex')
    t=t.replace('white-space: nowrap; margin-left: 3px"><span class="cb">','white-space: nowrap; margin-left: 1px"><span class="cb">')
    t=t.replace(' <span style="white-space: nowrap; margin-left: 3px; font-size: 8.5px; color: #50678A">All Two-Handed</span>','')
    pan=' <span style="white-space: nowrap; margin-left: 1px"><span class="cb"></span>Fire poker</span>'
    t=sub(t,pan,''); t=sub(t,' <span style="font-size: 8.5px; color: #50678A">ignores 1 armor</span></span>','</span>'+pan)
    t=t.replace('margin-left: 0"><span class="cb">','margin-left: 3px"><span class="cb">').replace('flex-direction: column; gap: 6px">','flex-direction: column; gap: 4px">')
    t=t.replace('class="t sk" style="font-size: 10px"','class="t sk" style="font-size: 9.6px"')
    gear=K.burst_row(gear[:i]+t+gear[j:],BURST); gear=sub(gear,'minmax(0, 1fr) 246px; gap: 10px','minmax(0, 1fr) 238px; gap: 8px')
    gear=sub(gear,'Light &amp; thrown Short · Medium Medium · Heavy Long · Crossbows ignore 1 armor','Light, Revolver &amp; Sawed-off Short · other Medium Medium · Heavy Long · All Heavy: Two-Handed · Crowbar &amp; Reload guns ignore 1 armor')
    i=gear.index('Armor</th>'); t=gear[i:]; gear=gear[:i].replace('width: 33%">','width: 39%">')
    x,y=t.split('</table>',1)
    for o,n in (('width: 20%','width: 19%'),('width: 29%','width: 25%'),('width: 18%','width: 17%')): x=sub(x,o,n)
    x=x.replace('<td>','<td style="white-space: nowrap; padding-left: 4px; padding-right: 0">'); t=x+'</table>'+y
    for k,v in ARMOR.items(): t=sub(t,f'>{k}<',f'>{v}<')
    t=sub(t,'>Held<','>Shield<')
    t=sub(t,'columns: 3; column-gap: 8px; font-size: 10px; line-height: 1.5">','display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9.2px; line-height: 1.63">')
    for k,v in UTIL.items(): t=sub(t,f'</span>{k}</li>',f'</span>{v}</li>')
    t=sub(t,'</span>Grapnel</li>','@@'); t=sub(t,'</span>Sandwich (Day)</li>','</span>Grapnel</li>'); t=sub(t,'@@','</span>Sandwich (Day)</li>') # the two longest names share a column
    gear=sub(gear,'A Backpack','A Suitcase') if 'A Backpack' in gear else gear
    ab=sub(ab,'class="t sk lv" style="','class="t sk lv" style="line-height: 1.24; ')
    save('NightMain',paint(head+ab+mid+gear+t,False))

def challenges():
    s=read('Monsters1'); s=sub(s,'belong to the medieval pack','belong to the Nightmare pack')
    i=s.rindex('<div class="mod"'); h,t=s[:i],s[i:]
    for k,v in ENC.items(): t=sub(t,f'<b>{k}</b>',f'<b>{v}</b>')
    t=words(t,K.foe_words(FOES))
    t=t.replace('gap: 6px">\n<div style="background: #E8F1FF;','gap: 4px; font-size: 9.7px">\n<div style="background: #E8F1FF;')
    t=sub(sub(t,'width: 32%">Encounter','width: 24%">Encounter'),'width: 60%">Enemies (B','width: 68%">Enemies (B')
    t=t.replace('<table class="t','<table style="font-size: 9.8px" class="t',1)
    save('NightMonsters1',paint(h+t,False))

H=f' <span style="{C.SG}; font-weight: 700; font-size: 8px; line-height: 1; color: #ffffff; background: #01132D; border-radius: 3px; padding: 0 3px">H</span>'  # marks a Horror
def bestiary():
    s=read('Monsters2')
    s=sub(s,"The medieval pack's enemies. Numbers come from each tier's template column, Threat from the table below. Other settings swap this page.",
      "What hides in the fog. Numbers come from each tier's template column, Threat from the table below. <b>Creepy first, funny second, never gory.</b> Beaten people run away. Beaten nightmares fade like a bad dream.")
    for k,v in (('Beasts','Things that crawl'),('Undead','The restless'),('Monsters','Things from below')): s=sub(s,f'letter-spacing: .03em">{k}</td>',f'letter-spacing: .03em">{v}</td>')
    s=sub(sub(sub(s,'width: 15%">Enemy','width: 17%">Enemy'),'width: 13%">Tier','width: 12%">Tier'),'width: 20%">Weapon','width: 19%">Weapon')
    for k,(n,_,w,sp) in FOES.items():
        r=re.search(rf'<tr><th scope="row">{re.escape(k)}</th>(<td[^>]*>)(.*?)</td>(<td[^>]*>)(.*?)</td><td>(.*?)</td></tr>',s); assert r,k
        a,tier,b,ow,os_=r.groups(); kind=lambda x: x.split('·')[1].split(',')[0].strip()
        if w: assert kind(w)==kind(ow),(k,w,ow)
        s=s.replace(r.group(0),f'<tr><th scope="row">{n}{H if k in HORROR else ""}</th>{a}{tier}</td>{b}{w or ow}</td><td>{sp or os_}</td></tr>')
    s=sub(s,'1d6 Silver','1d6 × 10 bob'); s=sub(s,'<b>Standard:</b> 1d6 Gold','<b>Standard:</b> £1d6'); s=sub(s,'2d6 Gold +','£2d6 +'); s=sub(s,'5d6 Gold,','£5d6,'); s=K.legend(s,FOES,LEGEND)
    s=sub(s,'</table>\n</section>',f'</table>\n<p style="margin-top: 5px"><b>Sanity:</b> {SANITY[0].lower()+SANITY[1:]}</p>\n</section>')
    s=sub(s,'padding-top:1.8px;padding-bottom:1.7px','padding-top:.7px;padding-bottom:.7px')
    save('NightMonsters2',paint(s,True))

def hero_words():
    m={}
    for x in (ABIL,WEAPONS,CONS): m.update(x)
    for x in (WEAPONS,ARMOR,UTIL): m.update(low(x))
    m.update({k:v for k,v in ARMOR.items() if k!='Shield'}); m.update(CLASSES)
    m.update({'leather armor':'overcoat','Leather armor':'Overcoat','ration':'sandwich','Warden':'Night Nurse','Archmage':'Master Occultist','Hunter':'Monster Hunter','Charge':'Through the Wall','Knives':'Knives','knife':'knife'})
    for k,(n,_) in HEROES.items(): m[k]=n
    return m
CARD_SAN=f'<span style="margin-left: auto; display: inline-flex; align-items: center; gap: 4px"><span style="{C.SG}; font-weight: 700; font-size: 10px; color: {K.M}">SANITY</span><span style="display: inline-flex; gap: 3px">{SBOX*5}</span></span>'
def heroes():
    m=hero_words()
    for f,title,lab,txt,L in (('NightCompendium1','Starter Heroes','PICK &amp; PLAY',"Pick a hero, cut out the card and play. The numbers are already added up. Tick a box when it's used up. Tick Sanity from the left when something scares you.",{1}),
       ('NightCompendium2','Veteran Heroes','LEVEL 3 &amp; 5',"For bigger missions or late arrivals. Tick a box when it's used up, and clear the 1/combat ones after every 5 rounds. Mixed levels are fine: add up each hero's Threat and use the enemy HP that fits most heroes.",{3,5})):
        cards=[]
        for b in B:
            if b['h']['lvl'] not in L: continue
            c=C.card(b); n,tag=HEROES[b['h']['name']]
            c=words(sub(c,C.E(b['h']['tag']),'@TAG@'),m).replace('@TAG@',C.E(tag))
            tagline='<span style="margin-left: auto; font-size: 10px; color: #C9D6EA; text-align: right">'
            c=sub(c,tagline,CARD_SAN+tagline.replace('margin-left: auto','min-width: 180px'))
            c=c.replace('zone: 2d4 + Frozen','2d4 + Frozen').replace('or Fight Back a miss','or Fight Back on a miss')
            cards.append(K.burst_card(re.sub(r'\b(\d+) G</b>',r'£\1</b>',c),BURST))
        save(f,paint(C.page(title,C.band(lab,txt),'\n'.join(cards)),True))

VET=('9','14')  # rounds, from the simulator: vet aid=6
def mission():
    from compendium import READ,BIG,scene,ZB,ARR,H2,HPW,SG,band,page
    G=GREY
    s1=READ('“Everybody in Marrow Street is asleep and walking, in nightshirts, toward the river. One very small, very angry old lady looks out. ‘WHAT?’ She takes out one earplug. ‘What?’”')+f'''
<p><b>Mrs. Pennywhistle</b> lives next door and sleeps with earplugs. She has the key to number 13. How do the heroes get it?</p>
<ul>
<li><b>Be kind or fix her clock:</b> Social + Persuasion {G}vs 10</span>, Advantage with a tool kit (Edith carries one)</li>
<li><b>Find the spare key:</b> Mind + Awareness {G}vs 10</span></li>
<li><b>Borrow it unseen:</b> Reflex + Stealth or Sleight of Hand {G}vs 15</span></li>
<li><b>Any other fun plan:</b> {G}vs 10.</span> A good time for a Hero Moment.</li>
</ul>
<p><b>Agree on one plan.</b> One hero rolls, once. They always get the key.</p>
<p><b>Success:</b> she lends them earplugs. Once today, they give Advantage on a roll.</p>
<p><b>Fail:</b> she slams the door. The cellar hears it.</p>
'''
    s2=READ('“The front door closes behind you, politely. The hall has five doors. You blink. Six. Under the floor, slow and very big, something goes: thump. Thump.”')+f'''
<p><b>The heartbeat</b> is this mission's scare: every hero loses 1 Sanity. They start in the hall. Each round they get 5 AP and act in any order. When a round ends, <b>the dark moves up one zone</b>.</p>
<p><b>To find the cellar:</b> as many successes as heroes, over all rounds, from anyone in the moving rooms, one zone up. 2 AP, any skill that fits, vs 10: follow the heartbeat (Awareness), hold a door in place (Force), ask a portrait (Persuasion), read the wallpaper (Knowledge). Then everyone is there. Still lost after round 3? You fall in.</p>
<p style="display: flex; align-items: center; gap: 7px"><b>Candles</b><span style="display: inline-flex; gap: 4px">{BIG*5}</span><span>Every failed roll costs one. Roll 1d4:</span></p>
<p><b>1</b> the wind, indoors · <b>2</b> a portrait sneezes · <b>3</b> you lit the wrong end · <b>4</b> a small cold hand says “thank you”</p>
<p style="color: #50678A"><b>Example turn:</b> Edith changes zones (2 AP) and reads the wallpaper (2 AP). 3 + 2 = 5 vs 10: a fail. The portrait sneezes.</p>'''
    s3=READ('“A cellar as big as a church. Hooded singers stand around a pool of black water. They are terrible. The Maestro turns, still waving the stick. ‘Please! Not now! We are the only thing keeping it ASLEEP!’ In the water, something huge rolls over.”')+f'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.12fr); gap: 14px">
<div style="display: flex; flex-direction: column; gap: 5px">
<div style="display: flex; gap: 4px">{ZB("Stairs","heroes (cover)",True,1.6)}{ARR}{ZB("Black water","cult, brute, fishlings",False,1.6)}{ARR}{ZB("Organ","lookout",False,.8)}</div>
<p><b>Surprise:</b> if no door was slammed, everyone rolls Reflex + Stealth vs 10. If half succeed, the cult skips its first turn. <b>Horrors:</b> the brute and the fishlings.</p>
<p><b>Candles are a weapon:</b> throw one (2 AP, Short range), Reflex + Ranged Attack vs 10: 1d4 damage or Prone.</p>
<p><b>How they fight:</b> all attack the closest hero (roll if there are several), but the Maestro prefers whoever hurt them last, each fishling takes a different hero, and the lookout shoots one that nobody is fighting. Spare AP pays for Aim: +1 crit range each.</p>
<p><b>They want quiet, not a fight.</b> Fishlings on their own give up. The last enemy gives up at half HP. Light a candle and sing the lullaby in tune (4 AP), Social + Performance vs 10: the cult weeps, the fight is over. Both plans cost a candle.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<table class="t lv sk" style="font-size: 9.2px; white-space: nowrap">
<thead><tr><th scope="col" style="width: 13%">Heroes</th><th scope="col" style="width: 39%">Easy · first time</th><th scope="col" style="width: 48%">Normal</th></tr></thead>
<tbody>
<tr><th scope="row">3</th><td>Maestro, Lookout</td><td>Maestro, Brute, Lookout</td></tr>
<tr><th scope="row">4</th><td>Maestro, Lookout, 2 Fishlings</td><td>Maestro, Brute, Lookout, 3 Fishlings</td></tr>
<tr><th scope="row">5</th><td>Maestro, Lookout, 4 Fishlings</td><td>Maestro, Brute, Lookout, 6 Fishlings</td></tr>
</tbody>
</table>
<table class="t lv sk" style="font-size: 9.6px">
<thead><tr><th scope="col" style="width: 15%">Enemy</th><th scope="col" style="width: 7%">HP</th><th scope="col" style="width: 8%">Def</th><th scope="col" style="width: 8%">Atk</th><th scope="col" style="width: 9%">Dmg</th><th scope="col" style="width: 7%">AP</th><th scope="col" style="width: 46%">Weapon and special</th></tr></thead>
<tbody>
<tr><th scope="row">Maestro</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Music stand, 3 AP, Aim 1. Below half HP: +1d4 damage</td></tr>
<tr><th scope="row">Fish brute</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Anchor, 3 AP, Aim 1. Below half HP: +1d4 damage</td></tr>
<tr><th scope="row">Lookout</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Rifle, 3 AP, Medium range, Aim 2. 1/combat: Aim for free</td></tr>
<tr><th scope="row">Fishling</th><td>6</td><td>10</td><td>+2</td><td>1d4</td><td>3</td><td>Teeth, 2 AP, Aim 1. Moves without causing reactions (or Reach)</td></tr>
</tbody>
</table>
<p><b>Fight won?</b> The singing stops, and one enormous eye opens. Everybody at the table hums the lullaby together, now. No roll. It closes.</p>
</div>
</div>
<div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 10px; border-top: 1px solid #C9D6EA; padding-top: 5px"><b>HP now</b>{HPW("Maestro",20)}{HPW("Brute",20)}{HPW("Lookout",20)}{HPW("Fishlings",6,6,25)}</div>'''
    end='''<section style="display: flex; flex-direction: column; gap: 5px">
'''+H2('How did it go?','Count The Candles')+'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 5px 16px; align-items: start">
<table class="t lv sk">
<tbody>
<tr><th scope="row" style="width: 22%">5 candles</th><td>Mrs. Pennywhistle is impressed. Each hero gets a Warm Milk.</td></tr>
<tr><th scope="row">3 or 4</th><td>Enough light to walk home like heroes.</td></tr>
<tr><th scope="row">1 or 2</th><td>You walk home very close together.</td></tr>
<tr><th scope="row">0, or thrown in</th><td>You walk home in the dark. Social + Performance vs 10: nobody saw you scared.</td></tr>
</tbody>
</table>
<div style="background: #01132D; color: #ffffff; padding: 6px 9px; border-radius: 3px; display: flex; flex-direction: column; gap: 3px">
<p style="'''+SG+'''; font-weight: 700; font-size: 11px; text-transform: uppercase; letter-spacing: .03em; color: #FFB020">Reward</p>
<p>£50 for each hero if the street wakes up dry.</p>
<p>If the choir learned the tune, they owe you a favor. Not a song, please.</p>
</div>
<p style="grid-column: 1 / -1; background: #E8F1FF; border-radius: 3px; padding: 5px 10px"><b>With Veteran Heroes:</b> roll vs 15 instead of 10, and use the enemy HP for their level. The Maestro fights like a Werewolf (Bestiary), with two Fish brutes and the Lookout nearby: about @R3@ rounds for the three level 3 heroes, @R5@ for the two level 5 heroes.</p>
</div>
</section>'''
    end=end.replace('@R3@',VET[0]).replace('@R5@',VET[1])
    head=band('GM ONLY','Level 1 · 3–5 heroes · three short scenes, one for each mode. Give every player a Starter Hero, keep How To Play on the table, and read the blue boxes aloud.')
    story='<section style="display: flex; flex-direction: column; gap: 5px">\n'+H2('The house that hums','Find The Key, Cross The House, Don\'t Wake The Great One')+READ('“London, nine o\'clock, fog like soup. Number 13, Marrow Street, has been empty for years. Tonight, like every night this week, it hums a lullaby. And the whole street gets out of bed and walks toward the Thames. The constable offers each of you 50 pounds. ‘I would go myself,’ he says, already halfway down the road.”')+'\n<p><b>What\'s really going on:</b> the Great One, older than the city, sleeps under number 13. A small cult sings to keep it asleep. They are right to do it. But they sing so badly that the lullaby pulls everybody else out of bed. Nobody dares to tell the Maestro.</p>'
    zones='<div style="display: flex; gap: 5px">'+ZB('Marrow Street','scene 1',True)+ARR+ZB('Hall','the dark: round 1')+ARR+ZB('Moving rooms','the dark: round 2')+ARR+ZB('Cellar stairs','round 3, then down you go!')+'</div>\n</section>'
    two='<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px">'+scene(1,'The neighbor','Role Play',s1)+scene(2,'The house','Dungeon Crawling',s2)+'</div>'
    save('NightCompendium3',paint(page('First Mission',head,'\n'.join([story+zones,two,scene(3,'The cellar','Combat',s3),end])),True))

def playtest():
    s=C.playtest()
    for a,b in (('Three Starter Heroes vs An Orc Warrior And An Archer','Three Starter Heroes vs A Fish Brute And A Cult Lookout'),('"font-weight: 700">Road<','"font-weight: 700">Stairs<'),('"font-weight: 700">Bridge<','"font-weight: 700">Cellar<'),('"font-weight: 700">Far bank<','"font-weight: 700">Organ<'),
      ('highest first: Mira rolls 15 + 2 = 17.','highest first: Mira rolls 15 + 2 = 17. The brute is a Horror, so each hero loses 1 Sanity.'),
      ('casts Fire Bolt at the archer','reads Words That Burn at the lookout'),('with its bow','with its rifle'),('Changes zones to the road','Changes zones to the stairs'),
      ('The axe hits a road sign','The anchor hits a grandfather clock'),('minus 2 for chain mail','minus 2 for the padded vest'),('swings her sword','swings her saber'),('Cake tiers left','Candles left'),('Potions and First Aid used','Healing items and First Aid used'),
      ('Heroes who dropped to 0 HP','Heroes at 0 HP · heroes who fled'),('0, sometimes 1','0, sometimes 1 · 0')): s=sub(s,a,b)
    s=words(s,{'Mira':'Ivy','Nix':'Felix','Brunna':'Nora','Tomas':'Barnaby','Gerda':'Edith','Orc':'Brute','orc':'brute','Archer':'Lookout','archer':'lookout','Shield Wall':'Nobody Gets Left'})
    save('NightCompendium4',paint(s,True))
def data():
    K.write_data('nightmare',ABIL_TEXT,lambda r:r,{'Gold':('Pounds','£'),'Silver':('10 bob','10 bob'),'Bronze':('Florins','florins')},lambda t:re.sub(r'(\d+d6) Gold',r'£\1',t).replace('1d6 Silver','1d6 × 10 bob'),X=sys.modules[__name__])
    from layout import dump
    f=K.ROOT+'/data/settings/nightmare.json'; o=json.load(open(f,encoding='utf-8')); ids={x['name']:x['id'] for x in json.load(open(K.ROOT+'/data/enemies.json',encoding='utf-8'))['bestiary']}
    for k in HORROR: next(x for x in o['enemies']['bestiary'] if x['id']==ids[k])['horror']=True
    for x in o['enemies']['bestiary']: x.update({k:re.sub('</?b>','',v) for k,v in x.items() if isinstance(v,str)})
    o['sanity']={'text':re.sub('</?b>','',SANITY[0].lower()+SANITY[1:]),'start':5,'max':5,'lose':{'firstHorrorOfScene':1,'allyDropsToZeroHp':1,'gmScareOncePerMission':1},'gain':{'shortRest':1,'betweenMissions':'all'},'atZero':'flee','lastHeroNeverFlees':True,
      'bringBack':{'ap':2,'attribute':'social','skill':'persuasion','difficulty':10,'sanity':1}}
    open(f,'w',encoding='utf-8').write(dump(o)+'\n')
if __name__=='__main__':
    your_hero(); challenges(); bestiary(); heroes(); mission(); playtest(); data(); print('Seven Nightmare pages and data/settings/nightmare.json written')
