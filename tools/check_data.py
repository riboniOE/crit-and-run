#!/usr/bin/env python3
"""Checks that data/ says the same as the printed pages (the text copies in rules/).
It compares every text and number, checks that all ids exist, and calculates the ten ready-made heroes from the data alone.
Usage: python3 tools/check_data.py            check everything
       python3 tools/check_data.py --format   write the files again in the standard layout, one line per entry
       python3 tools/check_data.py --setting cyberpunk   check only the pages and data of one setting. Without it, every setting is checked too"""
import json,os,re,subprocess,sys
from layout import dump
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FILES=['system','rules','sheet','abilities','items','enemies','heroes']
FIRST={'cyberpunk':'Cyber','wild-west':'West','buccaneering':'Pirate','outer-space':'Space','folclore':'Folk','nightmare':'Night'}  # how the pages of a setting start in design
if any(a in('-h','--help') for a in sys.argv[1:]): print(__doc__); sys.exit()
D={f:json.load(open(f'{ROOT}/data/{f}.json',encoding='utf-8')) for f in FILES}
problems=[]
SETTING=sys.argv[sys.argv.index('--setting')+1] if '--setting' in sys.argv else None; SETTINGS=sorted(f[:-5] for f in os.listdir(ROOT+'/data/settings'))
def same(where,page,data,hint=''):
    if page!=data: problems.append(f'{where}: the page says {page!r}, the data says {data!r}.{" "+hint if hint else ""}')

# ---------- layout of the files
if '--format' in sys.argv:
    for s in SETTINGS: f=f'{ROOT}/data/settings/{s}.json'; o=json.load(open(f,encoding='utf-8')); open(f,'w',encoding='utf-8').write(dump(o)+'\n')
    for f in FILES: open(f'{ROOT}/data/{f}.json','w',encoding='utf-8').write(dump(D[f])+'\n')

# ---------- a setting: its names and texts replace the ones of the same id, roll or place in the list
if SETTING:
    X=json.load(open(f'{ROOT}/data/settings/{SETTING}.json',encoding='utf-8'))
    for f,lists in X.items():
        if f in('id','name','sanity'): continue
        for name,new in lists.items():
            old=D[f][name]; key=next((k for k in('id','roll') if k in new[0]),None)
            if key is None and len(old)!=len(new): problems.append(f'{SETTING}.json, {name}: needs {len(old)} entries, has {len(new)}')
            for i,x in enumerate(new):
                y=old[i] if key is None else next((y for y in old if y[key]==x[key]),None)
                if y is None: problems.append(f'{SETTING}.json, {name}: {x[key]!r} does not exist'); continue
                y.update(x)
C=D['items']['money'][0]['short']; PRICE=re.escape(C)+r'(\d+)' if C[-1] in '$£' else r'(\d+) '+C

# ---------- read the pages
def plain(s): return re.sub(r'\s+',' ',s.replace('**','').replace('*','').replace('\u00a0',' ')).strip()
PAGE={f[:2]:open(f'{d}/{f}',encoding='utf-8').read() for d in [ROOT+'/rules']+([f'{ROOT}/rules/{SETTING}'] if SETTING else []) for f in sorted(os.listdir(d)) if f.endswith('.md')}
def tables(p):
    out=[];cur=None
    for line in PAGE[p].split('\n'):
        if line.startswith('|'):
            c=[plain(x) for x in line.split('|')[1:-1]]
            if cur is None: cur=[]; out.append(cur)
            if not all(re.fullmatch('-+',x) for x in c): cur.append(c)
        else: cur=None
    return out
T={p:tables(p) for p in PAGE}
def table(p,first): return next(t for t in T[p] if t[0][0].startswith(first))
everything=plain(' '.join(PAGE.values()).replace('☐ ','').replace('|',' ')); num=lambda s:int(re.sub(r'[^\d-]','',s.replace('−','-')) or 0)
by=lambda l,k='name':{x[k]:x for x in l}

