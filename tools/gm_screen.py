#!/usr/bin/env python3
"""Makes the GM Screen PDF of every setting in pdf/: four pages for the GM, the art from covers/<setting>-gm-screen.jpg on their backs, and a page on how to build it. It stops if a page is too long.
The enemies, encounters, loot and prices come from data/, the setting's colors from design/. The core rules are typed in here, in short: if a core rule changes, change it here too.
Usage: python3 tools/gm_screen.py [output folder] [setting, like Wild-West]"""
import json,os,re,shutil,sys,tempfile
from playwright.sync_api import sync_playwright
from pypdf import PdfReader,PdfWriter
from build_pdf import ROOT,SETTINGS,browser
A=f'file://{ROOT}/design/assets/'; HERE=os.path.dirname(os.path.abspath(__file__))
def load(slug):
    """The data, with the names and texts of a setting in place of the ones of the same id, roll or place in the list"""
    E,I=(json.load(open(f'{ROOT}/data/{f}.json',encoding='utf-8')) for f in ('enemies','items'))
    if slug=='medieval': return E,I,None
    X=json.load(open(f'{ROOT}/data/settings/{slug}.json',encoding='utf-8'))
    for D,o in ((E,X['enemies']),(I,X['items'])):
        for name,new in o.items():
            key=next((k for k in ('id','roll') if k in new[0]),None)
            for i,x in enumerate(new): (D[name][i] if key is None else next(y for y in D[name] if y[key]==x[key])).update(x)
    return E,I,X.get('sanity')
