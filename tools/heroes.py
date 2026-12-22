"""The ready-made heroes. Every number is calculated from the rules, and a hero that breaks a rule stops the script.
Usage: python3 tools/heroes.py   (prints all ten heroes)"""
SK={'Body':['Athletics','Force','Grappling','Melee Attack','Resistance','Riding'],'Reflex':['Acrobatics','Dodge','Driving / Piloting','Ranged Attack','Sleight of Hand','Stealth'],
    'Mind':['Awareness','Crafting','Knowledge','Medicine','Survival','Technology'],'Social':['Deception','Insight','Leadership','Performance','Persuasion','Streetwise']}
OF={s:a for a,l in SK.items() for s in l}
CLASS={1:['Shield Wall','Backstab','Fire Bolt','Rally','Field Expert'],2:['Brutal Strike','Shadow Step','Telepathy','Inspire','Quick Fix'],3:['Counter Attack','Quick Hands','Healing Wave','Tactical Command','Deploy Gadget'],
       4:['Unstoppable Charge','Evasion','Arcane Shield','Motivational Presence','Exploit Weakness'],5:['Last Stand','Master Assassin','Elemental Storm','Battlefield','Master Plan']}
CN=['Warrior','Rogue','Mystic','Leader','Specialist']
UNIV={1:['Attribute Growth','Skill Training','Health Boost','Quick Recovery','Weapon Master'],2:['Skill Training','Fast Move','Sharp Mind','Toughness','Prepared'],3:['Attribute Growth','Expert Skill','AP Rush','Iron Will','Dual Specialty'],
      4:['Health Boost','Tactical Awareness','Second Wind','Precision Strike','Resourceful'],5:['Attribute Growth','Master Skill','Iron Health','General','Heroic Turn']}
# name: (AP, die, bonus, aim, type, melee?, attribute, range, tags)
W={'Dagger':(2,4,0,3,'Light',1,'Body','Adjacent',''),'Handaxe':(2,4,0,3,'Light',1,'Body','Adjacent',''),'Sword':(3,6,1,2,'Medium',1,'Body','Adjacent',''),'Mace':(3,6,1,2,'Medium',1,'Body','Adjacent',''),'Staff':(3,6,1,2,'Medium',1,'Body','Adjacent',''),
   'Spear':(3,6,1,2,'Medium',1,'Body','Adjacent','Reach'),'Axe':(3,6,1,2,'Medium',1,'Body','Adjacent',''),'Greatsword':(3,8,2,1,'Heavy',1,'Body','Adjacent','Two-Handed'),'Rapier':(3,6,1,2,'Medium',1,'Reflex','Adjacent',''),'Flail':(3,6,1,2,'Medium',1,'Body','Adjacent','ignores 1 armor'),
   'Throwing knives':(2,4,0,3,'Light',0,'Reflex','Short',''),'Sling':(2,4,0,3,'Light',0,'Reflex','Short','Silent'),'Hand crossbow':(2,6,1,3,'Light',0,'Reflex','Short','Reload, ignores 1 armor'),'Bow':(3,6,1,2,'Medium',0,'Reflex','Medium',''),
   'Javelin':(3,6,1,2,'Medium',0,'Reflex','Short',''),'Crossbow':(3,6,1,2,'Medium',0,'Reflex','Medium','Reload, ignores 1 armor'),'Throwing axe':(3,6,1,2,'Medium',0,'Reflex','Short',''),'Longbow':(3,8,2,1,'Heavy',0,'Reflex','Long','Two-Handed')}
