"""Writes the seven Cyberpunk pages, made from the Medieval pages in design/, and data/settings/cyberpunk.json.
Every number is copied from Medieval, except one gun: the Shotgun has Burst (see BURST_GUN). Test it in the simulator with the command burst.
The script stops if a Medieval text it needs to replace is no longer there.
It overwrites changes made by hand in those pages.
Usage: python3 tools/cyberpunk.py"""
import json,os,re,sys
import compendium as C
from heroes import B
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=ROOT+'/design'
NAME='Cyberpunk'
LABEL=re.search(r'>(v\d[\d.]*)</span>',open(D+'/Main.dc.html',encoding='utf-8').read()).group(1)  # the same version as Medieval
M,MP='#FF7AD9','#FFE6F7'
CLASSES={'Warrior':'Enforcer','Rogue':'Infiltrator','Mystic':'Hacker','Leader':'Handler','Specialist':'Engineer'}
ABIL={'Shield Wall':'Human Barricade','Brutal Strike':'Power Strike','Counter Attack':'Reflex Counter','Unstoppable Charge':'Hydraulic Charge','Last Stand':'Refuse to Flatline',
 'Backstab':'Blind Spot','Shadow Step':'Optic Camo','Quick Hands':'Fast Fingers','Evasion':'Boosted Reflexes','Master Assassin':'Clean Kill',
 'Fire Bolt':'Overheat','Telepathy':'Neural Link','Healing Wave':'Nano Repair','Arcane Shield':'Firewall','Elemental Storm':'System Crash',
 'Rally':'Crew Up','Inspire':'Stay With Me','Tactical Command':'Reposition','Motivation':'Hype','Battlefield':'Live Feed',
 'Field Expert':'Field Tech','Quick Fix':'Quick Fix','Deploy Gadget':'Deploy Drone','Exploit Weakness':'Weak Point Scan','Master Plan':'Backdoor'}
WEAPONS={'Dagger':'Switchblade','Club':'Baton','Handaxe':'Hatchet','Shortsword':'Machete','Sword':'Katana','Axe':'Fire axe','Spear':'Shock spear','Staff':'Steel pipe','Mace':'Power fist',
 'Rapier':'Monowire','Flail':'Shock hammer','Greataxe':'Chainsaw','Greatsword':'Plasma blade','Halberd':'Arc glaive','Throwing knives':'Throwing stars','Sling':'Silenced pistol','Hand crossbow':'Magnum',
 'Bolas':'Snare gun','Bow':'Assault rifle','Javelin':'SMG','Crossbow':'Rail carbine','Throwing axe':'Shotgun','Longbow':'Sniper rifle','Heavy crossbow':'Railgun'}
BURST='Shotgun'  # the one gun with Burst
ARMOR={'Leather':'Armored jacket','Chain mail':'Combat vest','Plate':'Exosuit','Shield':'Riot shield'}
UTIL={'Alchemy kit':'Chem kit','Backpack':'Backpack','Grapnel':'Grapnel',"Healer's kit":'Medkit','Holy symbol':'EMP tuner','Lantern':'Headlamp','Lockpicks':'Lock decoder','Ration (Day)':'Ration bar','Rope':'Cable',
 'Spellbook':'Cyberdeck','Spyglass':'Zoom lens','Tinderbox':'Lighter','Tool kit':'Tool kit','Torch':'Flare','Waterskin':'Filter flask'}
CONS={'Minor Potion':'Patch-Up Spray','Healing Potion':'Medgel','Greater Potion':'Trauma Kit','Hot Broth':'Instant Noodles','Smelling Salts':'Wake-Up Jolt','Antidote':'Detox Shot','Burn Salve':'Cooling Gel','Bull Tonic':'Muscle Booster',
 "Cat's Draught":'Reflex Booster','Focus Tonic':'Neuro Booster','Courage Drink':'Charm Spray','Stimulant':'Overclock Shot','Blessed Charm':'Luck Chip','Lockbreaker':'Breach Code','Repair Kit':'Repair Foam','Poison Vial':'Toxin Vial',
 'Fire Bomb':'Thermite Grenade','Ice Bomb':'Cryo Grenade','Flash Bomb':'Flashbang','Smoke Bomb':'Smoke Grenade'}