# ---------- 1. every "text" is printed somewhere, word for word
texts=0
def walk(o,where):
    global texts
    if isinstance(o,dict):
        if isinstance(o.get('text'),str):
            texts+=1
            if plain(o['text']) not in everything: problems.append(f'{where} {o.get("name","")}: this text is not on the pages: {o["text"]!r}')
        for k,v in o.items(): walk(v,where)
    elif isinstance(o,list):
        ids=[x['id'] for x in o if isinstance(x,dict) and 'id' in x and 'special' not in x]
        if len(ids)!=len(set(ids)): problems.append(f'{where}: the same id is used twice: {sorted(i for i in set(ids) if ids.count(i)>1)}')
        for x in o: walk(x,where)
for f in FILES[:-1]: walk(D[f],f+'.json')

# ---------- 2. abilities
A=D['abilities']; cells=0
def ability(c): m=re.fullmatch(r'☐ (.+?)\. (reaction )?(.+)',c); return m.group(1),bool(m.group(2)),m.group(3)
for t,kind in ((table('01','Lvl'),'class'),([t for t in T['01'] if t[0][0]=='Lvl'][1],'universal')):
    for r in t[1:]:
        L=num(r[0][0]); row=[a for a in A[kind] if a['level']==L]
        if len(row)!=5: problems.append(f'abilities.json: level {L} has {len(row)} {kind} abilities, the page has 5')
        for c,a in zip(r[1:],row):
            n,re_,x=ability(c); cells+=1; w=f'abilities.json, {n} (level {L})'
            same(w,n,a['name']); same(w,x,a['text'],'Update the text, then check timing, ap, limit, range and effect.'); same(w+' reaction',re_,a['timing']=='reaction')
            ap=re.match(r'(?:1/\w+, )?(\d) AP(?! for)',x); lim=re.search(r'(\d)/(turn|round|combat|scene|session|mission|target/scene)',x)
            if ap: same(w+' ap',int(ap.group(1)),a.get('ap'))
            elif a['timing']=='action' and 'AP total' not in x: problems.append(f'{w}: the page names no AP cost, but timing is action')
            same(w+' limit',(int(lim.group(1)),lim.group(2).split('/')[-1]) if lim else None,(a['limit']['uses'],a['limit']['per']) if 'limit' in a else None)
            rg=re.search(r'(Short|Medium|Long) range|Adjacent',x)
            if rg: same(w+' range',(rg.group(1) or 'adjacent').lower(),a.get('range'))
            heal=re.search(r'heals? (\d+d\d+|\d+ HP)|: (\d) HP to',x)
            if heal: same(w+' heal',(heal.group(1) or heal.group(2)).replace(' HP',''),a.get('effect',{}).get('heal'))
            hp=re.fullmatch(r'\+(\d+) max HP',x)
            if hp: same(w+' max HP',[{'stat':'maxHp','add':int(hp.group(1))}],a.get('modifiers'))

