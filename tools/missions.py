#!/usr/bin/env python3
"""Writes data/missions, the First Mission and First Playtest of every setting as data, from the pages (the text copies in rules/, and design/ for the names of the zones).
Never change those files by hand: change the page, run rules_text.py and then this script. It stops if a page has something it doesn't know, or if a sentence of the page would be lost.
Usage: python3 tools/missions.py           write the files
       python3 tools/missions.py --check   only compare them with the pages (check_data.py does this too)"""
import json,os,re,sys
from layout import dump
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES={'medieval':'','cyberpunk':'Cyber','wild-west':'West','buccaneering':'Pirate','outer-space':'Space','folclore':'Folk','nightmare':'Night'}  # how the pages of a setting start in design
MODES={'Role Play':'rolePlay','Dungeon Crawling':'dungeonCrawling','Combat':'combat'}
ROLES={'leader':'orcWarrior','brute':'orcWarrior','shooter':'archer','minion':'goblin'}  # whose numbers each fighter has. The script compares them with the page
load=lambda f:json.load(open(f'{ROOT}/data/{f}.json',encoding='utf-8'))
def plain(s): return re.sub(r'\s+',' ',s.replace('**','').replace('*','').replace('\u00a0',' ')).strip()
def camel(s): w=re.findall(r"\w+",s.replace("'",'')); return w[0].lower()+''.join(x.capitalize() for x in w[1:])
class Page:
    """The lines of one page. Every line must be taken by somebody."""
    def __init__(self,setting,file):
        self.where=f'{setting}, {file}'; d=ROOT+'/rules/'+('' if setting=='medieval' else setting+'/')
        self.lines=[l.strip() for l in open(d+file+'.md',encoding='utf-8') if l.strip()]
    def need(self,ok,what):
        if not ok: raise SystemExit(f'missions.py: {self.where}: {what}')
        return ok
    def find(self,rx,text,what=None): return self.need(re.search(rx,text),f'{what or rx!r} is not in {text!r}')
    def cut(self,start,end=None):
        """The lines from the one that starts with `start` up to the one that starts with `end`, taken from the page."""
        a=next((i for i,l in enumerate(self.lines) if l.startswith(start)),None); self.need(a is not None,f'{start!r} is missing')
        b=next((i for i,l in enumerate(self.lines) if i>a and end and l.startswith(end)),len(self.lines)); self.need(not end or b<len(self.lines),f'{end!r} is missing')
        out=self.lines[a:b]; del self.lines[a:b]; return out
    def take(self,lines,rx,what=None):
        """Takes the one line that matches, and gives the match."""
        hits=[(l,m) for l in lines for m in [re.search(rx,l)] if m]; self.need(len(hits)==1,f'{len(hits)} lines match {what or rx!r}, not 1'); lines.remove(hits[0][0]); return hits[0][1]
    def table(self,lines,first):
        a=next((i for i,l in enumerate(lines) if l.startswith('| '+first)),None); self.need(a is not None,f'the table {first!r} is missing'); b=a
        while b<len(lines) and lines[b].startswith('|') and not (b>a and lines[b+1:] and lines[b+1].startswith('|--')): b+=1  # two tables can follow each other
        rows=[[plain(c) for c in l.split('|')[1:-1]] for l in lines[a:b] if not re.fullmatch(r'[|\-]+',l)]; del lines[a:b]; return rows
def boxes(page,setting,n):
    """The zones drawn on a page: name and small text."""
    h=open(f'{ROOT}/design/{PAGES[setting]}Compendium{n}.dc.html',encoding='utf-8').read()
    return [{'id':camel(a),'name':a,'text':b} for a,b in re.findall(r'<p style="font-weight: 700">([^<]+)</p><p style="font-size: 9.5px; [^"]+">([^<]+)</p>',h.replace('&amp;','&'))]