def build(setting):
    FIRST=SETTINGS.get(setting,''); SET=setting.replace('-',' '); E,I,sanity=load(setting.lower()); VER='v'+json.load(open(ROOT+'/data/system.json'))['version']
    COL,PALE=re.search(r'\.mod\{--m:(#\w+);--mp:(#\w+)',open(f'{ROOT}/design/{FIRST}Main.dc.html',encoding='utf-8').read()).groups()
    CSS='''@font-face{font-family:SG;font-weight:700;src:url(%sSpaceGrotesk_700Bold.ttf)}@font-face{font-family:IN;font-weight:400;src:url(%sInter_400Regular.ttf)}@font-face{font-family:IN;font-weight:700;src:url(%sInter_700Bold.ttf)}
    @page{size:794px 1123px;margin:0}html,body{margin:0}*{box-sizing:border-box}
    .p{width:794px;height:1123px;padding:22px 34px 24px;display:flex;flex-direction:column;justify-content:space-between;font:400 13px/1.32 IN;color:#01132D;background:#fff;overflow:hidden}
    p{margin:0}h2{font:700 15px/1.2 SG;letter-spacing:.03em;text-transform:uppercase;margin:0 0 4px;padding-bottom:2px;border-bottom:2.5px solid #007AFA;display:flex;justify-content:space-between;align-items:baseline;gap:10px}
    h2 span{font:400 11.5px IN;letter-spacing:0;text-transform:none;color:#50678A}
    header{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:4px solid #01132D;padding-bottom:6px}header img{height:28px;display:block}header>p{font:700 23px/1 SG;color:#007AFA}
    .v{display:flex;align-items:flex-end;gap:6px}.v i{font:700 10px/1.2 SG;letter-spacing:.05em;color:#50678A;border:1.2px solid #50678A;border-radius:3px;padding:1px 5px;text-transform:uppercase}.v i.c{background:#01132D;color:#fff;border-color:#01132D}.v i.l{text-transform:none}
    table{width:100%%;border-collapse:separate;border-spacing:0}td,th{text-align:left;vertical-align:top;padding:2.6px 6px;border-bottom:1px solid #C9D6EA}td+td,th+td{border-left:1px solid #C9D6EA}
    tbody th{background:#E8F1FF;font-weight:700;white-space:nowrap}thead th{font:700 12px SG;letter-spacing:.03em;text-transform:uppercase;background:#01132D;color:#fff;border:0}tr:last-child>*{border-bottom:0}
    .g{display:grid;gap:18px}.two{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.b{background:#E8F1FF;border-radius:3px;padding:5px 9px}
    .hero{background:#01132D;color:#fff;border-radius:3px;padding:9px 14px;display:flex;justify-content:space-between;align-items:center;gap:14px}.hero .f{white-space:nowrap;font:700 19px/1.1 SG;color:#FFB020}
    .d{display:flex;gap:16px}.d div{text-align:center;font-size:11.5px}.d b{display:block;font:700 24px/1 SG;color:#fff}
    .s>*+*{margin-top:5px}.nw{white-space:nowrap}.r{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;text-align:center}.r p{background:#E8F1FF;border-radius:3px;padding:3px}
    .mod{outline:2.5px solid %s;outline-offset:5px;border-radius:2px;position:relative}.mod h2{border-color:%s}.mod thead th{background:%s;color:#01132D}.mod tbody th{background:%s}.mod .b{background:%s}
    .tab{position:absolute;left:calc(100%% + 6px);top:14px;width:17px;height:%dpx;background:%s;font:700 10.5px/17px SG;letter-spacing:.08em;text-transform:uppercase;writing-mode:vertical-rl;text-align:center;border-radius:0 4px 4px 0}
    .bst{font-size:12px;line-height:1.22}.bst td,.bst th{padding:1.6px 6px}.bst tr.t td{background:#01132D;color:#fff;border:0;padding:1.5px 6px}.bst tr.t b{font:700 12px SG;letter-spacing:.03em;text-transform:uppercase;color:%s}.bst tr.t div{display:flex;justify-content:space-between}.sm{font-size:12px;line-height:1.28}.sm h2,.mod h2{margin-bottom:3px;font-size:14px}.mod .s>*+*{margin-top:3px}.h{font:700 9px/1 SG;background:#01132D;color:#fff;border-radius:3px;padding:0 3px}.note{font-size:12px;line-height:1.24}
.c1{line-height:1.27}.c1 td,.c1 th{padding-top:1.9px;padding-bottom:1.9px}.c1 .bst td,.c1 .bst th{padding-top:1.3px;padding-bottom:1.3px}.c1 .bst{line-height:1.19}
.c2{font-size:12.6px}.c2 .bst,.c2 .sm,.c2 .note{font-size:11.7px}.c3{font-size:12.2px;line-height:1.24}.c3 .bst,.c3 .sm,.c3 .note{font-size:11.4px;line-height:1.17}
    '''%(A,A,A,COL,COL,COL,PALE,PALE,max(90,len(SET)*9+14),COL,COL)
    def page(title,body,tags): return f'<!doctype html><meta charset=utf-8><style>{CSS}</style><div class=p><header><div class=v><img src="{A}logo.png"><i class=l>{VER}</i>{tags}</div><p>GM Screen · {title}</p></header>{body}</div>'
    CORE='<i class=c>Core</i>'; MOD=f'<i style="background:{COL};border-color:{COL};color:#01132D">{SET}</i>'
    def tb(rows,head=None,w=None): 
        h='<thead><tr>'+''.join(f'<th{f" style=width:{x}" if x else ""}>{c}</th>' for c,x in zip(head,w or ['']*9))+'</tr></thead>' if head else ''
        return f'<table>{h}<tbody>'+''.join('<tr><th>'+r[0]+'</th>'+''.join(f'<td>{c}</td>' for c in r[1:])+'</tr>' for r in rows)+'</tbody></table>'
    def sec(t,n,b,c=''): return f'<section class="s {c}"><h2>{t}<span>{n}</span></h2>{b}</section>'

    THREAT=tb([[str(x['heroLevel']),str(x['easy']),str(x['normal']),str(x['hard']),str(x['rounds'])] for x in E['threatPerHero']],['Level','Easy','Normal','Hard','Rounds'])+'<p>4 heroes at level 1, Normal: 4 × 3 = 12 Threat. Rounds: how long a Normal fight lasts.</p>'
    rolls=page('Rolls & Rulings','<div class=hero><div><p class=f>1d20 + Attribute + Skill ≥ Difficulty</p><p style="margin-top:4px">Not sure? Use 10. A quick ruling beats a long search.</p></div><div class=d><div><b>5</b>Easy</div><div><b>10</b>Standard</div><div><b>15</b>Hard</div><div><b>20</b>Extreme</div></div></div>'
    +sec('Do they roll?','',tb([['No roll','Object Interaction, 2 AP','No risk: open, grab, press, switch weapon'],['Roll','Use Skill, 2 AP','Risk or doubt: hack, climb, treat, pick a lock'],['Advantage','Two d20, keep the best','Something clearly helps. Hero Moment: 1/session, before the roll'],['Disadvantage','Two d20, keep the worst','Something clearly hurts. One of each cancels out, and they never stack']]))
    +'<div class="g two">'+sec('Which skill?','The Player Picks, You Can Veto',tb([['Body','Athletics, Force, Grappling, Melee Attack, Resistance'],['Reflex','Acrobatics, Dodge, Riding / Driving / Piloting, Ranged Attack, Sleight of Hand, Stealth'],['Mind','Awareness, Crafting, Knowledge, Medicine, Survival, Technology'],['Social','Deception, Insight, Leadership, Performance, Persuasion, Streetwise']])+'<p>Trained +2 · Expert +4 · Master +6</p>')
    +sec('Example rolls','',tb([['Climb a rough wall','Athletics','10'],['Recall an old story','Knowledge','10'],['Find a secret seller','Streetwise','10'],['Pick a lock (right tool)','Sleight of Hand','15'],['Spot an ambush','Awareness','15'],['Talk a guard down','Persuasion','15'],['Lie to an official','Deception','vs Insight']])+'<p>Both sides act? Both roll, the higher total wins and ties go to the defender. Enemies roll 1d20 + Attack.</p>')+'</div>'
    +'<div class="g two">'+sec('If the roll fails','Name The Risk First',tb([['Pick one','It costs time · it makes noise · a tool breaks · it works, with a complication'],['Retry','Only with a new approach']]))
    +sec('Natural 1 and natural 20','',tb([['20','A skill roll works, plus a small bonus'],['1 · Movement','Trips or falls prone'],['1 · Social','Offends or confuses the target'],['1 · Technology','Malfunction, or trips an alarm']]))+'</div>'
    +sec('Tricky moments','',tb([['Surprise','An unaware side skips its first turn, reactions included. Sneaking up doesn’t make you Hidden.'],['Group rolls','Everyone rolls. If at least half succeed, the whole group does.'],['Grappling','3 AP, 1d20 + Body + Grappling vs Defense. On a hit, the target can’t change zones and has Disadvantage to attack anyone else. Break free: 2 AP and an opposed roll.'],['Cover or smoke','Covers the whole zone: ranged attacks from other zones have Disadvantage. Full cover: can’t be targeted.'],['Zones','A few that matter: rooms, rooftops, cover. Climbing or swimming may need a Body roll, darkness Awareness. Nobody gets past a hero who holds a door.'],['Locked door','Object Interaction or a roll first. Breaking it: 3 AP, Body + Force vs 10 (sturdy: 15).'],['Traps & hazards','Minor 1d6 · Serious 2d6 · Deadly 3d6. Levels 3–4: +1d6. Level 5: +2d6. A good Reflex or Body roll halves it.'],['Downed heroes','Most enemies ignore them, unless cruel, desperate or monstrous. If every hero is down, the mission fails.'],['Analyze','Always give a fact that matters in this fight: cracked armor, a weak spot, a hidden route.']]))
    +'<div class="g two">'+sec('Which mode?','Switch When The Situation Changes',tb([['Role Play','No turns, abilities cost no AP'],['Dungeon Crawling','AP turns, but no enemy is taking turns'],['Combat','Everyone rolls Initiative']]))
    +sec('Rest','',tb([['Short rest','About 10 safe minutes: heal half your max HP, once between each pair of fights'],['Between missions','Full heal, conditions and injuries clear']]))+'</div>',CORE)

    combat=page('Combat','<div class=hero><p class=f>5 AP per round</p><p>Refills on your turn. Spare AP pays for reactions.</p><p><b>Initiative:</b> 1d20 + Mind, highest first, heroes win ties. Enemies: 1d20 each, Elites and Bosses +2.</p></div>'
    +'<div class=g style="grid-template-columns:minmax(0,1.2fr) minmax(0,1fr)">'+sec('Actions','',tb([['Move','0 / 2','In your zone / to the next'],['Object Interaction','2','No roll: open, grab, switch'],['Use Skill','2','Risky, needs a roll'],['Use Consumable','2','You, Adjacent ally or thrown'],['Damage Object','3','Body + Force vs 10, sturdy 15'],['Attack L / M / H','<span class=nw>2 / 3 / 3</span>','As often as AP allows'],['Aim','<span class=nw>1 each</span>','+1 crit range, next attack'],['Analyze','2','1d20 + Mind + Awareness'],['Morale Action','1–3','Social + Leadership or Persuasion'],['Reload','1','A weapon that needs it']],['Action','AP','What it does'],['','','52%'])+'<p><b>Max Aim:</b> Light 3 · Medium 2 · Heavy 1, for the next attack this turn only.</p>')
    +'<div style="display:flex;flex-direction:column;justify-content:space-between;gap:11px">'+sec('Attacks','Hit = Roll ≥ Defense',tb([['Melee','Body + Melee Attack'],['Ranged','Reflex + Ranged Attack'],['Magic','Mind + Knowledge']])+'<p><b>Damage:</b> weapon + Body or Reflex. Light adds it only on the first hit each turn. Magic: as the ability says. Armor and other cuts stop at −3; a hit deals at least 1. Halves round down.</p><p><b>Crit</b> (20 or Aim range): hits, roll all damage dice twice. If Aimed, roll Body parts.</p><p><b>Natural 1:</b> misses. Melee: you fall prone. Ranged: jams, 2 AP to clear and reload. Magic: a side effect.</p>')
    +sec('Hero at 0 HP','',tb([['Down','Unconscious and stable. A hit while down kills; Burning too, at the end of the next round.'],['First Aid','2 AP, Adjacent: Mind + Medicine vs 10. Wakes at 1 HP; if not down, heals 1d4.']]))+'</div></div>'
    +sec('Zones and reactions','','<div class=r><p><b>Adjacent</b> your zone</p><p><b>Short</b> up to 1 zone</p><p><b>Medium</b> up to 2 zones</p><p><b>Long</b> any distance</p></div>'+tb([['Reaction','1 saved AP, 1 per round, none before your first turn. Leaving a zone lets each enemy in it attack you. Pushes never provoke.'],['Dodge','1d20 + Reflex + Dodge ≥ the attack’s roll, or a natural 20, cancels a hit, even a crit. It uses your reaction, except against reactions.'],['Terrain','Difficult: +1 AP to change zones. Ranged needs line of sight and range.']]))
    +'<div class=g style="grid-template-columns:minmax(0,1.2fr) minmax(0,1fr)">'+sec('Conditions','',tb([['Burning','1 damage at the end of each round, starting next round, until put out'],['Prone','Until you stand (1 AP): no changing zones, melee on you gets Advantage'],['Hidden','Can’t be targeted; Advantage on your next attack. 2 AP, Stealth vs 10, with cover or darkness and no enemy in your zone'],['Frozen','+1 AP to change zones'],['Poisoned','−2 Body (enemies: −2 to Attack)'],['Stunned','−2 AP next turn']])+'<p>The last three end after the target’s next turn. <b>End one early:</b> 2 AP, vs 10. Body + Resistance on yourself, or Mind + Medicine on an Adjacent ally.</p>')
    +sec('Body parts','Aimed Crit: 1d6 · Lasts 1 Turn',tb([['1','Head','Stunned: −2 AP next turn'],['2','Right arm','Disadvantage with that arm'],['3','Left arm','Drops a held item (2 AP to grab)'],['4','Right leg','+1 AP to change zones'],['5','Left leg','Prone; can’t change zones'],['6','Torso','+1 damage now, −2 on Body rolls']])+'<p class=b><b>1/combat</b> abilities come back on rounds 6, 11, 16.</p><p><b>Many targets:</b> one attack roll, one damage roll for all. A miss deals 0, bombs half. <b>Unarmed:</b> Light, 2 AP, 1d2. <b>Improvised:</b> 2 AP, vs 10, 1d4 or a small condition.</p>')+'</div>'
    +sec('Analyze and Morale','vs 10 · Elites, Bosses 15',tb([['Analyze','Learn a fact, then: next ally gets Advantage against it, or next hit ignores 1 armor. One per target per round.'],['Morale','Per AP spent: ally +1, or enemy −1, on their next roll. One per character per round. Different abilities add up; the same one twice doesn’t.']])),CORE)

    HORROR=' <span class=h>H</span>'; note=''
    if sanity: note='<p class="b note"><b>Sanity:</b> '+sanity['text'].replace('Horror (H)','Horror ('+HORROR.strip()+')')+'</p>'
    peace=[b for b in E['bestiary'] if b.get('peacefulEnd')]
    if peace: t=[b['peacefulEnd']['text'] for b in peace]; note='<p class="b note"><b>Another way out:</b> below half HP, a hero can end some fights like in the old stories (2 AP, vs 15). '+', '.join(t[:-1])+', or '+t[-1]+'.</p>'
    tiers=E['tiers']; sg=lambda n:('+' if n>0 else '−' if n<0 else '')+str(abs(n)); names={b['id']:b['name'] for b in E['bestiary']}
    tags={t['id']:t['name'] for t in I['weaponTags']}
    def beast():
        o=''
        for t in tiers:
            hp=t['hpByHeroLevel']; boss=t['id']=='boss'; p='+' if boss else ''
            h=' / '.join(str(hp[k])+p if k in hp else '–' for k in ('1','3','5')); dm=t['damage']+(f" + {t['damageBonus']}" if t['damageBonus'] else '')
            o+=f'<tr class=t><td colspan=3><div><b>{t["name"]}</b><span>HP {h}</span><span>Defense {t["defense"]}{p}</span><span>Attack {sg(t["attack"])}</span><span>Damage {dm}</span><span>Armor {sg(-t["armor"])}</span><span>AP {t["ap"]}</span><span>Threat {t["threat"]}{p}</span></div></td></tr>'
            for b in E['bestiary']:
                if b['tier']!=t['id']: continue
                thr=f'<b>Threat {b["threat"]}.</b> ' if b['threat']!=t['threat'] else ''
                o+=f'<tr><th>{b["name"]}{HORROR if b.get("horror") else ""}</th><td class=nw>{b["weapon"]} · {b["weaponType"].title()}{"".join(", "+tags[x] for x in b["tags"])}</td><td>{thr}{b["text"].replace("Traits: ","")}</td></tr>'
        return f'<table class=bst><tbody>{o}</tbody></table>'
    enc=E['encounters']; half=(len(enc)+1)//2
    et=lambda l:'<table class=bst><tbody>'+''.join(f'<tr><th>{e["roll"]}</th><td><b>{e["name"]}:</b> {e["text"]}</td></tr>' for e in l)+'</tbody></table>'
    tr={t['id']:t['text'] for t in E['bossTraits']}
    price={}; [price.setdefault(w['type'],w['cost']) for w in I['weapons']]; G=I['money'][0]['short']; c=lambda n:G+str(n) if G[-1] in '$£' else f'{n} {G}'
    gr=' · '.join(f"{g['name']} {c(g['cost'])}" for g in I['consumableGrades']); ar=' · '.join(f"{a['name']} {c(a['cost'])}" for a in I['armor'])
    coin=re.search(r'Utility Item · (.+? each)',re.sub(r'<[^>]+>','',open(f'{ROOT}/design/{FIRST}Main.dc.html',encoding='utf-8').read())).group(1); loot=[('Minion, Weak','minion'),('Standard','standard'),('Tough, Elite','tough'),('Boss','boss')]
    lt={x:l['text'] for l in E['loot'] if 'tiers' in l for x in l['tiers']}
    tw=E['twists']; TW='<p>'+' · '.join(f'<b class=nw>{t["roll"]} {t["name"]}:</b> {t["text"]}' for t in tw)+'</p>'
    con=lambda g:', '.join(f'{x["name"]} ({x["text"]})' for x in I['consumables'] if x['grade']==g)
    bf={}; [bf.setdefault((x['heroLevel'],x['threat']),[]).append(x['text']) for x in E['bossFights']]
    wn=lambda t:', '.join(w['name'] for w in I['weapons'] if w['type']==t and w['cost']==price[t])
    ben=lambda k:' · '.join(f'<b>{x["name"]}:</b> {x["text"]}' for x in I[k])
    lg=I['legendaryWeapons'][0]
    fights=page('Fights & Rewards','<div class="g two">'+sec('Build a fight','Threat Per Hero',THREAT)
    +sec('Give it a goal','Not Just “Kill Them All”','<p>Hold a door for 3 rounds (6 from level 3) · Rescue someone two zones away · Stop a ritual or a device · Escape a collapsing room · Protect a fragile NPC · Disable shields before enemies can be hurt</p><p class=b><b>Mood, 1d6:</b> 1 Hungry · 2 Greedy · 3 Scared · 4 Loyal to a master · 5 Proud · 6 Bored and curious</p><p><b>Bosses</b> are for levels 4–5 and never alone: 1 Boss + 2 Weak or 4 Minions is Hard for four heroes. At levels 1–3, an Elite is the boss.</p>')+'</div>'
    +f'<div class=mod style="display:flex;flex-direction:column;gap:7px;margin:4px 0"><span class=tab>{SET}</span>'
    +sec('Random encounters','Roll 1d12 · 4 Heroes, Level 1, Normal (12 Threat)',f'<div class="g two" style="gap:10px">{et(enc[:half])}{et(enc[half:])}</div>')
    +sec('Boss fights','Hard, 4 Heroes',tb([[f'Level {k[0]} · {k[1]} Threat',' · '.join(v)] for k,v in bf.items()]))
    +'<div class="g two">'+sec('Loot','Optional · Once Per Group',tb([[n,lt[k]] for n,k in loot]))
    +sec('Prices','',tb([['Weapons',f'Light {c(price["light"])} · Medium {c(price["medium"])} · Heavy {c(price["heavy"])}'],['Armor',ar],['Utility',coin]]))+'</div>'
    +sec('Consumables','',tb([[f'{g["name"]} · {c(g["cost"])}',con(g['id'])] for g in I['consumableGrades']]))+'</div>'
    +sec('Special weapons','Optional',f'<p><b>Special</b> (levels 3–5, +500 coins), one of: {ben("specialBenefits")}</p><p><b>Legendary</b> (level 5, +5000, rarely sold): one Special benefit plus one Legendary benefit that works once per session. The list is on Game Tables.</p>')
    +'<div class="g two">'+sec('Optional rules','Agree Before Play','<p><b>Called shots:</b> +1 AP and −4 to hit; on a hit, choose the body part. <b>Overwatch:</b> 2 AP, name a trigger; when it happens, attack with saved AP as your reaction. <b>Lasting injuries:</b> 0 HP leaves a Body parts injury until between missions or the next level-up.</p>')
    +sec('After the mission','','<p><b>Pay:</b> about 50 coins × level each. <b>Level up</b> every 1–2 sessions: +5 max HP, one class and one universal ability. They may swap one earlier ability for another in the same row and category.</p>')+'</div>',CORE+MOD)
    enemies=page('Enemies','<div class="sm">'
    +sec('Enemy rules','Same As Heroes Unless Noted','<p><b>Attack:</b> 1d20 + Attack vs Defense. Light 2 AP, Medium and Heavy 3. <b>Dodge:</b> 1d20 + (Defense − 10), free, but only against reactions. <b>Grapple:</b> 1d20 + Attack. <b>At 0 HP:</b> out. The last one standing gives up at half HP, unless it’s a Boss or mindless. <b>Flying:</b> melee reaches it in your zone. <b>Fire damage:</b> the level 1 magic attack, fire bombs, Burning.</p>'
     f'<p><b>Boss traits.</b> Summon: {tr["summon"]}. Relentless: one extra reaction each round. Thick hide: −1 damage taken (−3 cap). Second phase: once, at half HP: heal 3d6, extra turn at the end of the round. Lair action: at the end of every 2nd round, 1d4 to one zone, always hits.</p>')
    +'</div>'
    +f'<div class="mod" style="display:flex;flex-direction:column;gap:7px;margin:4px 0 5px"><span class=tab>{SET}</span>'
    +sec('Bestiary','HP For Hero Levels 1–2 / 3–4 / 5',beast()+note)
    +'</div>'+sec('Enemy twists','Roll 1d8 · About +1 Threat',TW,'sm'),CORE+MOD)
    return VER,dict(rolls=rolls,combat=combat,enemies=enemies,fights=fights,page=page)