# ---------- 3. skills, weapons, armor, consumables, utility items
S=D['sheet']['hero']; I=D['items']
for a in ('Body','Reflex','Mind','Social'): same('sheet.json, skills of '+a,[r[0] for r in next(t for t in T['01'] if t[0][0]==a)[1:]],[s['name'] for s in S['skills'] if s['attribute']==a.lower()])
same('sheet.json, training','Untrained +0 · Trained +2 · Expert +4 · Master +6' in everything,[t['bonus'] for t in S['training']]==[0,2,4,6])
printed={}
for t in T['01']:
    if t[0][0].startswith(('Melee','Ranged')):
        for r in t[1:]:
            if not r[4]: continue
            for x in r[0].split('☐')[1:]:
                w=next((w for w in sorted(I['weapons'],key=lambda w:-len(w['name'])) if x.strip().startswith(w['name'])),None)
                if not w: problems.append(f'items.json: the weapon {x.strip()!r} is missing'); continue
                printed[w['name']]=1; k='items.json, '+w['name']; d=w['damage']+(f"+{w['damageBonus']}" if w['damageBonus'] else '')
                same(k,(num(r[1]),r[2],num(r[3]),r[4]),(w['ap'],d,w['aimMax'],w['type'].capitalize())); same(k+' critFrom',20-w['aimMax'],w['critFrom'])
                same(k+' tags',{t for t in('Concealable','Reach','Silent','Reload','Burst') if t in x}|({'Two-Handed'} if 'All Two-Handed' in r[0] or r[4]=='Heavy' and re.search('All Heavy( weapons)?: Two-Handed',everything) else set()),{next(g['name'] for g in I['weaponTags'] if g['id']==t) for t in w['tags']})
                same(k+' ignores armor',1 if 'rossbow' in w['name'] or 'ignores 1 armor' in x or 'Shock hammer & Reload guns ignore 1 armor' in everything and ('Reload' in x or w['name']=='Shock hammer') or 'Reload ignores 1 armor' in everything and 'Reload' in x or 'Crowbar & Reload guns ignore 1 armor' in everything and ('Reload' in x or w['name']=='Crowbar') or 'Coconut & Reload ignore 1 armor' in everything and ('Reload' in x or w['name']=='Coconut on a rope') or 'Comet flail & Reload ignore 1 armor' in everything and ('Reload' in x or w['name']=='Comet flail') else None,w.get('ignoresArmor'))
same('items.json, weapons',len(printed),len(I['weapons']))
prices={k.lower():int(v) for k,v in re.findall(r'(Light|Medium|Heavy) '+PRICE,PAGE['01'])}
for w in I['weapons']: same(f"items.json, price of {w['name']}",1 if w['id']=='bolas' else prices[w['type']],w['cost'])
for r,a in zip(table('01','Armor')[1:],I['armor']):
    same('items.json, armor',(r[0].replace('☐ ',''),{'Shield':'held'}.get(r[1],r[1].lower()),r[2],num(r[3])),(a['name'],a['type'],a['text'],a['cost']))
    m=a['modifiers'][0]; same('items.json, '+a['name'],r[2],f"−{m['add']} damage" if m['stat']=='armor' else f"+{m['add']} Defense")
cons=re.findall(r'- ☐ \*\*(.+?)\.\*\* (.+?) (●+)$',PAGE['01'],re.M); dots={g['id']:g['dots'] for g in I['consumableGrades']}
same('items.json, consumables',[(a,b,len(c)) for a,b,c in cons],sorted((c['name'],c['text'],dots[c['grade']]) for c in I['consumables']),'Check the effect too.')
for c in I['consumables']:
    d=re.search(r'\d+d\d+',c['text'])
    if d: same('items.json, dice of '+c['name'],d.group(),c['effect'].get('heal') or c['effect'].get('damage'))
same('items.json, grades',re.findall(r'●+ (Minor|Regular|Greater) '+PRICE,PAGE['01']),[(g['name'],str(g['cost'])) for g in I['consumableGrades']])
same('items.json, utility items',sorted(re.findall(r'^- ☐ ([^*\n]+)$',PAGE['01'],re.M)),sorted(x['name'] for x in I['utility']))
for p,first,l in (('04','Special benefit',I['specialBenefits']),('04','Legendary',I['legendaryBenefits'])): same('items.json, '+first,[tuple(r) for r in next(t for t in T[p] if t[0][0]==first and t[0][1]=='Effect')[1:]],[(x['name'],x['text']) for x in l])

for x in I['legendaryWeapons']:
    n={k:next((y['name'] for y in l if y['id']==x[k]),None) for k,l in (('weapon',I['weapons']),('special',I['specialBenefits']),('legendary',I['legendaryBenefits']),('carriedBy',D['enemies']['bestiary']))}
    same('items.json, '+x['name'],f"{n['carriedBy']}: {x['name']}, a Legendary {n['weapon']}: {n['special']} + {n['legendary']}" in everything,True,'Its loot line on the Bestiary is different.')