# enemy: (new name, plural, weapon, special). None keeps the Medieval text
FOES={'Giant rat':('Scrap rat','Scrap rats',None,None),
 'Giant bat':('Micro drone','Micro drones','Stinger · Light',None),
 'Wolf':('Cyber hound','Cyber hounds',None,'Pack: a hit knocks the target prone if another hound is in the zone'),
 'Giant spider':('Spider bot','Spider bots','Needles · Light',"Hit: Poisoned. 1/combat, net: a target can't change zones next turn"),
 'Boar':('Loader bot','Loader bots','Forks · Medium',None),
 'Giant snake':('Grabber bot','Grabber bots','Cable · Light',None),
 'Cave bear':('Riot mech','Riot mechs','Fists · Heavy',None),
 'Bandit':('Ganger','Gangers','Bat · Medium',None),
 'Cultist':('Script kiddie','Script kiddies','Switchblade · Light','1/combat: Overheat, 1d6 + 1 (rolls 1d20 + Attack)'),
 'Town guard':('Corp guard','Corp guards','Shock spear · Medium, Reach','Riot shield: +1 Defense. 1/combat for the whole group, 2 AP: a radio call, and 2 Minion guards arrive next round'),
 'Archer':('Marksman','Marksmen','Assault rifle · Medium',None),
 'Hedge mage':('Rogue hacker','Rogue hackers','Steel pipe · Medium','1/combat: coolant, 1d4 + Frozen to one zone (rolls 1d20 + Attack)'),
 'Mercenary':('Mercenary','Mercenaries','Arc glaive · Heavy, Reach',None),
 'Assassin':('Corp assassin','Corp assassins','Switchblade · Light',None),
 'Knight':('Exo trooper','Exo troopers','Katana · Medium','Exosuit: Armor −3. Reflex Counter as a reaction'),
 'Skeleton':('Broken synth','Broken synths','Work tools · Medium',None),
 'Zombie':('Reboot synth','Reboot synths',None,None),
 'Ghoul':('Power leech','Power leeches','Cables · Light',None),
 'Ghost':('Living hologram','Living holograms','Static · Light','Normal weapons deal half damage; hacks and EMP deal full. An EMP tuner charges a weapon for the scene (2 AP). Switching off its projector ends it. Moves through walls'),
 'Wraith':('Nano swarm','Nano swarms','Cloud · Medium',None),
 'Goblin':('Street punk','Street punks','Switchblade · Light',None),
 'Goblin shaman':('Street medic','Street medics','Steel pipe · Medium',None),
 'Orc warrior':('Chromed brute','Chromed brutes','Chainsaw · Heavy',None),
 'Harpy':('Siren drone','Siren drones','Blades · Light','Flies over difficult terrain. 1/combat, ad jingle: one hero is Stunned unless they beat 15 with Social + Insight'),
 'Ogre':('Vat giant','Vat giants','Fists · Heavy',None),
 'Troll':('Combat synth','Combat synths','Fists · Heavy',None),
 'Minotaur':('Charger mech','Charger mechs','Ram · Heavy',None),
 'Bandit King':('Gang boss','','Katana · Medium','Traits: Summon (Minion gangers), Relentless'),
 'Necromancer':('Botmaster','','Shock cane · Medium','Traits: Summon (broken synths), Second phase'),
 'Young dragon':('Dragon mech','',None,None),
 'Swamp hag':('Sludge queen','',None,'Traits: Lair action (toxic sludge: one zone is difficult terrain and Prone), Summon (scrap rats)')}
LEGEND=('Blackout', 'Katana', 'Swift', 'Overcharged')  # the Legendary weapon that the level 5 boss carries: name, weapon, Special benefit, Legendary benefit
ENC={'Road ambush':'Alley ambush','Wolf pack':'Junkyard dogs','Crypt':'Synth scrapyard','Goblin camp':'Skate park','Cult ritual':'Illegal upload','Spider nest':'Flooded subway','Sellswords':'Repo team',
 'Brute and band':'Night market brawl','Knife in the dark':'Elevator hit','The labyrinth':'Parking maze','Haunted mill':'Dead data center','Harpy roost':'Rooftop billboards'}
HEROES={'Brunna Oakhand':('Tank Moreno',None),'Nix Larkspur':('Pixel','It was unlocked when I finished with it.'),'Mira Cinder':('Ada Static','Has your password. Is disappointed by it.'),'Tomas Vale':('Vic Encore',None),
 'Gerda Cogwell':('Bolt Okafor','Fixed it. It also makes coffee now.'),'Silvain Reed':('Silk','Cuts the tension. And the power cables.'),'Marn Holloway':('Doc Marrow','Heals you, then sends the bill.'),
 'Wren Ashdown':('Longshot','Never closer than three streets.'),'Hild Ravenhall':('Mama Titan','Grounded three gangs last week.'),'Alaric Quill':('Professor Null','Your exam is in his cloud. So are you.')}
def sub(s,a,b,n=1):
    assert s.count(a)==n,f'expected {n} times, found {s.count(a)}: {a[:90]}'
    return s.replace(a,b)
def words(s,m):
    """whole words, longest first, all in one pass, so no new name is replaced again"""
    r=re.compile(r"(?<![\w])("+'|'.join(re.escape(k) for k in sorted(m,key=len,reverse=True))+r")(?![\w])")
    return r.sub(lambda x:m[x.group(1)],s)