def mission(setting):
    X=load('settings/'+setting) if setting!='medieval' else None; E=load('enemies'); I=load('items'); sheet=load('sheet')['hero']['skills']; name=lambda main,own:{**{x['id']:x['name'] for x in main},**{x['id']:x['name'] for x in own or [] if 'name' in x}}
    foes=name(E['bestiary'],X and X['enemies']['bestiary']); potions=name(I['consumables'],X and X['items'].get('consumables')); SKILL={s['name']:s for s in sheet}
    P=Page(setting,'09-first-mission'); need,find,take=P.need,P.find,P.take
    def roll(text):
        m=find(r'(Body|Reflex|Mind|Social) \+ (.+?) \*?vs (\d+)',text,'a roll'); skills=[need(SKILL.get(s),f'{s!r} is not a skill') for s in m[2].split(' or ')]
        need(all(s['attribute']==m[1].lower() for s in skills),f'wrong attribute in {text!r}'); return {'attribute':m[1].lower(),'skills':[s['id'] for s in skills],'difficulty':int(m[3])}
    def zones(lines,drawn):
        l=next((l for l in lines if ' · → · ' in l),''); need(l==' · → · '.join(f"{z['name']} {z['text']}" for z in drawn),f'the zones in design are not the ones in {l!r}'); lines.remove(l); return drawn
    def quote(lines): return plain(take(lines,r'^\*\*Read aloud\*\* “(.+)”$')[1])
    def labelled(lines,rx): m=take(lines,rf'^\*\*({rx})\*\* ?(.+)$'); return {'text':plain(m[1]+' '+m[2])}
    drawn=boxes(P,setting,3); need(len(drawn)==7,f'{len(drawn)} zones are drawn, not 7')

    # ---------- the page's head and story
    head=P.cut('# ','## '); intro=need([l for l in head if l.startswith('GM ONLY')],'GM ONLY is missing')[0]; m=find(r'Level (\d) · (\d)–(\d) heroes',intro)
    story=P.cut('## ','### 1'); o={'id':'firstMission','setting':setting,'name':story.pop(0)[3:],'tagline':plain(story.pop(0)),'gmOnly':True,'heroLevel':int(m[1]),'heroes':{'min':int(m[2]),'max':int(m[3])},'text':plain(intro),'readAloud':quote(story),'truth':labelled(story,"What's really going on:")}
    o['path']=[{**z,**({'round':int(r[1])} if (r:=re.search(r'round (\d)',z['text'])) else {})} for z in zones(story,drawn[:4])]; need([z.get('round') for z in o['path']]==[None,1,2,3],'the path is not scene 1 and three rounds'); need(not story,f'unknown text: {story}')
    def scene(n,end):
        lines=P.cut(f'### {n} · ',end); title,mode=lines.pop(0).split(' · ')[1:]; return lines,{'name':title,'mode':MODES[mode],'readAloud':quote(lines)}

    # ---------- 1: one roll
    lines,s1=scene(1,'### 2'); s1['options']=[]
    for l in [l for l in lines if l.startswith('- ')]:
        lines.remove(l); x={'text':plain(l[2:])}
        if ' + ' in l: x.update(roll(l))
        else: x['difficulty']=int(find(r'vs (\d+)',l)[1])
        if 'Advantage with' in l: x['advantageWith']=plain(find(r'Advantage with (.+?) \(',l)[1])
        s1['options'].append(x)
    need(len(s1['options'])==4,'scene 1 needs four options')
    s1['success']=labelled(lines,'Success:'); s1['fail']=labelled(lines,'Fail:'); s1['notes']=[plain(l) for l in lines]

    # ---------- 2: as many successes as heroes, before the third round ends
    lines,s2=scene(2,'### 3'); body=' '.join(lines); s2['startText']=find(r'(?:heroes|They) start ((?:in|at|one) .+?)\.',body)[1]; s2['ap']=int(find(r'Each round they get (\d) AP',body)[1]); s2['rounds']=3
    if 'difficult terrain' in body: s2['difficultTerrain']=True
    goal=take(lines,r'^\*\*(To .+?:)\*\* (as many successes as heroes, over all rounds, from (.+?)\. (\d) AP, any skill that fits, vs (\d+): (.+?)\. .+)$','the goal of scene 2')
    ways=[{'text':re.sub(r'^,? ?(or )?','',a),'skill':need(SKILL.get(k),f'{k!r} is not a skill')['id']} for a,k in re.findall(r'(.+?) \(([A-Z][^)]+)\)',goal[6])]; need(len(ways)>=4,'scene 2 needs its skills')
    s2['goal']={'text':plain(goal[1]+' '+goal[2]),'successes':'heroes','from':goal[3],'ap':int(goal[4]),'difficulty':int(goal[5]),'ways':ways}
    c=take(lines,r'^\*\*(.+?)\*\* · (☐+) · (.*costs one\.) Roll 1d4:$','the counter'); losses=take(lines,r'^\*\*1\*\* .+ · \*\*4\*\* ','the 1d4 list').string
    o['counter']={'id':'counter','name':c[1],'start':len(c[2]),'text':c[3],'die':'1d4','losses':[{'roll':int(a),'text':plain(b)} for a,b in re.findall(r'\*\*(\d)\*\* (.+?)(?= · \*\*|$)',losses)]}; need(len(o['counter']['losses'])==4,'the 1d4 list needs 4 entries')
    s2['example']=labelled(lines,'Example turn:'); s2['notes']=[plain(l) for l in lines]

    # ---------- 3: the fight
    lines,s3=scene(3,'## How did it go'); s3['zones']=zones(lines,drawn[4:]); need('cover' in s3['zones'][0]['text'],'the first zone has no cover'); s3['zones'][0]['cover']=True; s3['heroesStart']=s3['zones'][0]['id']
    groups=P.table(lines,'Heroes'); rows=P.table(lines,'Enemy'); fighters=[(n,r) for r in rows[1:] for n in r[0].split(', ')]; need(len(fighters)==4,f'{len(fighters)} fighters, not 4')
    F=[]; tier={t['id']:t for t in E['tiers']}; best={e['id']:e for e in E['bestiary']}
    for role,(n,r) in zip(ROLES,fighters):
        e=best[ROLES[role]]; t=tier[e['tier']]; want=[str(t['hpByHeroLevel']['1']),str(t['defense']),f"+{t['attack']}",t['damage'],str(t['ap'])]; need(r[1:6]==want,f"{n} has {r[1:6]}, but {e['name']} has {want}")
        w=find(r'^(.+?), (\d) AP(?:, (Short|Medium|Long) range)?, Aim (\d)\. (.+)$',r[6]); F.append({'id':role,'name':n,'numbersOf':e['id'],'zone':s3['zones'][2 if role=='shooter' else 1]['id'],'hp':int(r[1]),'defense':int(r[2]),'attack':int(r[3]),'damage':r[4],'ap':int(r[5]),'weapon':w[1],'attackAp':int(w[2]),'range':(w[3] or 'adjacent').lower(),'aimMax':int(w[4]),'text':w[5]})
    s3['fighters']=F; s3['groups']=[]; singular=lambda s:re.sub('ies$','y',s) if s.endswith('ies') else s.removesuffix('s')
    def fighter(n): return need(next((f['id'] for f in F if f['name']==n or f['name'].endswith(' '+n.lower())),None),f'{n!r} is not in the table of enemies')
    for r in groups[1:]:
        for d,cell in zip(('easy','normal'),r[1:]):
            g=[(re.fullmatch(r'(\d) (.+)',x),x) for x in cell.split(', ')]; s3['groups'].append({'heroes':int(r[0]),'difficulty':d,'enemies':[{'fighter':fighter(singular(m[2]) if m else x),'count':int(m[1]) if m else 1} for m,x in g],'text':cell})
    need([(g['heroes'],g['difficulty']) for g in s3['groups']]==[(h,d) for h in(3,4,5) for d in('easy','normal')],'a group is missing')
    s=labelled(lines,'Surprise:.*?|Surprise:'); parts=s['text'].split(' Horrors: '); find('Reflex \\+ Stealth vs 10',s['text']); find('half',s['text']); s3['surprise']={'text':plain(parts[0]),'onlyAfter':'success','attribute':'reflex','skills':['stealth'],'difficulty':10,'needs':'half'}
    if len(parts)>1:
        s3['horrors']={'text':parts[1]}
        for f in F:
            if re.search(rf"\b{f['name'].split()[-1].lower()}s?\b",parts[1]): f['horror']=True
        need(sum('horror' in f for f in F)==2,'the Horrors are not two of the fighters')
    t=labelled(lines,r'[^*]+ (?:is|are) a weapon:'); find(r'\(2 AP, Short range\), .+: 1d4 damage or Prone',t['text']); s3['throw']={**t,'ap':2,'range':'short',**roll(t['text']),'damage':'1d4','orCondition':'prone','costsCounter':1}
    s3['tactics']=labelled(lines,'How they fight:'); w=labelled(lines,r'[^*]*\b(?:want|wants) [^*]+\.'); x=w['text']; ap=re.search(r'\((\d) AP(?: to grab it, (\d) to offer it)?\), Social',x); need(ap,f'no AP cost in {x!r}'); find(r'the fight is over',x); find(r'(Both (uses|plans) cost|or an offer costs one)',x)
    s3['peacefulEnd']={**w,'ap':int(ap[1])+int(ap[2] or 0),**roll(x[ap.start():]),'costsCounter':1}
    hp=take(lines,r'^\*\*HP now\*\* · (.+)$')[1].split(' · '); need([int(x) for x in hp[1::2]]==[f['hp'] for f in F],'HP now is not the HP of the table'); s3['notes']=[plain(l) for l in lines]
    o['scenes']={s['mode']:s for s in (s1,s2,s3)}

    # ---------- the end
    end=P.cut('## How did it go'); end.pop(0); o['resultsTitle']=plain(end.pop(0)); o['results']=[]
    for label,text in P.table(end,' ')[1:]:
        n=[int(x) for x in re.findall(r'\d',label)]; r={'min':min(n),'max':max(n),'name':label,'text':text}; g=[i for i,p in potions.items() if p in text]; need(len(g)<=1,f'two items in {text!r}')
        if g: r['givesEachHero']=g[0]
        o['results'].append(r)
    need([(r['min'],r['max']) for r in o['results']]==[(5,5),(3,4),(1,2),(0,0)],'the results do not go from 5 to 0')
    end.remove('### Reward'); v=labelled(end,'With Veteran Heroes:'); w=find(r'(?:is|fights like|fights as) an? (.+?) \(Bestiary\), with two .+? and (?:the|an?) ',v['text']); lead=need([i for i,n in foes.items() if n==w[1]],f'{w[1]!r} is not in the bestiary')[0]
    o['reward']={'coins':int(find(r'(\d+)',end[0])[1]),'text':plain(end.pop(0)),'favor':plain(end.pop(0))}; need(not end,f'unknown text: {end}')
    o['veterans']={**v,'difficulty':int(find(r'roll vs (\d+) instead',v['text'])[1]),'leaderNumbersOf':lead,'enemies':[{'fighter':'leader','count':1},{'fighter':'brute','count':2},{'fighter':'shooter','count':1}]}
    need(not P.lines,f'unknown text: {P.lines}'); o['playtest']=playtest(setting); return o