# ---------- 4. rules
R=D['rules']
for r in table('02','Action')[1:]:
    a=next(a for a in R['actions'] if r[0].split(' (')[0]==a['name']); ap=a['ap']
    shown=str(ap) if isinstance(ap,int) else ' / '.join(str(v) for v in ap.values()) if 'min' not in ap else f"{ap['min']}–{ap['max']}"
    same('rules.json, '+a['name'],(r[1].replace(' each',''),r[2],r[3]),(shown,{2:'Both'}.get(len(a['modes']),{'dungeonCrawling':'Crawl','combat':'Combat'}[a['modes'][0]]),a['text']))
def pairs(p,names): return [tuple(r) for t in T[p] for r in t if len(r)==2 and r[0] in names]
same('rules.json, body parts',[(r[0],r[1]) for t in T['02'] for r in t if re.match(r'\d \w',r[0])],[(f"{b['roll']} {b['name']}",b['text']) for b in R['bodyParts']['table']])
for l,p,w in ((I['weaponTags'],'02','items.json, weapon tags'),(R['gm']['criticalFailures'],'03','rules.json, critical failures'),(R['gm']['situations'],'04','rules.json, situations'),(R['optionalRules'],'04','rules.json, optional rules'),(D['enemies']['rules'],'05','enemies.json, rules'),(D['enemies']['bossTraits'],'05','enemies.json, boss traits')):
    same(w,sorted(pairs(p,by(l))),sorted((x['name'],x['text']) for x in l))
same('rules.json, conditions',re.findall(r'☐ (\w+)',PAGE['01'].split('CONDITIONS')[1].split('\n')[0]),[c['name'] for c in R['conditions']])
same('rules.json, difficulties',[int(x) for x in re.search(r'(\d+) Easy · (\d+) Standard · (\d+) Hard · (\d+) Extreme',PAGE['02']).groups()],list(R['roll']['difficulty'].values()))
trap=dict(re.findall(r'(Minor|Serious|Deadly) (\d+d\d+)',PAGE['04'])); same('rules.json, traps',{k.lower():v for k,v in trap.items()},R['gm']['traps']['damage'])

# ---------- 5. enemies
N=D['enemies']; t=table('05','Enemy'); row={r[0]:r[1:] for r in t[1:]}; dash=lambda s:None if s=='–' else num(s)
for i,x in enumerate(N['tiers']):
    w='enemies.json, tier '+x['name']; same(w,t[0][i+1],x['name'])
    for label,levels in (('HP level 1–2','12'),('HP level 3–4','34'),('HP level 5','5')):
        for l in levels: same(f'{w}, HP at level {l}',dash(row[label][i]),x['hpByHeroLevel'].get(l))
    same(w+', damage',row['Damage'][i],x['damage']+(f" + {x['damageBonus']}" if x['damageBonus'] else ''))
    for k in ('Defense','Attack','AP','Threat'): same(f'{w}, {k}',num(row[k][i]),x[k.lower()])
    same(w+', Armor',abs(num(row['Armor'][i])),x['armor']); same(w+', initiative',2 if x['name'] in('Elite','Boss') and '+2 for Elites and Bosses' in everything else 0,x['initiative'])