def low(m): return {k[0].lower()+k[1:]:(v if v[:2].isupper() else v[0].lower()+v[1:]) for k,v in m.items()}
def paint(s,everything):
    """the setting's name and colors. On mixed pages, core parts keep the brand's orange"""
    s=re.sub(r'>v\d[\d.]*</span>',f'>{LABEL}</span>',s,count=1)
    s=s.replace('>Medieval<',f'>{NAME}<').replace('--m:#FFB020;--mp:#FFF3D9',f'--m:{M};--mp:{MP}').replace('background: #FFB020; border: 1.2px solid #FFB020',f'background: {M}; border: 1.2px solid {M}')
    if everything: s=s.replace('#FFB020',M).replace('#FFF3D9',MP)
    else:
        i=s.rindex('<div class="mod"'); s=s[:i]+s[i:].replace('#FFB020',M).replace('#FFF3D9',MP)
    return s
def save(f,s,ok=()):  # ok: words on the list below that are right on this page
    left=sorted(set(re.findall(r"\b(?:Medieval|medieval|[Gg]oblins?|[Oo]rcs?|[Pp]otions?|[Ss]pells?|[Bb]ows?|[Cc]rossbows?|[Dd]aggers?|[Bb]andits?|Grosh|[Cc]ake|Gold|Silver|Bronze|\d+ G|"+'|'.join(n.split()[0] for n in HEROES)+r")\b",re.sub(r'<script.*?</script>|<style>.*?</style>','',s,flags=re.S))))
    left=[x for x in left if x not in ok]; assert not left,f'{f}: still Medieval: {left}'
    open(f'{D}/{f}.dc.html','w',encoding='utf-8').write(s)
# The Burst gun of a setting: Medium, Short range, 1d6 without the +1. Like every gun with Reload, it ignores 1 armor. The other settings use these functions too
BURST_GUN={'type':'medium','ap':3,'damage':'1d6','damageBonus':0,'aimMax':2,'critFrom':18,'range':'short','tags':['reload','burst'],'slots':1,'withShield':True,'cost':15,'ignoresArmor':1}
def burst_row(t,gun):
    """Your Hero: takes the gun out of its row and gives it a row of its own, below the other Medium weapons"""
    r=re.compile(r' <span style="white-space: nowrap; margin-left: \d(?:px)?"><span class="cb"></span>'+re.escape(gun)+r'(?: <span style="font-size: 8\.5px; color: #50678A">Reload</span>)?</span>')
    assert len(r.findall(t))==1,gun; t=r.sub('',t)
    i=t.index('>Ranged <span'); a=t.index('<tr>',t.rindex('</tr>',i,t.index('1d6+1',i))); b=t.index('</tr>',a)+5; row=t[a:b]; assert '>Medium</td>' in row and row.count('1d6+1')==1
    new=re.sub(r'^<tr><td>.*?</td>',lambda _:f'<tr><td><span style="white-space: nowrap"><span class="cb"></span>{gun} <span style="font-size: 8.5px; color: #50678A">Burst, Reload</span></span></td>',row).replace('1d6+1','1d6')
    t=t[:b]+'\n'+new+t[b:]
    t,n=re.subn(r'class="t sk" style="font-size: (9\.\d)px"',r'class="t sk" style="font-size: \1px; line-height: 1.22"',t); assert n==2  # room for the new row
    return t.replace('<div style="display: flex; flex-direction: column; gap: 6px">\n<table class="t sk" style="font-size: 9','<div style="display: flex; flex-direction: column; gap: 4px">\n<table class="t sk" style="font-size: 9')
def burst_card(c,gun):
    """a hero's card with the gun on it"""
    r=re.compile(rf'<td><b>{re.escape(gun)}</b></td>(<td>3</td><td><b>[^<]*</b></td>)<td>1d6 \+ 1</td><td>(?:Short|Medium)</td>')
    if not r.search(c): return c
    c=r.sub(lambda m:f'<td><b>{gun}</b> {C.SM("Burst")}</td>{m.group(1)}<td>1d6</td><td>Short</td>',c); own=f'{gun}: Reload (1 AP) after each shot; ignores 1 armor'
    note=f'{gun}: hits the whole zone, allies too; ignores 1 armor; Reload (1 AP)'
    if own in c: return sub(c,f'<p style="color: #50678A">{own}',f'<p style="color: #50678A; font-size: 9.5px; white-space: nowrap">{note}')
    end='</div>\n</div>\n</div>\n<div style="background: #E8F1FF; padding: 2px 8px'  # a second weapon: at the end of the gear, where the card has room
    return sub(c,end,f'<p style="color: #50678A; font-size: 9.5px">{note}</p>'+end)
read=lambda f: open(f'{D}/{f}.dc.html',encoding='utf-8').read()