NOSHIELD={'Bow'}  # "no Two-Handed weapons or bows"
UTIL=['Alchemy kit','Backpack','Grapnel',"Healer's kit",'Holy symbol','Lantern','Lockpicks','Ration (Day)','Rope','Spellbook','Spyglass','Tinderbox','Tool kit','Torch','Waterskin']
CONS={'Burn Salve':1,'Courage Drink':1,'Hot Broth':1,'Lockbreaker':1,'Minor Potion':1,'Smelling Salts':1,'Smoke Bomb':1,'Antidote':2,'Bull Tonic':2,"Cat's Draught":2,'Flash Bomb':2,'Focus Tonic':2,'Healing Potion':2,'Ice Bomb':2,'Poison Vial':2,'Repair Kit':2,'Blessed Charm':3,'Fire Bomb':3,'Greater Potion':3,'Stimulant':3}
SPECIAL=['Accurate','Brutal','Piercing','Reliable','Swift']
GOLD={1:15,3:60,5:160}
H=[
 dict(name='Brunna Oakhand',lvl=1,cls='Warrior',role='frontline',tag='First in, last out, always hungry.',base={'Body':2},skills=['Melee Attack','Force'],cab=['Shield Wall'],uab=['Health Boost'],
      weapons=['Sword','Javelin'],armor='Chain mail',shield=True,util=['Rope','Grapnel','Torch','Tinderbox','Ration (Day)'],cons=['Minor Potion','Healing Potion']),
 dict(name='Nix Larkspur',lvl=1,cls='Rogue',role='stealth & precision',tag="If it isn't nailed down, it's a gift.",base={'Reflex':2},skills=['Ranged Attack','Stealth'],cab=['Backstab'],uab=['Health Boost'],
      weapons=['Throwing knives','Rapier'],armor='Leather',shield=True,util=['Lockpicks','Rope','Grapnel','Lantern','Spyglass'],cons=['Minor Potion','Flash Bomb']),
 dict(name='Mira Cinder',lvl=1,cls='Mystic',role='magic',tag='Reads by the light of her own hands.',base={'Mind':2},skills=['Knowledge','Awareness'],cab=['Fire Bolt'],uab=['Health Boost'],
      weapons=['Staff','Dagger'],armor='Leather',shield=True,util=['Spellbook','Holy symbol','Lantern','Tinderbox','Waterskin'],cons=['Minor Potion','Focus Tonic']),
 dict(name='Tomas Vale',lvl=1,cls='Leader',role='support',tag='Has a speech for everything.',base={'Body':1,'Social':1},skills=['Melee Attack','Leadership'],cab=['Rally'],uab=['Health Boost'],
      weapons=['Spear','Throwing axe'],armor='Chain mail',shield=True,util=['Backpack','Spyglass','Torch','Waterskin','Ration (Day)'],cons=['Courage Drink','Healing Potion']),
 dict(name='Gerda Cogwell',lvl=1,cls='Specialist',role='tech & utility',tag='Has a tool for that. And a spare.',base={'Mind':2},skills=['Technology','Medicine'],cab=['Field Expert'],uab=['Skill Training'],train=['Ranged Attack'],
      weapons=['Crossbow','Dagger'],armor='Chain mail',shield=True,util=['Tool kit',"Healer's kit",'Alchemy kit','Lockpicks','Lantern'],cons=['Minor Potion','Ice Bomb']),
 dict(name='Silvain Reed',lvl=3,cls='Duelist',role='Rogue + Warrior',tag='Never lost a duel. Ran from several.',base={'Reflex':2},skills=['Melee Attack','Dodge'],cab=['Backstab','Shadow Step','Counter Attack'],uab=['Health Boost','Fast Move','Attribute Growth'],grow=['Reflex'],
      weapons=['Rapier','Throwing knives'],armor='Leather',shield=True,util=['Rope','Grapnel','Lantern','Torch','Lockpicks'],cons=['Smoke Bomb','Healing Potion','Stimulant']),
 dict(name='Marn Holloway',lvl=3,cls='Warden',role='Warrior + Specialist + Mystic',tag='Heals you, then scolds you.',base={'Body':2},skills=['Melee Attack','Medicine'],cab=['Shield Wall','Quick Fix','Healing Wave'],uab=['Health Boost','Toughness','Attribute Growth'],grow=['Body'],
      weapons=['Flail','Javelin'],armor='Chain mail',shield=True,util=["Healer's kit",'Holy symbol','Torch','Tinderbox','Waterskin'],cons=['Smelling Salts','Healing Potion','Greater Potion']),
 dict(name='Wren Ashdown',lvl=3,cls='Hunter',role='Rogue + Warrior + Leader',tag='Heard you coming yesterday.',base={'Reflex':2},skills=['Ranged Attack','Survival'],cab=['Backstab','Brutal Strike','Tactical Command'],uab=['Weapon Master','Sharp Mind','Attribute Growth'],grow=['Reflex'],wm='Heavy',
      weapons=['Longbow'],armor='Leather',shield=False,util=['Rope','Spyglass','Tinderbox','Ration (Day)','Waterskin'],cons=['Minor Potion','Healing Potion','Fire Bomb']),
 dict(name='Hild Ravenhall',lvl=5,cls='Champion',role='Warrior',tag='The songs leave out the paperwork.',base={'Body':2},skills=['Melee Attack','Athletics'],cab=['Shield Wall','Brutal Strike','Counter Attack','Unstoppable Charge','Last Stand'],uab=['Health Boost','Toughness','Attribute Growth','Health Boost','Attribute Growth'],grow=['Body','Body'],
      weapons=['Greatsword'],special=('Greatsword','Piercing'),armor='Chain mail',shield=False,util=['Rope','Grapnel','Torch','Ration (Day)','Waterskin'],cons=['Minor Potion','Healing Potion']),
 dict(name='Alaric Quill',lvl=5,cls='Archmage',role='Mystic',tag='The weather is usually his fault.',base={'Mind':2},skills=['Knowledge','Awareness'],cab=['Fire Bolt','Telepathy','Healing Wave','Arcane Shield','Elemental Storm'],uab=['Health Boost','Fast Move','Attribute Growth','Health Boost','Attribute Growth'],grow=['Mind','Mind'],
      weapons=['Staff','Dagger'],special=('Staff','Piercing'),armor='Leather',shield=True,util=['Spellbook','Holy symbol','Lantern','Alchemy kit','Waterskin'],cons=['Minor Potion','Healing Potion']),
]
def build(h):
    L=h['lvl']; assert sum(h['base'].values())==2 and all(v>0 for v in h['base'].values()),h['name']
    assert len(h['cab'])==L and len(h['uab'])==L
    src=[]
    for i,c in enumerate(h['cab'],1): assert c in CLASS[i],(h['name'],i,c); src.append(CN[CLASS[i].index(c)])
    for i,u in enumerate(h['uab'],1): assert u in UNIV[i],(h['name'],i,u)
    A={a:h['base'].get(a,0) for a in SK}
    assert len(h.get('grow',[]))==h['uab'].count('Attribute Growth')
    for g in h.get('grow',[]): A[g]+=1
    assert max(A.values())<=5
    S={s:0 for s in OF}
    assert len(h['skills'])==2; tr=h['skills']+h.get('train',[])
    assert len(h.get('train',[]))==h['uab'].count('Skill Training') and len(set(tr))==len(tr)
    for s in tr: S[s]=2
    if 'Expert Skill' in h['uab']: assert S[h['expert']]==2; S[h['expert']]=4
    if 'Master Skill' in h['uab']: assert S[h['expert']]==4; S[h['expert']]=6
    hp=10+5*L+A['Body']+(5 if h['uab'][0]=='Health Boost' else 0)+(10 if L>=4 and h['uab'][3]=='Health Boost' else 0)   # 15 + Body at level 1, +5 per new level
    df=10+A['Reflex']+(1 if h['shield'] else 0)
    # gear
    ws=h['weapons']; heavy=[w for w in ws if W[w][4]=='Heavy']; assert (len(ws)==1 and heavy) or (len(ws)==2 and not heavy),(h['name'],ws)
    if h['shield']: assert not heavy and not any(w in NOSHIELD for w in ws),h['name']
    assert h['armor'] in ('Leather','Chain mail') and len(h['util'])==5 and all(u in UTIL for u in h['util']) and len(set(h['util']))==5
    g=sorted(CONS[c] for c in h['cons']); assert g==([1,2] if L!=3 else [1,2,3]),(h['name'],g); assert len(h['cons'])<=3
    assert (L==5)==('special' in h)
    if 'special' in h: assert h['special'][0] in ws and h['special'][1] in SPECIAL
    atk=[]
    def crit(aim): return f'{20-aim}–20'
    if 'Fire Bolt' in h['cab']: atk.append(dict(n='Fire Bolt',ap=3,hit=A['Mind']+S['Knowledge'],die='1d6',bonus=1+A['Mind'],rng='Medium',aim=2,crit=crit(2),light=False,tags='magic',attr=A['Mind']))
    for w in ws:
        ap,die,b,aim,ty,mel,at,rng,tags=W[w]; hit=A[at]+S['Melee Attack' if mel else 'Ranged Attack']
        if 'Weapon Master' in h['uab'] and h.get('wm')==ty: hit+=1; b+=1
        t=tags
        if 'special' in h and h['special'][0]==w: t=(t+', ' if t else '')+h['special'][1]
        atk.append(dict(n=w,ap=ap,hit=hit,die=f'1d{die}',bonus=b+A[at],rng=rng,aim=aim,crit=crit(aim),light=ty=='Light',tags=t,attr=A[at],base=b,melee=mel))
    arm=1 if h['armor']=='Leather' else 2
    return dict(h=h,A=A,S=S,hp=hp,df=df,atk=atk,arm=arm,src=src,gold=GOLD[L],init=A['Mind'],aid=A['Mind']+S['Medicine'],dodge=A['Reflex']+S['Dodge'])
B=[build(h) for h in H]
if __name__=='__main__':
    for b in B:
        h=b['h']; print(f"L{h['lvl']} {h['name']:16s} {h['cls']:11s} {b['A']} HP {b['hp']} Def {b['df']} arm -{b['arm']} init +{b['init']} aid +{b['aid']} dodge +{b['dodge']}  src {b['src']}")
        for a in b['atk']: print(f"      {a['n']:16s} {a['ap']} AP  1d20+{a['hit']}  {a['die']}+{a['bonus']}  {a['rng']}  aim {a['aim']} {a['crit']}  {a['tags']}")