th=table('05','Hero level'); same('enemies.json, threatPerHero',[[int(r[l]) for r in th[1:]] for l in range(1,6)],[[x[k] for k in('easy','normal','hard','rounds')] for x in N['threatPerHero']])
foes=[r for r in table('06','Enemy')[1:] if r[1]]; E=by(N['bestiary']); horrors=[r[0][:-2] for r in foes if r[0].endswith(' H')]; same('enemies.json, Horrors',horrors,[n for n,e in E.items() if e.get('horror')]); same('enemies.json, mindless',[r[0].removesuffix(' H') for r in foes if r[3].startswith('Mindless')],[n for n,e in E.items() if e.get('mindless')])  # Nightmare marks them with an H
for r in foes: r[0]=re.sub(' H$','',r[0])
same('enemies.json, bestiary',[r[0] for r in foes],list(E))
for r in foes:
    e=E.get(r[0])
    if e: same('enemies.json, '+r[0],(r[1],r[2].lower(),r[3]),(f"{e['tier'].capitalize()} · {e['threat']}",f"{e['weapon']} · {', '.join([e['weaponType'],*e['tags']])}".lower(),e['text']),'Check modifiers and limits too.')
same('enemies.json, twists',[(num(r[0]),r[1],r[2]) for r in table('06','d8')[1:]],[(x['roll'],x['name'],x['text']) for x in N['twists']])
same('enemies.json, encounters',[(num(r[0]),r[1],r[2]) for r in table('05','d12')[1:]],[(x['roll'],x['name'],x['text']) for x in N['encounters']])
ID=by(N['bestiary'],'id')
for x in N['encounters']+N['bossFights']:
    names=[]; total=0
    for g in x['enemies']:
        e=ID.get(g['enemy'])
        if not e: problems.append(f"enemies.json: {g['enemy']!r} is not in the bestiary"); continue
        total+=e['threat']*g['count']; n=e['name']; n=n if g['count']==1 else {'Wolf':'Wolves','Harpy':'Harpies','Marksman':'Marksmen','Moon wolf':'Moon wolves','Singing jellyfish':'Singing jellyfish','Cattle thief':'Cattle thieves','Peccary':'Peccaries','Little bogeyman':'Little bogeymen','Matinta Pereira':'Matintas Pereiras'}.get(n,n+'s'); names.append((f"{g['count']} " if g['count']>1 else '')+n)
    same('enemies.json, '+x.get('name','boss fight'),x['text'],' + '.join(names))
    if 'threat' in x: same('enemies.json, Threat of '+x['text'],total,x['threat'])
    elif not 10<=total<=12: problems.append(f"enemies.json: {x['name']} costs {total} Threat, not about 12")

# ---------- 6. every id that is used exists
ids={'ability':by(A['class']+A['universal'],'id'),'skill':by(S['skills'],'id'),'condition':by(R['conditions'],'id'),'weapon':by(I['weapons'],'id'),'armor':by(I['armor'],'id'),'consumable':by(I['consumables'],'id'),'utility':by(I['utility'],'id'),'tag':by(I['weaponTags'],'id'),'range':by(R['ranges'],'id'),'limit':by(R['limits'],'id'),'trait':by(N['bossTraits'],'id'),'special':by(I['specialBenefits'],'id'),'abilityRuling':by(A['class'],'id')}
KEYS={'conditions':'condition','ignoreConditions':'condition','ignoresConditions':'condition','removes':'condition','skills':'skill','skill':'skill','per':'limit','range':'range','bossTraits':'trait','tags':'tag','repeats':'ability','abilities':'ability','ability':'abilityRuling'}
def refs(o,f):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in KEYS and not isinstance(v,dict) and v is not None:
                for x in (v if isinstance(v,list) else [v]):
                    if isinstance(x,str) and x not in ids[KEYS[k]]: problems.append(f'{f}.json: {x!r} is not a known {KEYS[k]}')
            refs(v,f)
    elif isinstance(o,list):
        for x in o: refs(x,f)
for f in ('rules','abilities','items','enemies'): refs(D[f],f)
for e in N['bestiary']:
    x=e.get('summons',{}).get('enemy')
    if x and x not in ID: problems.append(f"enemies.json, {e['name']}: {x!r} is not in the bestiary")
    if e['tier'] not in by(N['tiers'],'id'): problems.append(f"enemies.json, {e['name']}: {e['tier']!r} is not a tier")