def your_hero():
    s=read('Main'); a=s.index('<div class="mod"'); b=s.index('</table>',a); g=s.rindex('<div class="mod"')
    head,ab,mid,gear=s[:a],s[a:b],s[b:g],s[g:]
    for k,v in CLASSES.items(): ab=sub(ab,f'text-align: center">{k}<br>',f'text-align: center">{v}<br>')
    ab=sub(ab,'(magic)','(hacking = magic)'); ab=sub(ab,'3 AP magic attack','3 AP hack')
    ab=sub(ab,"+1 damage when Hidden or an ally is in the target's zone","Hidden, or an ally in the target's zone: +1 damage")
    for k,v in ABIL.items(): ab=sub(ab,f'<b>{k}.</b>',f'<b>{v}.</b>')
    ab=sub(ab,'an extra Rally','an extra Crew Up'); ab=sub(ab,'one Fire Bolt on','one Overheat on'); ab=sub(ab,'Speak mind to mind','Talk mind to mind')
    # consumables, in alphabetical order again
    i,j=gear.index('<li>'),gear.index('</ul>'); li=gear[i:j].strip().split('\n'); assert len(li)==20
    new=[]
    for x in li:
        k=re.search(r'<b>(.*?)\.</b>',x).group(1); new.append(x.replace(f'<b>{k}.</b>',f'<b>{CONS[k]}.</b>'))
    new.sort(key=lambda x: re.search(r'<b>(.*?)\.</b>',x).group(1)); gear=gear[:i]+'\n'.join(new)+'\n'+gear[j:]
    gear=sub(gear,'<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 10px">','<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 9.6px">')
    for k,v in (('Gold','Creds'),('Silver','Halves'),('Bronze','Bits')): gear=sub(gear,f'gap: 4px">{k}<span',f'gap: 4px">{v}<span')
    gear=re.sub(r'(\d+) G\b',r'\1 C',gear); gear=sub(gear,'5 Bronze each','5 Bits each')
    i,j=gear.index('<div style="display: flex; flex-direction: column; gap: 6px">'),gear.index('<td colspan="5"')
    t=gear[i:j]; t=words(t,WEAPONS); t=sub(t,'attack and damage with Reflex','uses Reflex')
    t=t.replace(' <span style="white-space: nowrap; margin-left: 3px; font-size: 8.5px; color: #50678A">All Two-Handed</span>','')
    fist=' <span style="white-space: nowrap; margin-left: 3px"><span class="cb"></span>Power fist</span>'
    t=sub(t,fist,''); t=sub(t,' <span style="font-size: 8.5px; color: #50678A">ignores 1 armor</span></span>','</span>'+fist)
    t=t.replace('white-space: nowrap; margin-left: 3px"><span class="cb">','white-space: nowrap; margin-left: 1px"><span class="cb">').replace('class="t sk" style="font-size: 10px"','class="t sk" style="font-size: 9.8px"')
    gear=burst_row(gear[:i]+t+gear[j:],BURST)
    gear=sub(gear,'Light &amp; thrown Short · Medium Medium · Heavy Long · Crossbows ignore 1 armor','Light, SMG &amp; Shotgun Short · other Medium weapons Medium · Heavy Long · All Heavy weapons: Two-Handed · Shock hammer &amp; Reload guns ignore 1 armor')
    i=gear.index('Armor</th>'); t=gear[i:]; gear=gear[:i].replace('width: 33%">','width: 39%">')+gear[i:]
    gear=sub(gear,'minmax(0, 1fr) 246px; gap: 10px','minmax(0, 1fr) 238px; gap: 10px')
    b=t.index('</table>'); x=t[:b]
    for o,n in (('width: 20%','width: 19%'),('width: 29%','width: 24%')): x=sub(x,o,n)
    t=x.replace('<td>','<td style="white-space: nowrap; padding-left: 4px; padding-right: 0">')+t[b:]
    for k,v in ARMOR.items(): t=sub(t,f'>{k}<',f'>{v}<')
    for a,b in (('<ul style="margin: 0; padding: 0 6px; list-style: none; columns: 3; column-gap: 8px; font-size: 10px; line-height: 1.5">','<ul style="margin: 0; padding: 0 6px; list-style: none; display: grid; grid-template-rows: repeat(5, auto); grid-auto-flow: column; justify-content: space-between; white-space: nowrap; font-size: 10px; line-height: 1.5">'),): t=sub(t,a,b)
    for k,v in UTIL.items(): t=sub(t,f'</span>{k}</li>',f'</span>{v}</li>')
    save('CyberMain',paint(head+ab+mid+gear[:i]+t,False))

def challenges():
    s=read('Monsters1'); s=sub(s,'belong to the medieval pack','belong to the cyberpunk pack')
    i=s.rindex('<div class="mod"'); h,t=s[:i],s[i:]
    for k,v in ENC.items(): t=sub(t,f'<b>{k}</b>',f'<b>{v}</b>')
    m={}
    for k,v in FOES.items():
        m[k]=v[0]; p={'Wolf':'Wolves','Harpy':'Harpies','Mercenary':'Mercenaries'}.get(k,k+'s'); m[p]=v[1]
    t=words(t,m); t=t.replace('gap: 6px">\n<div style="background: #E8F1FF;','gap: 4px; font-size: 10px">\n<div style="background: #E8F1FF;')
    save('CyberMonsters1',paint(h+t,False))

def legend(s,foes,l):
    """the loot box: the setting's own Legendary weapon"""
    return sub(s,'<b>Young dragon:</b> Northwind, a Legendary Longbow: Piercing + Ghost Step',f"<b>{foes['Young dragon'][0]}:</b> "+legend_text(l))