def main(out,setting):
    slug=setting.lower(); os.makedirs(out,exist_ok=True); T=tempfile.mkdtemp(); art=f'{ROOT}/covers/{slug}-gm-screen.jpg'; assert os.path.exists(art),f'{art} is missing'
    version,pages=build(setting); how=open(HERE+'/gm_screen_assembly.html',encoding='utf-8').read(); css,how=how.split('</style>',1); how=re.sub('IMG_(\\w+)',lambda m:f'file://{T}/{m[1]}.jpg',how.replace('ART','file://'+art))
    # panel 0 is the left one for the players. Each sheet: a page for the GM, then the art on its back
    back=lambda i: f'<!doctype html><style>@page{{size:794px 1123px;margin:0}}body{{margin:0;background:#01132D}}div{{width:796px;height:1123px;overflow:hidden;position:relative}}img{{position:absolute;left:{-794*i-(i==3)*2}px;top:0;width:3178px;height:1124px}}</style><div><img src="file://{art}"></div>'
    todo=[x for i,n in enumerate(('rolls','combat','enemies','fights')) for x in ((n,pages[n]),(f'art{3-i}',back(3-i)))]+[('how',pages['page']('How To Build It',how,'').replace('</style>',css.replace('<style>','')+'</style>',1))]
    w=PdfWriter(); steps=[]
    with sync_playwright() as p:
        b=browser(p); pg=b.new_page(viewport={'width':794,'height':1123},device_scale_factor=2,offline=True)
        for n,h in todo:
            f=f'{T}/{n}.html'; open(f,'w',encoding='utf-8').write(h); pg.goto('file://'+f); pg.evaluate('document.fonts.ready.then(()=>1)'); pg.wait_for_timeout(300)
            if n[:3]!='art':
                for small in ('','c1','c1 c2','c1 c2 c3'): # settings with longer names and texts get smaller lines, one step at a time
                    last,gap,wide=pg.evaluate("(small=>{const p=document.querySelector('.p');p.className='p '+small;const k=[...p.children],q=[...p.querySelectorAll('*')];return [Math.max(...q.map(e=>e.getBoundingClientRect().bottom+(e.classList.contains('mod')?7.5:0))),Math.min(...k.slice(1).map((e,i)=>e.getBoundingClientRect().top-k[i].getBoundingClientRect().bottom)),q.filter(e=>(e.scrollWidth>e.clientWidth+1&&e.clientWidth>0&&!e.classList.contains('mod'))||e.getBoundingClientRect().right>786).map(e=>e.innerText.slice(0,40))]})",small)
                    if last<=1104 and gap>=9 and not wide: break
                assert last<=1104 and gap>=6,f'{setting}, {n} is too long: the last line ends at {last:.0f} px and the smallest gap is {gap:.0f} px'
                assert not wide,f'{setting}, {n}: too wide at "{wide[0]}"'
                pg.screenshot(path=f'{T}/{n}.jpg',type='jpeg',quality=85); steps.append(f'{n} {small.count("c")}')
            pg.pdf(path=f'{T}/{n}.pdf',width='794px',height='1123px',print_background=True,page_ranges='1'); w.append(f'{T}/{n}.pdf',import_outline=False)
        b.close()
    assert len(w.pages)==9; name=setting.replace('-',' '); f=f'{out}/Crit-and-Run-{setting}-GM-Screen.pdf'
    w.compress_identical_objects(); w.compress_identical_objects(); w.add_metadata({'/Title':f'Crit and Run {version} - {name} - GM Screen'}); w.write(f); shutil.rmtree(T); print(f'{version}: the GM Screen for {name}, {os.path.getsize(f)//1024} KB. Smaller lines (0 to 3): '+', '.join(steps))
if __name__=='__main__':
    a=sys.argv[1:]
    if any(x.startswith('-') for x in a): print(__doc__); sys.exit()
    for s in a[1:] or ('Medieval',*SETTINGS): main(os.path.abspath(a[0]) if a else ROOT+'/pdf',s)