# ---------- 7. the ten heroes, calculated from the data alone. An app can calculate its sheet the same way.
TRAIN={t['id']:t['bonus'] for t in S['training']}; FORMULA={f['id']:f['formula'] for f in S['fields'] if f['type']=='formula'}
def calc(formula,v):
    x=re.sub(r'\b(bonus|skills)\.(\w+)',lambda m:str(v[m.group(1)].get(m.group(2),0)),formula); return eval(x,{'__builtins__':{},'min':min,'max':max},v)
def hero(h):
    L=h['level']; at={a:0 for a in('body','reflex','mind','social')}; at.update(h['start']['attributes']); tr={s:'untrained' for s in ids['skill']}; types=[]
    if sum(h['start']['attributes'].values())!=R['heroCreation']['attributes']['points'] or len(h['start']['trained'])!=R['heroCreation']['skills']['trained']: problems.append(f"heroes.json, {h['name']}: wrong start")
    for s in h['start']['trained']: tr[s]='trained'
    picks=[ids['ability'][i] for i in h['classAbilities']]+[ids['ability'][p['id']] for p in h['universalAbilities']]
    if [p['level'] for p in picks]!=list(range(1,L+1))*2: problems.append(f"heroes.json, {h['name']}: not one ability per level")
    for p in h['universalAbilities']:
        c=ids['ability'][p['id']].get('choose')
        if not c: continue
        if c['what']=='attribute': at[p['choice']]+=1
        elif c['what']=='skill':
            if tr[p['choice']]!=c['from']: problems.append(f"heroes.json, {h['name']}: {p['choice']} is not {c['from']}")
            tr[p['choice']]=c['to']
        else: types.append(p['choice'])
    g=h['gear']; worn=[ids['armor'][g['armor']]]+([ids['armor']['shield']] if g['shield'] else []); bonus={}; skills={s:TRAIN[t] for s,t in tr.items()}
    for m in [m for x in picks+worn for m in x.get('modifiers',[])]:
        d,k=(skills,m['stat'][7:]) if m['stat'].startswith('skills.') else (bonus,m['stat']); d[k]=d.get(k,0)+m['add']
    v={**at,'level':L,'bonus':bonus,'skills':skills}; out={'attributes':at,**{k:calc(FORMULA[k],v) for k in('defense','armor','maxHp','dodge','initiative','firstAid')}}; atk=[]
    for p in picks:
        if 'attack' in p: a=p['attack']; atk.append({'id':p['id'],'ap':p['ap'],'toHit':at[a['attribute']]+skills[a['skill']],'damage':a['damage'],'damageBonus':a['damageBonus']+at[a['attribute']],'range':p['range'],'aimMax':a['aimMax'],'critFrom':a['critFrom']})
    for x in g['weapons']:
        w=ids['weapon'][x['id']]; more=types.count(w['type']); atk.append({'id':w['id'],'ap':w['ap'],'toHit':at[w['attribute']]+skills[w['skill']]+more,'damage':w['damage'],'damageBonus':w['damageBonus']+at[w['attribute']]+more,'range':w['range'],'aimMax':w['aimMax'],'critFrom':w['critFrom']})
        if g['shield'] and not w['withShield']: problems.append(f"heroes.json, {h['name']}: {w['name']} doesn't work with a shield")
    if sum(ids['weapon'][x['id']]['slots'] for x in g['weapons'])!=2 or len(g['utility'])>5 or len(g['consumables'])>3: problems.append(f"heroes.json, {h['name']}: carries too much")
    for k,l in (('utility',g['utility']),('consumable',g['consumables']),('special',[x['special'] for x in g['weapons'] if 'special' in x])):
        for x in l:
            if x not in ids[k]: problems.append(f"heroes.json, {h['name']}: {x!r} is not a known {k}")
    return {**out,'attacks':atk}