def legend_text(l): return f'{l[0]}, a Legendary {l[1]}: {l[2]} + {l[3]}'
def bestiary():
    s=read('Monsters2')
    s=sub(s,"The medieval pack's enemies. Numbers come from each tier's template column, Threat from the table below. Other settings swap this page.",
      "The city's enemies. Numbers come from each tier's template column, Threat from the table below. <b>Synths</b> are artificial people, built to work. Many ran away and just want a life, so most of them are neighbors, not enemies.")
    for k,v in (('Beasts','Streets &amp; machines'),('Undead','Synths &amp; glitches'),('Monsters','Augmented')): s=sub(s,f'letter-spacing: .03em">{k}</td>',f'letter-spacing: .03em">{v}</td>')
    for k,(n,_,w,sp) in FOES.items():
        r=re.search(rf'<tr><th scope="row">{re.escape(k)}</th>(<td[^>]*>)(.*?)</td>(<td[^>]*>)(.*?)</td><td>(.*?)</td></tr>',s); assert r,k
        a,tier,b,ow,os_=r.groups()
        if w: assert w.split('·')[1].strip()==ow.split('·')[1].strip(),(k,w,ow)
        s=s.replace(r.group(0),f'<tr><th scope="row">{n}</th>{a}{tier}</td>{b}{w or ow}</td><td>{sp or os_}</td></tr>')
    s=sub(s,'1d6 Silver','1d6 Halves'); s=sub(s,'<b>Standard:</b> 1d6 Gold','<b>Standard:</b> 1d6 Creds'); s=sub(s,'2d6 Gold +','2d6 Creds +'); s=sub(s,'5d6 Gold,','5d6 Creds,'); s=legend(s,FOES,LEGEND)
    save('CyberMonsters2',paint(s,True))

def hero_words():
    m={}
    for x in (ABIL,WEAPONS,CONS): m.update(x)
    for x in (WEAPONS,ARMOR,UTIL): m.update(low(x))
    m.update({k:v for k,v in ARMOR.items() if k!='Shield'}); m.update(CLASSES)
    m.update({'leather armor':'armored jacket','Leather armor':'Armored jacket','ration':'ration bar','magic, legends':'hacking, secrets','Knives':'Throwing stars','Two knives':'Two stars','knife':'star','speak mind to mind':'talk mind to mind',
      'your magic attack':'your hacking attack','Warden':'Street Medic','Archmage':'Master Hacker','Charge':'Charge','charge':'charge'})
    for k,(n,_) in HEROES.items(): m[k]=n
    return m
def heroes():
    m=hero_words()
    for f,title,lab,txt,L in (('CyberCompendium1','Starter Heroes','PICK &amp; PLAY',"Pick a hero, cut out the card and play. The numbers are already added up. Tick a box when it's used up. Your implants are how your abilities look.",{1}),
       ('CyberCompendium2','Veteran Heroes','LEVEL 3 &amp; 5',"For bigger missions or late arrivals. Tick a box when it's used up, and clear the 1/combat ones after every 5 rounds. Mixed levels are fine: add up each hero's Threat and use the enemy HP that fits most heroes.",{3,5})):
        cards=[]
        for b in B:
            if b['h']['lvl'] not in L: continue
            c=C.card(b); n,tag=HEROES[b['h']['name']]
            if tag: c=sub(c,C.E(b['h']['tag']),'@TAG@')
            c=words(c,m); c=c.replace('@TAG@',C.E(tag or '')); h=' <span style="font-size: 8.5px; color: #50678A">ignores 1 armor</span>'
            if 'Shock hammer</b>'+h in c: c=sub(sub(c,'Shock hammer</b>'+h,'Shock hammer</b>'),'Shock hammer (3) + Quick Fix (2)','Shock hammer (3) + Quick Fix (2) · The hammer ignores 1 armor')
            c=c.replace('>magic · Health','>hacking · Health').replace('Shock spear, Reach: as','Shock spear: as').replace(', next turn Reload (1) first',', Reload (1) next turn'); cards.append(burst_card(re.sub(r'\b(\d+) G</b>',r'\1 C</b>',c),BURST))
        save(f,paint(C.page(title,C.band(lab,txt),'\n'.join(cards)),True))