def playtest(setting):
    P=Page(setting,'10-first-playtest'); head=P.cut('# ','## '); ex=P.cut('## One round','## Playtest sheet'); drawn=boxes(P,setting,4); P.need(len(drawn)==3,'the example needs 3 zones')
    ex.pop(0); title=plain(ex.pop(0)); rows=P.table(ex,'Turn'); line=P.take(ex,' · → · ').string; P.need(line==' · → · '.join(f"{z['name']} {z['text']}" for z in drawn),'the zones in design are not the ones of the example')
    sheet=P.cut('## Playtest sheet','### After'); ask=P.table(sheet,'While you play'); after=P.cut('### After'); again=next(i for i,l in enumerate(after) if l.startswith('**Play again'))
    return {'text':plain(head[-1]),'example':{'name':title,'text':' '.join(plain(l) for l in ex),'zones':drawn,'turns':[{'who':re.sub(r'^\d\. ','',r[0]),'initiative':int(r[1]),'apSpent':r[2].count('●'),'text':r[3]} for r in rows[1:]]},
            'sheet':[{'name':r[0],**({'expected':r[2]} if r[2] else {})} for r in ask[1:]],'questions':after[1:again],'notes':[plain(after[-1])]}
def files(): return {s:dump(mission(s))+'\n' for s in PAGES}
def compare():
    """What is different between the files and the pages: a list of problems."""
    out=[]
    for s,new in files().items():
        f=f'{ROOT}/data/missions/{s}.json'
        if not os.path.exists(f) or open(f,encoding='utf-8').read()!=new: out.append(f'missions/{s}.json does not say the same as the pages: run "python3 tools/missions.py"')
    return out
if __name__=='__main__':
    if any(a in('-h','--help') for a in sys.argv[1:]): print(__doc__)
    elif '--check' in sys.argv: p=compare(); print('\n'.join(p) or 'missions: OK'); sys.exit(bool(p))
    else:
        os.makedirs(ROOT+'/data/missions',exist_ok=True); new=files()
        for s,t in new.items(): open(f'{ROOT}/data/missions/{s}.json','w',encoding='utf-8').write(t)
        print(f'{len(new)} missions written in data/missions')