sign=lambda n:f'+{n}' if n>0 else '0'
for h in D['heroes']['heroes']:
    e=h['expected']; same(f"heroes.json, {h['name']} calculated",e,hero(h),'(page = expected)')
    card=PAGE['07' if h['level']==1 else '08'].split(f"### LEVEL {h['level']} · {h['name']} · ")[1].split('\n### LEVEL')[0]; a=e['attributes']
    want=f"Body {sign(a['body'])} · Reflex {sign(a['reflex'])} · Mind {sign(a['mind'])} · Social {sign(a['social'])} · Defense {e['defense']} · Armor −{e['armor']} · Dodge {sign(e['dodge'])} · HP now · max {e['maxHp']} · Initiative {sign(e['initiative'])} · First Aid {sign(e['firstAid'])}"
    if want not in plain(card): problems.append(f"heroes.json, {h['name']}: the printed card doesn't show {want!r}")
    for x in e['attacks']:
        n=(ids['weapon'].get(x['id']) or ids['ability'][x['id']])['name']; hit='1d20'+(f" + {x['toHit']}" if x['toHit'] else ''); dm=x['damage']+(f" + {x['damageBonus']}" if x['damageBonus'] else '')
        find=lambda n: re.search(r'\| '+re.escape(n)+r'[^|]*\|(.+?)\|\n',card.replace('**','').replace('*',''))
        row=find(n) or find(n.split()[-1].capitalize())  # a card can shorten Walking cane to Cane
        if row: same(f"heroes.json, {h['name']}, {n}",plain(row.group(1)),f"{x['ap']} | {hit} | {dm} | {x['range'].capitalize()} | {x['aimMax']}"); same(f"heroes.json, {h['name']}, {n} critFrom",20-x['aimMax'],x['critFrom'])
        elif n.lower() not in card: problems.append(f"heroes.json, {h['name']}: {n} is not on the printed card")

# ---------- 8. version
page=re.search(r'>v(\d[\d.]*)</span>',open(f"{ROOT}/design/{FIRST[SETTING] if SETTING else ''}Main.dc.html",encoding='utf-8').read()).group(1); log=re.search(r'^## v([\d.]+)',open(ROOT+'/CHANGELOG.md',encoding='utf-8').read(),re.M).group(1)
same('system.json, version',page,D['system']['version']); same('CHANGELOG.md, newest version',page,log)
for f in FILES:
    if open(f'{ROOT}/data/{f}.json',encoding='utf-8').read()!=dump(D[f])+'\n': problems.append(f'{f}.json: run "python3 tools/check_data.py --format" to restore the layout')
if not SETTING:
    for s in SETTINGS:
        f=f'{ROOT}/data/settings/{s}.json'
        if open(f,encoding='utf-8').read()!=dump(json.load(open(f,encoding='utf-8')))+'\n': problems.append(f'{s}.json: run "python3 tools/check_data.py --format" to restore the layout')
# ---------- 9. the missions and the list of sections, written from the pages by missions.py and sections.py
if not SETTING:
    import missions,sections
    problems+=missions.compare(); same('system.json, missions',{s:f'missions/{s}.json' for s in missions.PAGES},D['system']['missions'])
    problems+=sections.compare(); same('system.json, sections',{s:f'sections/{s}.json' for s in missions.PAGES},D['system']['sections'])
if SETTING: problems=[p for p in problems if 'to restore the layout' not in p]
if problems: print(f'{SETTING or "Medieval"}: '+f'{len(problems)} problems:\n- '+'\n- '.join(problems)); sys.exit(1)
print(f"{SETTING or 'Medieval'}: OK. The data matches the pages of v{page}: {texts} texts, {cells} abilities, {len(I['weapons'])} weapons, {len(I['consumables'])} consumables, {len(E)} enemies, and all {len(D['heroes']['heroes'])} heroes calculate to their printed cards.")
if not SETTING: sys.exit(max((subprocess.run([sys.executable,__file__,'--setting',s]).returncode for s in SETTINGS),default=0))