def mission():
    from compendium import READ,BIG,scene,ZB,ARR,H2,HPW,SG,band,page
    G='<span style="color: #50678A">'
    s1=READ('“The doorman is a robot in a tuxedo. He is very polite, he has a list, and you are not on it. One of his wheels squeaks.”')+f'''
<p><b>Mr. Please</b> guards the elevator. He loves rules, and nobody ever asks how he is. How do the heroes get in?</p>
<ul>
<li><b>Charm him or fix the squeak:</b> Social + Persuasion {G}vs 10</span>, Advantage with a tool kit (Bolt carries one)</li>
<li><b>Hack the list:</b> Mind + Technology {G}vs 10</span></li>
<li><b>Sneak past or lift a guest's pass:</b> Reflex + Stealth or Sleight of Hand {G}vs 15</span></li>
<li><b>Any other fun plan:</b> {G}vs 10.</span> A good time for a Hero Moment.</li>
</ul>
<p><b>Agree on one plan.</b> One hero rolls, once.</p>
<p><b>Success:</b> Mr. Please likes them. Once today, he gives a hero Advantage on a roll: a light, a door, a well-timed announcement.</p>
<p><b>Fail:</b> they get in anyway, but he announces them on every speaker.</p>
'''
    s2=READ('“The elevator stops at the laundry, ten floors too low. Above you: a dark shaft and a locked roof hatch. Behind you: a hum. The cleaning robots have found dirt. It\'s you.”')+f'''
<p>The heroes start in the laundry. Each round they get 5 AP and act in any order. At the end of each round, <b>the robots move up one zone</b>. They scrub, they don't fight.</p>
<p><b>To open the hatch:</b> as many successes as heroes, over all rounds, from anyone in the shaft, one zone up. 2 AP, any skill that fits, vs 10: hack the lock (Technology), force the bars (Force), climb to the bolts (Athletics), direct the crew (Leadership), find the fuse (Awareness). Once it opens, everyone is out. Still shut after round 3? The robots push you out, scrubbed.</p>
<p style="display: flex; align-items: center; gap: 7px"><b>Quiet</b><span style="display: inline-flex; gap: 4px">{BIG*5}</span><span>Every failed roll costs one. Roll 1d4:</span></p>
<p><b>1</b> foam falls on the party below · <b>2</b> a robot polishes your head · <b>3</b> your phone rings, loudly · <b>4</b> Mr. Please asks if all is well</p>
<p style="color: #50678A"><b>Example turn:</b> Bolt changes zones (2 AP) and hacks the lock (2 AP). A roll of 3 + 4 = 7 vs 10: a fail. The mayor is wearing foam.</p>'''
    s3=READ('“Rain, neon, the whole city below. A butler stands by an air taxi with a robot cat under one arm. The cat is purring. ‘Please,’ says the butler, ‘we only need five more minutes.’”')+f'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.12fr); gap: 14px">
