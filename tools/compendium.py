"""Writes the four Compendium pages in design/. All hero numbers come from heroes.py, which follows the rules.
Careful: it overwrites changes made by hand in those pages.
Usage: python3 tools/compendium.py"""
import html,os,re
from heroes import B,CONS,W
OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/design'
LABEL=re.search(r'>(v\d[\d.]*)</span>',open(OUT+'/Main.dc.html',encoding='utf-8').read()).group(1)  # the version, from Your Hero
E=lambda s: html.escape(s,quote=False)
SG="font-family: 'Space Grotesk', sans-serif"
STYLE='''@font-face{font-family:'Space Grotesk';font-weight:700;src:url(/_blob/fcc80497af6a0223fe794e59eb7fbb81) format('truetype')}
@font-face{font-family:'Inter';font-weight:400;src:url(/_blob/df1d1879a9fbe8b9c61d50cc71a79bff) format('truetype')}
@font-face{font-family:'Inter';font-weight:700;src:url(/_blob/c80828124716e796988e28a1a09d271d) format('truetype')}
body{margin:0;background:#fff}
.qq{font-family:'Inter',sans-serif;color:#01132D;font-size:10.5px;line-height:1.36}
.qq h2{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:13px;letter-spacing:.03em;text-transform:uppercase;color:#01132D;margin:0 0 4px;padding-bottom:2px;border-bottom:2px solid #007AFA}
.qq p{margin:0}
.qq ul{margin:0;padding-left:13px}
.t{width:100%;border-collapse:separate;border-spacing:0;overflow:clip}
.t th,.t td{text-align:left;vertical-align:top;padding:2px 5px;border-bottom:1px solid #C9D6EA}
.t thead th{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:10.5px;text-transform:uppercase;letter-spacing:.03em;background:#01132D;color:#fff;border-bottom:none}
.t tbody th{font-weight:700;background:#E8F1FF;white-space:nowrap}
.t tbody tr:last-child td,.t tbody tr:last-child th{border-bottom:none}
.lv td{border-left:1px solid #C9D6EA}
.qq h2.n{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.qq h2 .nt{font-family:'Inter',sans-serif;font-weight:400;font-size:10px;text-transform:none;letter-spacing:0;color:#50678A}
.qq b{font-weight:700}
.t td b{font-weight:700}
.cb{display:inline-block;width:8px;height:8px;border:1.3px solid #01132D;border-radius:2px;vertical-align:-1px;margin-right:3px;background:#fff}
.sk td,.sk th{padding-top:1px;padding-bottom:1px}
.ht{width:100%;border-collapse:separate;border-spacing:0;font-size:10px}
.ht th{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:9.5px;text-transform:uppercase;letter-spacing:.03em;color:#50678A;text-align:left;padding:0 4px 1px 0;border-bottom:1.5px solid #007AFA;white-space:nowrap}
.ht td{padding:1px 4px 1px 0;border-bottom:1px solid #C9D6EA;white-space:nowrap}
.ht tr:last-child td{border-bottom:none}
.mod{--m:#FFB020;--mp:#FFF3D9;position:relative;outline:2.5px solid var(--m);outline-offset:4px;border-radius:2px;display:flex;flex-direction:column;gap:5px}
.mod>.tab{position:absolute;left:calc(100% + 5px);top:12px;width:15px;height:78px;background:var(--m);color:#01132D;font:700 9.5px/15px 'Space Grotesk',sans-serif;letter-spacing:.08em;text-transform:uppercase;writing-mode:vertical-rl;text-align:center;border-radius:0 4px 4px 0;white-space:nowrap}
.qq .mod h2{border-bottom-color:var(--m)}
.mod .t thead th{background:var(--m);color:#01132D}
.mod .t tbody th{background:var(--mp)}'''
def page(title,head,body,flag='Medieval'):
    fl=('color: #01132D; background: #FFB020; border: 1.2px solid #FFB020' if flag=='Medieval' else 'color: #ffffff; background: #01132D; border: 1.2px solid #01132D')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Crit &amp; Run Compendium Handbook: {title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
{STYLE}
</style>
</helmet>
<div class="qq" style="width: 794px; height: 1123px; box-sizing: border-box; padding: 10px 40px 22px; line-height: 1.33; display: flex; flex-direction: column; gap: 5px; background: #ffffff">

<header style="display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 4px solid #01132D; padding-bottom: 6px">
<div style="display: flex; align-items: flex-end; gap: 6px"><h1 style="margin: 0; line-height: 0"><img src="/_blob/cdfeee439625c12cb66e6954d2b65fde" alt="Crit &amp; Run" style="height: 28px; width: auto; display: block"></h1><span style="{SG}; font-weight: 700; font-size: 10px; letter-spacing: .05em; color: #50678A; border: 1.2px solid #50678A; border-radius: 3px; padding: 1px 4px; line-height: 1.2">{LABEL}</span><span style="{SG}; font-weight: 700; font-size: 10px; letter-spacing: .05em; {fl}; border-radius: 3px; padding: 1px 5px; line-height: 1.2; text-transform: uppercase">{flag}</span></div>
<p style="{SG}; font-size: 22px; font-weight: 700; color: #007AFA; line-height: 1"><b>Compendium Handbook ·</b>&nbsp;{title}</p>
</header>

<div class="mod" style="flex: 1 1 auto; margin-top: 5px"><span class="tab">{flag}</span>
{head}
{body}
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":794,"height":1123}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
def band(label,text):
    return f'''<section style="background: #01132D; color: #ffffff; border-radius: 4px; padding: 7px 12px; display: flex; align-items: center; gap: 16px">
<p style="{SG}; font-size: 20px; font-weight: 700; color: #FFB020; white-space: nowrap; line-height: 1">{label}</p>
<p>{text}</p>
</section>
'''
sg=lambda n: f'+{n}' if n>0 else ('0' if n==0 else f'−{-n}')
# ability text: same words as Your Hero, numbers filled in. box=True: limited use, gets a tick box
AB={'Shield Wall':'allies in your zone get +1 Defense','Backstab':'+1 damage when Hidden or an ally is in the target\'s zone','Fire Bolt':'your magic attack, in the table','Rally':'2 AP, 1/turn: allies at Short range get +2 on their next roll',
 'Field Expert':'1/scene: +2 on Technology, Medicine or Crafting','Brutal Strike':'1/combat: +1d6 damage on a hit','Shadow Step':'1/combat: move without causing reactions','Telepathy':'speak mind to mind with allies at Short range',
 'Quick Fix':'2 AP, Adjacent: fix an item or heal 1d4 (1/target/scene)','Counter Attack':'reaction: a melee attack misses you, strike back','Healing Wave':'2 AP, Adjacent: 2 HP to you or an ally, 1/round per party','Tactical Command':'1 AP, Short range: an ally changes zones for free',
 'Unstoppable Charge':'change zones and attack for 4 AP total','Last Stand':'1/combat: at 0 HP, take a turn and stay at 1 HP','Arcane Shield':'2 AP, 1/combat: −2 damage per hit this combat','Elemental Storm':'3 AP, 1/session: one Fire Bolt on all foes in range',
 'Fast Move':'1/turn: change zones for 1 AP','Toughness':'1/combat: halve the damage from one hit','Sharp Mind':'+2 on Awareness rolls'}
LIMIT={'Field Expert','Brutal Strike','Shadow Step','Last Stand','Arcane Shield','Elemental Storm','Toughness'}
COUNTED={'Health Boost':None,'Attribute Growth':None,'Skill Training':None,'Weapon Master':None}
CT={'Minor Potion':'heal 1d6','Healing Potion':'heal 2d6','Greater Potion':'heal 3d6','Flash Bomb':'zone: −2 AP, 1 turn','Ice Bomb':'zone: 2d4 + Frozen','Fire Bomb':'zone: 3d6 + Burning','Focus Tonic':'+2 Mind, one roll','Courage Drink':'+2 Social, one roll','Smoke Bomb':'gives a zone cover','Smelling Salts':'wake an ally at 5 HP','Stimulant':'+4 AP next turn'}
HINT={'Force':'break, lift, hold','Athletics':'climb, jump, swim','Stealth':'hide, sneak','Knowledge':'magic, legends','Awareness':'spot, Analyze','Leadership':'orders, Morale','Technology':'machines','Medicine':'First Aid','Survival':'tracks, weather'}
TURN={'Brunna':'Aim (1) + sword (3), keep 1 AP to Dodge · Aim twice (2) + sword (3) · Change zones (2) + sword (3)',
 'Nix':'Two knives (4), keep 1 AP to Dodge · Hide (2) + Aim (1) + knife (2): from hiding, Advantage and +1 damage',
 'Mira':'Aim twice (2) + Fire Bolt (3) · Analyze (2) + Fire Bolt (3) · First Aid (2) + Fire Bolt (3)',
 'Tomas':'Rally (2) + spear (3) · Rally (2) + Morale Action (3): on a success, one ally gets +5 on their next roll',
 'Gerda':'Aim (1) + crossbow (3) + Reload (1) · Ice Bomb (2) + crossbow (3) · First Aid (2) + crossbow (3), next turn Reload (1) first',
 'Silvain':'Fast Move (1) + rapier (3), keep 1 AP: Dodge a hit, or Counter Attack a miss · Two knives (4): only your first hit adds the +3',
 'Marn':'Flail (3) + Healing Wave (2) · Flail (3) + Quick Fix (2)',
 'Wren':'Aim (1) + longbow (3) + Tactical Command (1): shoot, and send an ally to the next zone',
 'Hild':'Charge: change zones and attack (4), keep 1 AP for Counter Attack · Aim (1) + greatsword (3), keep 1 AP',
 'Alaric':'Elemental Storm (3) + Arcane Shield (2) · Aim twice (2) + Fire Bolt (3) · Healing Wave (2) + Fire Bolt (3)'}
def box(l,v,w,kind=0):
    bd,bg=('#007AFA','#E8F1FF') if kind else ('#01132D','#ffffff')
    return f'<div style="flex: 0 0 {w}px; border: 1.3px solid {bd}; background: {bg}; border-radius: 3px; text-align: center; padding: 1px 0 0"><p style="font-size: 8.5px; line-height: 1.15; color: #50678A">{l}</p><p style="{SG}; font-weight: 700; font-size: 14px; line-height: 1.15">{v}</p></div>'
def hpbox(hp):
    return f'<div style="flex: 0 0 88px; border: 1.3px solid #007AFA; background: #E8F1FF; border-radius: 3px; text-align: center; padding: 1px 0 0; display: grid; grid-template-columns: 1fr 1fr"><div><p style="font-size: 8.5px; line-height: 1.15; color: #50678A">HP now</p></div><div style="border-left: 1.3px solid #007AFA; margin: -1px 0 0; padding-top: 1px"><p style="font-size: 8.5px; line-height: 1.15; color: #50678A">max</p><p style="{SG}; font-weight: 700; font-size: 14px; line-height: 1.15">{hp}</p></div></div>'
GOOD='<p style="margin-top: auto"><b>To hit:</b> reach the enemy\'s Defense<br><b>Crit:</b> roll all damage dice twice<br><b>Anything else:</b> 1d20 + attribute</p>'
DOT='<span style="display: inline-block; width: 11px; height: 11px; border: 1.3px solid #01132D; border-radius: 50%; background: #ffffff"></span>'
CBX='<span class="cb"></span>'
USE='<span class="nt" style="float: right; font-family: Inter, sans-serif; font-weight: 400; font-size: 8.5px; text-transform: none; letter-spacing: 0">'+CBX+'items: 2 AP to use</span>'
SM=lambda t: f'<span style="font-size: 8.5px; color: #50678A">{t}</span>'
def attacks(b):
    r=''
    for a in b['atk']:
        if a['n']=='Dagger' and len(b['atk'])==3: continue          # third weapon of the two mystics: listed in the gear
        dmg=a['die']+(f" + {a['bonus']}" if a['bonus'] else '')
        hit='1d20'+(f" + {a['hit']}" if a['hit'] else '')
        tg=WTAG.get((b['h']['name'].split()[0],a['n'])); tg=' '+SM(tg) if tg else ''
        r+=f'<tr><td><b>{E(a["n"])}</b>{tg}</td><td>{a["ap"]}</td><td><b>{hit}</b></td><td>{dmg}</td><td>{a["rng"]}</td><td>{a["aim"]}</td></tr>'
    return f'<table class="ht"><thead><tr><th scope="col">Attack</th><th scope="col">AP</th><th scope="col">To hit</th><th scope="col">Damage</th><th scope="col">Range</th><th scope="col">Max Aim</th></tr></thead><tbody>{r}</tbody></table>'
WNOTE={'Gerda':'Crossbow: Reload (1 AP) after each shot; ignores 1 armor','Tomas':'Spear, Reach: as a reaction, attack an enemy that enters your zone','Nix':'Knives: only your first hit each turn adds the +2','Hild':'Special weapon, Piercing: the greatsword ignores 1 armor'}
WTAG={('Marn','Flail'):'ignores 1 armor',('Alaric','Staff'):'ignores 1 armor'}
def trained(b):
    A,S,h=b['A'],b['S'],b['h']; from heroes import OF
    out=[]
    for x,v in S.items():
        if not v: continue
        if x in ('Melee Attack','Ranged Attack'): out.insert(0,f'{x} {SM("above")}'); continue
        if x=='Dodge': out.append('Dodge '+SM('above')); continue
        out.append(f'<b>{x} {sg(A[OF[x]]+v)}</b>'+(f' {SM(HINT[x])}' if x!='Medicine' else ''))
    return '<p><b>Trained:</b> '+' · '.join(out)+'</p>'
def abil(b):
    h=b['h']; o=[]
    for n in h['cab']+h['uab']:
        if n in COUNTED or n=='Sharp Mind' or (n=='Fire Bolt' and h['lvl']>1): continue
        o.append(f'{CBX if n in LIMIT else ""}<b>{n}:</b> {AB[n]}')
    u=[]
    for d in [x for x in h['uab'] if x in COUNTED or x=='Sharp Mind']:
        c=h['uab'].count(d); t=d+(f' ×{c}' if c>1 else '')+(f' (Awareness {sg(b["A"]["Mind"]+b["S"]["Awareness"]+2)})' if d=='Sharp Mind' else '')
        if t not in u: u.append(t)
    return o,(f'<p style="color: #50678A">Already counted: {", ".join(u)}</p>' if u else '')
def gear(b):
    h=b['h']; L=['leather armor' if h['armor']=='Leather' else 'chain mail (−2 Stealth)']+(['shield'] if h['shield'] else [])
    if len(b['atk'])==3: L.append('dagger')
    L+=['ration' if x.startswith('Ration') else x[0].lower()+x[1:] for x in h['util']]
    gold=f' · <b style="white-space: nowrap">{b["gold"]} G</b>'
    g=f'<p>{"" if h["lvl"]==1 else "<b>Gear:</b> "}{E(", ".join(L)[0].upper()+", ".join(L)[1:] if h["lvl"]==1 else ", ".join(L))}{gold if h["lvl"]==1 else ""}</p>'
    c='<p style="display: flex; flex-wrap: wrap; gap: 0 9px">'+''.join(f'<span style="white-space: nowrap">{CBX}{E(x)} <span style="color: #50678A">{CT[x]}</span></span>' for x in h['cons'])+('' if h['lvl']==1 else f'<b style="white-space: nowrap">{b["gold"]} G</b>')+'</p>'
    return g,c
def card(b):
    h=b['h']; A=b['A']; first=h['name'].split()[0]; L=h['lvl']
    strip=f'''<div style="background: #01132D; color: #ffffff; padding: 3px 8px; display: flex; align-items: center; gap: 8px"><span style="{SG}; font-weight: 700; font-size: 10px; background: #FFB020; color: #01132D; border-radius: 3px; padding: 0 5px; white-space: nowrap">LEVEL {L}</span><span style="{SG}; font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: .03em; white-space: nowrap">{E(h["name"])}</span><span style="{SG}; font-weight: 700; font-size: 11px; color: #7FB8FF; white-space: nowrap">{E(h["cls"])} <span style="font-family: 'Inter', sans-serif; font-weight: 400; font-size: 10px">{E(h["role"])}{" · "+", ".join(h["uab"]) if L==1 else ""}</span></span><span style="margin-left: auto; font-size: 10px; color: #C9D6EA; text-align: right">{E(h["tag"])}</span></div>'''
    stats=f'''<div style="display: flex; align-items: stretch; gap: 5px">{box("Body",sg(A["Body"]),42)}{box("Reflex",sg(A["Reflex"]),42)}{box("Mind",sg(A["Mind"]),42)}{box("Social",sg(A["Social"]),42)}<span style="flex: 0 0 3px"></span>{box("Defense",b["df"],48,1)}{box("Armor",f"−{b['arm']}",42,1)}{box("Dodge",sg(b["dodge"]),42,1)}{hpbox(b["hp"])}<span style="flex: 0 0 3px"></span>{box("Initiative",sg(b["init"]),45 if L==1 else 48)}{box("First Aid",sg(b["aid"]),45 if L==1 else 48)}<div style="margin-left: auto; display: flex; flex-direction: column; justify-content: center; align-items: flex-end; gap: 1px"><div style="display: flex; align-items: center; gap: 4px"><span style="{SG}; font-weight: 700; font-size: 10.5px">AP</span><span style="display: inline-flex; gap: 3px">{DOT*5}</span></div>{'<p style="font-size: 8.5px; line-height: 1.15; color: #50678A; white-space: nowrap">other rolls: 1d20 + attribute</p>' if L>1 else '<p style="font-size: 9.5px; line-height: 1.2; white-space: nowrap">'+CBX+'<b>Hero Moment:</b> Advantage</p>'}</div></div>'''
    ab,already=abil(b); g,c=gear(b)
    lab=lambda t: f'<p style="{SG}; font-weight: 700; font-size: 9.5px; text-transform: uppercase; letter-spacing: .03em; color: #50678A; border-bottom: 1.5px solid #007AFA">{t}</p>'
    note=f'<p style="color: #50678A">{WNOTE[first]}</p>' if first in WNOTE else ''
    turn=f'<div style="background: #E8F1FF; padding: 2px 8px; font-size: 10px"><b style="{SG}; font-size: 10px; text-transform: uppercase; letter-spacing: .03em">Your turn, 5 AP:</b> {TURN[first]}</div>'
    col=lambda *x: '<div style="display: flex; flex-direction: column; gap: 3px; font-size: 10px">'+''.join(x)+'</div>'
    if L==1:
        d20=lambda n: '1d20'+(f' + {n}' if n else '')
        also=f'<p><b>First Aid</b> (2 AP): {d20(b["aid"])} vs 10 heals 1d4, or wakes an ally at 1 HP<br><b>Dodge</b> (1 saved AP): {d20(b["dodge"])} ≥ the attack\'s roll, or a 20, cancels a hit<br><b>Aim</b> (1 AP each): crit on 19–20{", with 2 Aim on 18–20" if first!="Nix" else ", 2 Aim 18–20, 3 Aim 17–20"}</p>'
        body=f'''<div style="display: grid; grid-template-columns: minmax(0, 336fr) minmax(0, 166fr) minmax(0, 172fr); gap: 12px">
{col(attacks(b),note,trained(b),also)}
{col(lab("Abilities"),*[f"<p>{x}</p>" for x in ab],GOOD)}
{col(lab("Gear "+USE),g,c)}
</div>'''
    else:
        abl='<div style="columns: 2; column-gap: 10px">'+''.join(f'<p style="break-inside: avoid; margin-bottom: 2px">{x}</p>' for x in ab)+'</div>'
        left,right=([attacks(b),note,trained(b),g,already],[lab('Abilities'),abl,c]) if L==3 else (([attacks(b),note,trained(b),g,c],[lab('Abilities'),abl,already]))
        body=f'''<div style="display: grid; grid-template-columns: minmax(0, 326fr) minmax(0, 360fr); gap: 12px">
{col(*left)}
{col(*right)}
</div>'''
    return f'''<section style="border: 1.5px solid #01132D; border-radius: 4px; overflow: hidden; display: flex; flex-direction: column; flex: 1 0 auto">
{strip}
<div style="padding: {"3px 8px 2px" if L==1 else "4px 8px 3px"}; display: flex; flex-direction: column; gap: {3 if L==1 else 4}px; flex: 1 0 auto">
{stats}
{body}
</div>
{turn}
</section>'''
def heroes_page(title,lab,txt,L):
    return page(title,band(lab,txt),'\n'.join(card(b) for b in B if b['h']['lvl'] in L))

H2=lambda t,n='': f'<h2 class="n"><span>{t}</span><span class="nt">{n}</span></h2>'
CHIP=lambda t: f'<span style="{SG}; font-weight: 700; font-size: 10px; background: #FFB020; color: #01132D; border-radius: 3px; padding: 0 6px; white-space: nowrap; text-transform: uppercase; letter-spacing: .03em">{t}</span>'
def scene(num,name,mode,body):
    return f'''<section style="border: 1.5px solid #01132D; border-radius: 4px; overflow: hidden; display: flex; flex-direction: column">
<div style="background: #01132D; color: #ffffff; padding: 3px 8px; display: flex; align-items: center; justify-content: space-between; gap: 8px"><span style="{SG}; font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: .03em">{num} · {name}</span>{CHIP(mode)}</div>
<div style="padding: 6px 9px 7px; display: flex; flex-direction: column; gap: 5px; flex: 1 1 auto">
{body}
</div>
</section>'''
ZB=lambda n,sub,dark=False,w=1: f'<div style="flex: {w} 1 0; background: {"#01132D" if dark else "#E8F1FF"}; color: {"#ffffff" if dark else "#01132D"}; border-radius: 3px; padding: 3px 7px; text-align: center"><p style="font-weight: 700">{n}</p><p style="font-size: 9.5px; {"opacity: .8" if dark else "color: #50678A"}">{sub}</p></div>'
ARR='<span style="flex: 0 0 auto; color: #007AFA; font-weight: 700; align-self: center">→</span>'
BIG='<span style="display: inline-block; width: 13px; height: 13px; border: 1.5px solid #01132D; border-radius: 2px; background: #ffffff"></span>'
READ=lambda t: f'<p style="background: #E8F1FF; border-radius: 3px; padding: 6px 10px"><b style="{SG}; font-size: 10px; text-transform: uppercase; letter-spacing: .03em; color: #0062C8">Read aloud</b> {t}</p>'
HPD='<span style="display: inline-block; width: 7px; height: 7px; border: 1.1px solid #01132D; border-radius: 50%; background: #ffffff"></span>'
HPW=lambda n,hp,k=1,w=76: f'<span style="display: inline-flex; align-items: center; gap: 3px">{n} {SM(hp)}'+f'<span style="display: inline-block; width: {w}px; height: 14px; border: 1.1px solid #01132D; border-radius: 2px; background: #ffffff"></span>'*k+'</span>'
def mission():
    s1=READ('“The gate to the hill road is locked. The key hangs around the neck of a goose. The goose has already decided she doesn\'t like you.”')+'''
<p>The <b>Baroness</b> is the baker's goose: proud, loud and not for sale. How do the heroes get the key?</p>
<ul>
<li><b>Flatter her or offer a snack:</b> Social + Persuasion <span style="color: #50678A">vs 10</span>, Advantage with a ration (Brunna and Tomas carry one)</li>
<li><b>Calm her down:</b> Mind + Survival <span style="color: #50678A">vs 10</span></li>
<li><b>Sneak up or snatch it:</b> Reflex + Stealth or Sleight of Hand <span style="color: #50678A">vs 15</span></li>
<li><b>Any other fun plan:</b> <span style="color: #50678A">vs 10.</span> A good time for a Hero Moment.</li>
</ul>
<p><b>Agree on one plan.</b> One hero rolls, once.</p>
<p><b>Success:</b> the Baroness likes them. Once today, she gives a hero Advantage on a roll: a bite, a honk, a well-timed wing.</p>
<p><b>Fail:</b> they get the key anyway, but she follows them, honking.</p>
'''
    s2=READ('“The gate swings open. Snip! A goblin has cut the brake rope. The cart creaks, leans forward, and leaves without you.”')+f'''
<p>The heroes start one zone behind the cart. Each round they get 5 AP and act in any order. At the end of each round, <b>the cart rolls one zone</b>.</p>
<p><b>To stop it:</b> as many successes as heroes, over all rounds, from anyone in the cart's zone. 2 AP, any skill that fits, vs 10: brake lever (Technology), hold it back (Force), steer (Riding / Driving / Piloting), clear the road (Leadership), spot the loose wheel (Awareness), or jump aboard (Acrobatics) and also ride along for free. Once it stops, you roll it safely to the square.</p>
<p style="display: flex; align-items: center; gap: 7px"><b>Cake tiers</b><span style="display: inline-flex; gap: 4px">{BIG*5}</span><span>Every failed roll costs one. Roll 1d4:</span></p>
<p><b>1</b> it lands on the mayor · <b>2</b> a dog has never been happier · <b>3</b> the brake lever comes off · <b>4</b> the Baroness attacks a wheel</p>
<p style="color: #50678A"><b>Example turn:</b> Gerda changes zones (2 AP) and works the lever (2 AP). She rolls 3 + 4 = 7 vs 10: a fail. The mayor is wearing a tier.</p>'''
    s3=READ('“Every guest is staring at the cake. Nobody is looking at the gift table, where the waiters are filling sacks. The biggest waiter is an orc. He keeps looking at the cake, not at the gifts.”')+f'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.12fr); gap: 14px">
<div style="display: flex; flex-direction: column; gap: 5px">
<div style="display: flex; gap: 4px">{ZB("Fountain","heroes, cart (cover)",True,1.6)}{ARR}{ZB("Gift table","Grosh, Orc, goblins",False,1.6)}{ARR}{ZB("Balcony","archer",False,.8)}</div>
<p><b>Surprise:</b> if the Baroness isn't honking, the party can sneak up. Everyone rolls Reflex + Stealth vs 10; if at least half succeed, the thieves skip their first turn.</p>
<p><b>Cake is a weapon:</b> throw a tier (2 AP, Short range), Reflex + Ranged Attack vs 10: 1d4 damage or Prone.</p>
<p><b>How they fight:</b> all attack the closest hero (roll if there are several), but Grosh prefers whoever hurt him last, each goblin takes a different hero, and the archer shoots one that no thief is fighting. Spare AP pays for Aim: +1 crit range each.</p>
<p><b>They want gifts, not blood.</b> Goblins on their own give up. The last thief gives up at half HP. If asked why, even at 0 HP, Grosh tells them. Bring him a tier (2 AP to grab it, 2 to offer it), Social + Persuasion vs 10: the fight is over. Both uses cost that tier.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 6px">
<table class="t lv sk">
<thead><tr><th scope="col" style="width: 14%">Heroes</th><th scope="col" style="width: 39%">Easy · first time</th><th scope="col" style="width: 47%">Normal</th></tr></thead>
<tbody>
<tr><th scope="row">3</th><td>Grosh, Archer</td><td>Grosh, Orc, Archer</td></tr>
<tr><th scope="row">4</th><td>Grosh, Archer, 2 Goblins</td><td>Grosh, Orc, Archer, 3 Goblins</td></tr>
<tr><th scope="row">5</th><td>Grosh, Archer, 4 Goblins</td><td>Grosh, Orc, Archer, 6 Goblins</td></tr>
</tbody>
</table>
<table class="t lv sk">
<thead><tr><th scope="col" style="width: 20%">Enemy</th><th scope="col" style="width: 9%">HP</th><th scope="col" style="width: 9%">Def</th><th scope="col" style="width: 9%">Atk</th><th scope="col" style="width: 10%">Dmg</th><th scope="col" style="width: 8%">AP</th><th scope="col" style="width: 35%">Weapon and special</th></tr></thead>
<tbody>
<tr><th scope="row">Grosh, Orc</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Greataxe, 3 AP, Aim 1. Below half HP: +1d4 damage</td></tr>
<tr><th scope="row">Archer</th><td>20</td><td>11</td><td>+4</td><td>1d6</td><td>5</td><td>Bow, 3 AP, Medium range, Aim 2. 1/combat: Aim for free</td></tr>
<tr><th scope="row">Goblin</th><td>6</td><td>10</td><td>+2</td><td>1d4</td><td>3</td><td>Dagger, 2 AP, Aim 1. Moves without causing reactions (or Reach)</td></tr>
</tbody>
</table>
</div>
</div>
<div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 10px; border-top: 1px solid #C9D6EA; padding-top: 5px"><b>HP now</b>{HPW("Grosh",20)}{HPW("Orc",20)}{HPW("Archer",20)}{HPW("Goblins",6,6,25)}</div>'''
    end='''<section style="display: flex; flex-direction: column; gap: 5px">
'''+H2('How did it go?','Count The Tiers')+'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 5px 16px; align-items: start">
<table class="t lv sk">
<tbody>
<tr><th scope="row" style="width: 22%">5 tiers</th><td>A standing ovation. Each hero gets a slice to keep: it works like a Minor Potion.</td></tr>
<tr><th scope="row">3 or 4</th><td>“Rustic,” says the bride, and means it.</td></tr>
<tr><th scope="row">1 or 2</th><td>The baker cries. The guests ask for seconds.</td></tr>
<tr><th scope="row">0, or a crash</th><td>What do the heroes serve for dessert? Social + Performance vs 10 convinces everyone it was all part of the show.</td></tr>
</tbody>
</table>
<div style="background: #01132D; color: #ffffff; padding: 6px 9px; border-radius: 3px; display: flex; flex-direction: column; gap: 3px">
<p style="'''+SG+'''; font-weight: 700; font-size: 11px; text-transform: uppercase; letter-spacing: .03em; color: #FFB020">Reward</p>
<p>50 G for each hero if the cake or the gifts made it.</p>
<p>If Grosh took the deal, he owes the heroes a favor.</p>
</div>
<p style="grid-column: 1 / -1; background: #E8F1FF; border-radius: 3px; padding: 5px 10px"><b>With Veteran Heroes:</b> roll vs 15 instead of 10, and use the enemy HP for their level. Grosh is a Minotaur (Bestiary), with two Orcs and the Archer at his side: about 9 rounds for the three level 3 heroes, 14 for the two level 5 heroes.</p>
</div>
</section>'''
    head=band('GM ONLY','Level 1 · 3–5 heroes · three short scenes, one for each mode. Give every player a Starter Hero, keep How To Play on the table, and read the blue boxes aloud.')
    story='<section style="display: flex; flex-direction: column; gap: 5px">\n'+H2('The runaway wedding cake','Save The Cake, Stop The Thieves, Or Make It Look Like Part Of The Show')+READ('“It\'s the wedding of the year. The cake is five tiers tall and sits on a cart outside the bakery, at the top of the hill. The baker grabs you by the sleeve: get it down to the square in one piece, and there\'s 50 Gold for each of you.”')+'\n<p><b>What\'s really going on:</b> Grosh the orc is getting married too, and no baker would take his order. While the town stares at a runaway cake, he and his friends will grab the wedding gifts.</p>'
    zones='<div style="display: flex; gap: 5px">'+ZB('Bakery','scene 1',True)+ARR+ZB('Hill road','cart: round 1')+ARR+ZB('Market','cart: round 2')+ARR+ZB('Square','cart: round 3, then crash!')+'</div>\n</section>'
    two='<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px">'+scene(1,'The bakery','Role Play',s1)+scene(2,'The hill','Dungeon Crawling',s2)+'</div>'
    return page('First Mission',head,'\n'.join([story+zones,two,scene(3,'The square','Combat',s3),end]))
AP5=lambda n: '<span style="display: inline-flex; gap: 2px; white-space: nowrap">'+''.join(f'<span style="display: inline-block; width: 9px; height: 9px; border: 1.2px solid #007AFA; border-radius: 50%; background: {"#007AFA" if i<n else "#ffffff"}"></span>' for i in range(5))+'</span>'
LINE='<div style="border-bottom: 1px solid #50678A; height: 17px"></div>'
LINE2=''.join('<div style="border-bottom: 1px solid #C9D6EA; flex: 1 1 0; min-height: 16px"></div>' for _ in range(7))
def playtest():
    steps=[('Mira','17',5,'Aims twice (2 AP) and casts Fire Bolt at the archer (3 AP, Medium range). She rolls <b>18</b>: with 2 Aim, 18–20 is a crit, an automatic hit. Damage 2d6 + 3: 4 + 2 + 3 = <b>9</b>. The archer has 11 HP left. An aimed crit also rolls 1d6 on Body parts: 2, right arm, so Disadvantage with its bow next turn.'),
     ('Nix','14',4,'Throws two knives at the orc (2 AP each, Short range). 9 + 4 = <b>13</b> vs Defense 11: hit, 1d4 + 2 = <b>5</b>. Then 12 + 4 = <b>16</b>: hit again, but a Light weapon adds the +2 only once a turn: 1d4 = <b>3</b>. The orc has 12 HP left. Nix keeps 1 AP.'),
     ('Orc','11',5,'Changes zones to the road (2 AP) and swings at Nix (3 AP). 12 + 4 = <b>16</b> vs 14 (Defense 13, +1 from Shield Wall): a hit. Nix spends the saved AP to Dodge: 15 + 2 = <b>17</b>, and 17 ≥ 16 cancels it. The axe hits a road sign.'),
     ('Archer','8',3,'Uses its 2 free Aim and shoots Brunna (3 AP). The hurt arm means Disadvantage: it rolls 19 and 14 and keeps the 14, so no crit. 14 + 4 = <b>18</b> vs 11: hit. 1d6 = 5, minus 2 for chain mail: <b>3</b> damage, 19 HP left. She can\'t Dodge before her first turn.'),
     ('Brunna','5',5,'Aims twice (2 AP) and swings her sword at the orc, now in her zone (3 AP). 9 + 4 = <b>13</b> vs 11: hit, 1d6 + 3 = <b>7</b>. The orc has 5 HP left. Everyone went, so round 1 is over. Round 2 starts with Mira; a fight like this lasts about 4 rounds.')]
    rows=''.join(f'<tr><th scope="row" style="white-space: nowrap">{i}. {w}</th><td style="text-align: center">{ini}</td><td>{AP5(n)}</td><td>{t}</td></tr>\n' for i,(w,ini,n,t) in enumerate(steps,1))
    ex='<section style="display: flex; flex-direction: column; gap: 5px">\n'+H2('One round, step by step','Three Starter Heroes vs An Orc Warrior And An Archer · Easy')+f'''
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 330px; gap: 16px; align-items: center">
<p>Initiative is 1d20 + Mind, highest first: Mira rolls 15 + 2 = 17. Brunna's Shield Wall gives allies in her zone +1 Defense.</p>
<div style="display: flex; gap: 4px">{ZB("Road","Brunna, Nix, Mira",True)}{ARR}{ZB("Bridge","Orc · Short")}{ARR}{ZB("Far bank","Archer · Medium")}</div>
</div>
<table class="t lv">
<thead><tr><th scope="col" style="width: 12%">Turn</th><th scope="col" style="width: 9%">Initiative</th><th scope="col" style="width: 10%">AP spent</th><th scope="col" style="width: 69%">What happens</th></tr></thead>
<tbody>
{rows}</tbody>
</table>
</section>'''
    blank=lambda w='100%': f'<span style="display: inline-block; width: {w}; border-bottom: 1px solid #50678A; height: 13px"></span>'
    tr=lambda a,b,c,h=21: f'<tr><th scope="row" style="white-space: normal; height: {h}px">{a}</th><td>{b}</td><td style="color: #50678A">{c}</td></tr>'
    sheet='<section style="display: flex; flex-direction: column; gap: 6px; flex: 1 1 auto">\n'+H2('Playtest sheet','One Per Table')+f'''
<p style="display: flex; gap: 8px; align-items: flex-end"><b>Date</b>{blank("66px")}<b>GM</b>{blank("92px")}<b>Heroes</b>{"".join(f'<span style="white-space: nowrap"><span class="cb"></span>{n}</span>' for n in ["Brunna","Nix","Mira","Tomas","Gerda"])}<span style="margin-left: auto; display: inline-flex; gap: 8px"><b>Fight</b><span style="white-space: nowrap"><span class="cb"></span>Easy</span><span style="white-space: nowrap"><span class="cb"></span>Normal</span></span></p>
<div style="display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 16px; align-items: start">
<table class="t lv">
<thead><tr><th scope="col" style="width: 42%">While you play</th><th scope="col" style="width: 33%">Write it here</th><th scope="col" style="width: 25%">Expected</th></tr></thead>
<tbody>
{tr("Minutes until the first hero acts","","10 or less")}
{tr("Minutes for scenes 1, 2 and 3","","2–3 hours at most")}
{tr("Cake tiers left",f'<span style="display: inline-flex; gap: 4px">{BIG*5}</span>',"3 to 5")}
{tr("Rounds in the fight","","4 Easy · 5 Normal")}
{tr("Heroes who dropped to 0 HP","","0, sometimes 1")}
{tr("Potions and First Aid used","","0 to 3")}
{tr("Longest wait for a turn","","")}
{tr("Rules you had to look up","","",46)}
{tr("A rule that stopped play","","none",46)}
</tbody>
</table>
<div style="display: flex; flex-direction: column; gap: 5px">
<p style="{SG}; font-weight: 700; font-size: 11px; text-transform: uppercase; letter-spacing: .03em; background: #FFB020; color: #01132D; padding: 3px 7px">After the game, ask the players</p>
<div><p>What felt harder than it should?</p>{LINE}{LINE}</div>
<div><p>Which ability or item did you forget?</p>{LINE}</div>
<div><p>What made the table laugh?</p>{LINE}</div>
<div><p>What would you change first?</p>{LINE}{LINE}</div>
<p style="display: flex; gap: 10px"><b>Play again?</b><span><span class="cb"></span>Yes</span><span><span class="cb"></span>Maybe</span><span><span class="cb"></span>No</span></p>
</div>
</div>
<div style="border: 1.5px solid #01132D; border-radius: 4px; padding: 5px 9px 9px; display: flex; flex-direction: column; flex: 1 1 auto"><p><b>Rulings you made up on the spot, good lines, new ideas</b></p>{LINE2}</div>
<p style="font-size: 10px; color: #50678A">10 minutes to learn and 2–3 hours to play are the game's promise; the other numbers come from a computer test with the Starter Heroes.</p>
</section>'''
    head=band('TRY IT','Read the round below together, play First Mission with the Starter Heroes, and fill in the sheet as you go. A rule that slows you down is exactly what this page is for.')
    return page('First Playtest',head,ex+'\n'+sheet)
if __name__=='__main__':
    open(f'{OUT}/Compendium1.dc.html','w').write(heroes_page('Starter Heroes','PICK &amp; PLAY','Pick a hero, cut out the card and play. The numbers are already added up. Tick a box when it\'s used up.',{1}))
    open(f'{OUT}/Compendium2.dc.html','w').write(heroes_page('Veteran Heroes','LEVEL 3 &amp; 5','For bigger missions or late arrivals. Tick a box when it\'s used up, and clear the 1/combat ones after every 5 rounds. Mixed levels are fine: add up each hero\'s Threat and use the enemy HP that fits most heroes.',{3,5}))
    open(f'{OUT}/Compendium3.dc.html','w').write(mission())
    open(f'{OUT}/Compendium4.dc.html','w').write(playtest())
    print('Compendium pages written to',OUT)