<div style="display: flex; flex-direction: column; gap: 5px">
<div style="display: flex; gap: 4px">{ZB("Hatch","heroes, vents (cover)",True,1.6)}{ARR}{ZB("Roof garden","Juno, Brute, punks",False,1.6)}{ARR}{ZB("Air taxi","marksman",False,.8)}</div>
<p><b>Surprise:</b> if Mr. Please didn't announce them, the party can sneak up. Everyone rolls Reflex + Stealth vs 10; if at least half succeed, Juno's friends skip their first turn.</p>
<p><b>Robots are a weapon:</b> throw a cleaning robot (2 AP, Short range), Reflex + Ranged Attack vs 10: 1d4 damage or Prone.</p>
<p><b>How they fight:</b> all attack the closest hero (roll if there are several), but Juno prefers whoever hurt them last, each punk takes a different hero, and the marksman shoots one that nobody is fighting. Spare AP pays for Aim: +1 crit range each.</p>
<p><b>They want to leave, not to hurt you.</b> Punks on their own give up. The last one gives up at half HP. If asked why, even at 0 HP, Juno tells them. Offer to help Juno escape (4 AP), Social + Persuasion vs 10: the fight is over. A thrown robot or an offer costs one Quiet: both are loud.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<table class="t lv sk" style="font-size: 9.6px; white-space: nowrap">
<thead><tr><th scope="col" style="width: 13%">Heroes</th><th scope="col" style="width: 39%">Easy · first time</th><th scope="col" style="width: 48%">Normal</th></tr></thead>
<tbody>
<tr><th scope="row">3</th><td>Juno, Marksman</td><td>Juno, Brute, Marksman</td></tr>
<tr><th scope="row">4</th><td>Juno, Marksman, 2 Punks</td><td>Juno, Brute, Marksman, 3 Punks</td></tr>
<tr><th scope="row">5</th><td>Juno, Marksman, 4 Punks</td><td>Juno, Brute, Marksman, 6 Punks</td></tr>
</tbody>
</table>
<table class="t lv sk">
<thead><tr><th scope="col" style="width: 19%">Enemy</th><th scope="col" style="width: 7%">HP</th><th scope="col" style="width: 8%">Def</th><th scope="col" style="width: 8%">Atk</th><th scope="col" style="width: 9%">Dmg</th><th scope="col" style="width: 7%">AP</th><th scope="col" style="width: 42%">Weapon and special</th></tr></thead>
<tbody>
<tr><th scope="row">Juno, Brute</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Chainsaw or fists, 3 AP, Aim 1. Below half HP: +1d4 damage</td></tr>
<tr><th scope="row">Marksman</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Rifle, 3 AP, Medium range, Aim 2. 1/combat: Aim for free</td></tr>
<tr><th scope="row">Punk</th><td>6</td><td>10</td><td>+2</td><td>1d4</td><td>3</td><td>Switchblade, 2 AP, Aim 1. Moves without causing reactions (or Reach)</td></tr>
</tbody>
</table>
</div>
</div>
<div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 10px; border-top: 1px solid #C9D6EA; padding-top: 5px"><b>HP now</b>{HPW("Juno",20)}{HPW("Brute",20)}{HPW("Marksman",20)}{HPW("Punks",6,6,25)}</div>'''
    end='''<section style="display: flex; flex-direction: column; gap: 5px">
'''+H2('How did it go?','Count The Quiet')+'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 5px 16px; align-items: start">
<table class="t lv sk">
<tbody>
<tr><th scope="row" style="width: 22%">5 Quiet</th><td>You were never here. Each hero leaves with a party snack: it works like a Patch-Up Spray.</td></tr>
<tr><th scope="row">3 or 4</th><td>The news blames the weather.</td></tr>
<tr><th scope="row">1 or 2</th><td>You are in the background of two hundred selfies.</td></tr>
<tr><th scope="row">0, or scrubbed</th><td>The whole party comes up to look. Social + Performance vs 10 convinces everyone it was all part of the show.</td></tr>
</tbody>
</table>
<div style="background: #01132D; color: #ffffff; padding: 6px 9px; border-radius: 3px; display: flex; flex-direction: column; gap: 3px">
<p style="'''+SG+'''; font-weight: 700; font-size: 11px; text-transform: uppercase; letter-spacing: .03em; color: #FFB020">Reward</p>
<p>50 C for each hero if Biscuit comes home.</p>
<p>If you helped Juno, they owe the heroes a favor, and visit Biscuit on Sundays.</p>
</div>
<p style="grid-column: 1 / -1; background: #E8F1FF; border-radius: 3px; padding: 5px 10px"><b>With Veteran Heroes:</b> roll vs 15 instead of 10, and use the enemy HP for their level. Juno is a Combat synth (Bestiary), with two Chromed brutes and the Marksman at their side: about @R3@ rounds for the three level 3 heroes, @R5@ for the two level 5 heroes.</p>
</div>
</section>'''
    end=end.replace('@R3@',VET[0]).replace('@R5@',VET[1])
    head=band('GM ONLY','Level 1 · 3–5 heroes · three short scenes, one for each mode. Give every player a Starter Hero, keep How To Play on the table, and read the blue boxes aloud.')
    story='<section style="display: flex; flex-direction: column; gap: 5px">\n'+H2('The robot cat job','Get The Cat, Stay Quiet, Or Make It Look Like Part Of The Show')+READ('“Ten million people live in this city, and one is crying in front of you. Pip is eight. Somebody took Biscuit, a robot cat, up to the big party in Brightwell Tower. Pip\'s grandmother sells noodles, and she pays each of you 50 Creds.”')+'\n<p><b>What\'s really going on:</b> Juno, the penthouse butler, is a synth. Biscuit followed Juno home, the first friend Juno ever had. Tonight, while everyone parties, Juno and a few friends will run away, and the cat is coming too.</p>'
    zones='<div style="display: flex; gap: 5px">'+ZB('Lobby','scene 1',True)+ARR+ZB('Laundry','robots: round 1')+ARR+ZB('Shaft','robots: round 2')+ARR+ZB('Roof hatch','robots: round 3, then scrubbed!')+'</div>\n</section>'
    two='<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px">'+scene(1,'The lobby','Role Play',s1)+scene(2,'The shaft','Dungeon Crawling',s2)+'</div>'
    save('CyberCompendium3',paint(page('First Mission',head,'\n'.join([story+zones,two,scene(3,'The roof','Combat',s3),end])),True))
VET=('10','15')  # rounds, from the simulator

def playtest():
    s=C.playtest()
    for a,b in (('Three Starter Heroes vs An Orc Warrior And An Archer','Three Starter Heroes vs A Chromed Brute And A Marksman'),('"font-weight: 700">Road<','"font-weight: 700">Alley<'),('"font-weight: 700">Bridge<','"font-weight: 700">Crossing<'),('"font-weight: 700">Far bank<','"font-weight: 700">Far side<'),
      ('casts Fire Bolt at the archer','hacks the marksman with Overheat'),('The archer has','The marksman has'),('Disadvantage with its bow next turn','Disadvantage with the rifle next turn'),('Throws two knives','Throws two stars'),('Changes zones to the road','Changes zones to the alley'),
      ('The axe hits a road sign','The chainsaw hits a vending machine'),('minus 2 for chain mail','minus 2 for the combat vest'),('swings her sword','swings her katana'),('Cake tiers left','Quiet left'),('Potions and First Aid used','Healing items and First Aid used')): s=sub(s,a,b)
    s=words(s,{'Mira':'Ada','Nix':'Pixel','Brunna':'Tank','Tomas':'Vic','Gerda':'Bolt','Orc':'Brute','orc':'brute','Archer':'Marksman','Shield Wall':'Human Barricade'})
    save('CyberCompendium4',paint(s,True))
COINS={'Gold':('Creds','C'),'Silver':('Halves','H'),'Bronze':('Bits','B')}
def write_data(id,abil_text,class_role,money,loot,hero_role=lambda r:r,X=None):
    """data/settings/<id>.json: only what is different from Medieval, with the same ids. X is the module with the setting's names"""
    from layout import dump
    X=X or sys.modules[__name__]
    J=lambda f: json.load(open(f'{ROOT}/data/{f}.json',encoding='utf-8'))
    I,A,N,H=J('items'),J('abilities'),J('enemies'),J('heroes')
    def changed(old,new):
        out=[]
        for a,b in zip(old,new):
            d={k:v for k,v in b.items() if v!=a.get(k)}
            if d: out.append({**{k:a[k] for k in ('id','roll') if k in a},**d})
        return out
    named=lambda l,m: changed(l,[{**x,'name':m[x['name']]} for x in l])
    abil=[]
    for x in A['class']:
        t=x['text']
        for a,b in abil_text: t=t.replace(a,b)
        abil.append({**x,'name':X.ABIL[x['name']],'text':t})
    weapons=[{**x,'name':X.WEAPONS[x['name']],**({'text':'uses Reflex'} if x['id']=='rapier' else {}),**(BURST_GUN if X.WEAPONS[x['name']]==X.BURST else {})} for x in I['weapons']]
    foes=[]
    for x in N['bestiary']:
        n,_,w,sp=X.FOES[x['name']]; kind=w.split(' · ') if w else None
        foes.append({**x,'name':n,'weapon':kind[0] if w else x['weapon'],'tags':[t.strip().lower() for t in kind[1].split(',')[1:]] if w else x['tags'],'text':sp or x['text']})
    m=foe_words(X.FOES); people=[]; hw=X.hero_words()
    for x in H['heroes']:
        n,tag=X.HEROES[x['name']]; gun={w['id'] for w in weapons if w['name']==X.BURST}  # the numbers on the card of a hero who carries the Burst gun
        attacks=[{**a,'damageBonus':a['damageBonus']-1,'range':'short'} if a['id'] in gun else a for a in x['expected']['attacks']]
        people.append({**x,'expected':{**x['expected'],'attacks':attacks},'name':n,'title':words(x['title'],hw),'role':hero_role(words(x['role'],hw)),'tagline':tag or x['tagline']})
    find=lambda l,n: next(x['id'] for x in l if x['name']==n); g=X.LEGEND
    legends=[{**x,'name':g[0],'weapon':find(weapons,g[1]),'special':find(I['specialBenefits'],g[2]),'legendary':find(I['legendaryBenefits'],g[3]),'text':legend_text(g)} for x in I['legendaryWeapons']]
    out={'id':id,'name':X.NAME,
     'abilities':{'classes':changed(A['classes'],[{**x,'name':X.CLASSES[x['name']],'role':class_role(x['role'])} for x in A['classes']]),'class':changed(A['class'],abil)},
     'items':{'money':changed(I['money'],[{**x,'name':money[x['name']][0],'short':money[x['name']][1]} for x in I['money']]),'weapons':changed(I['weapons'],weapons),'armor':named(I['armor'],X.ARMOR),'consumables':named(I['consumables'],X.CONS),'utility':named(I['utility'],X.UTIL),'legendaryWeapons':changed(I['legendaryWeapons'],legends)},
     'enemies':{'bestiary':changed(N['bestiary'],foes),'encounters':changed(N['encounters'],[{**x,'name':X.ENC[x['name']],'text':words(x['text'],m)} for x in N['encounters']]),
      'bossFights':[{'text':words(x['text'],m)} for x in N['bossFights']],'loot':[{'text':loot(x['text'])} for x in N['loot']]},
     'heroes':{'heroes':changed(H['heroes'],people)}}
    os.makedirs(ROOT+'/data/settings',exist_ok=True); open(f'{ROOT}/data/settings/{id}.json','w',encoding='utf-8').write(dump(out)+'\n')
def foe_words(foes):
    m={}
    for k,v in foes.items(): m[k]=v[0]; m[{'Wolf':'Wolves','Harpy':'Harpies','Mercenary':'Mercenaries'}.get(k,k+'s')]=v[1]
    return m
def data():
    write_data('cyberpunk',(("+1 damage when Hidden or an ally is in the target's zone","Hidden, or an ally in the target's zone: +1 damage"),('3 AP magic attack','3 AP hack'),('an extra Rally','an extra Crew Up'),('one Fire Bolt on','one Overheat on'),('Speak mind to mind','Talk mind to mind')),
     lambda r:r.replace('magic','hacking = magic'),COINS,lambda t:words(t,{k:v[0] for k,v in COINS.items()}),lambda r:r.replace('magic','hacking'))
if __name__=='__main__':
    your_hero(); challenges(); bestiary(); heroes(); mission(); playtest(); data(); print('Seven Cyberpunk pages and data/settings/cyberpunk.json written')
