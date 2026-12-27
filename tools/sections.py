#!/usr/bin/env python3
"""Writes data/sections, a list of every section of the book of each setting: a stable id, who may read it, and its lines in the text copies in rules/.
The marks come from the pages: a page with GM ONLY is for the GM, except a section that says For Players Too. Every other page is for the players.
Never change those files by hand: change the page, run rules_text.py and then this script. It stops if a page has a new heading or lost one: then change SECTIONS below.
An id never changes. If a heading gets a new name, change the name here and keep its id. Never use an old id for something else.
Usage: python3 tools/sections.py           write the files
       python3 tools/sections.py --check   only compare them with the pages (check_data.py does this too)"""
import json,os,re,sys
from layout import dump
from missions import PAGES as SETTINGS,ROOT,load
CORE={'howToPlay','runTheGame','gameTables'}  # pages that are the same in every setting
# page id, file, and its headings in order: how the heading starts, and its id. > is a part of the section above it
SECTIONS=[
 ('yourHero','01-your-hero',[('Hero abilities','heroAbilities'),('Hero Skills','heroSkills'),('Hero gear','heroGear'),('>Consumables','consumables')]),
 ('howToPlay','02-how-to-play',[('The core RULES','coreRules'),('>1d20 + Attribute + Skill','basicRoll'),('Create a hero','createAHero'),('>1 · Name','createName'),('>2 · Attributes','createAttributes'),('>3 · Skills','createSkills'),('>4 · Level 1','createLevel1'),('>5 · Gear','createGear'),('>6 · Defense & HP','createDefenseHp'),
   ('Actions','actions'),('Zones & movement','zonesMovement'),('Attacks & damage','attacksDamage'),('Down & conditions','downConditions'),('Analyze','analyze'),('Morale Action','moraleAction'),('Body parts','bodyParts'),('Rest & healing','restHealing'),('Consumable rules','consumableRules'),('Weapon tags','weaponTags')]),
 ('runTheGame','03-run-the-game',[('GM defaults','gmDefaults'),('Which mode?','whichMode'),('Building zones','buildingZones'),('Object Interaction or Use Skill?','objectInteractionOrUseSkill'),('Critical failures','criticalFailures'),('Make fights about goals','makeFightsAboutGoals'),('Gadgets and plans','gadgetsAndPlans'),('Rulings that come up','rulingsThatComeUp'),('Advancement','advancement'),('Words we use','wordsWeUse')]),
 ('gameTables','04-game-tables',[('Rules for tricky moments','rulesForTrickyMoments'),('Optional rules','optionalRules'),('>Group AP pool','groupApPool'),('>Dramatic settings','dramaticSettings'),('Weapon rarity','weaponRarity'),('Money & starting gear','moneyStartingGear'),('Example rolls outside combat','exampleRollsOutsideCombat')]),
 ('buildTheChallenges','05-build-the-challenges',[('Enemy templates','enemyTemplates'),('Enemy rules','enemyRules'),('>Threat per hero','threatPerHero'),('Boss traits','bossTraits'),('Make your own enemy','makeYourOwnEnemy'),('Random encounters','randomEncounters'),('>Boss fights','bossFights')]),
 ('bestiaryPage','06-bestiary',[('Bestiary','bestiary'),('Enemy twists','enemyTwists'),('>Loot','loot')]),
 ('starterHeroes','07-starter-heroes','heroes'),
 ('veteranHeroes','08-veteran-heroes','heroes'),
 ('firstMission','09-first-mission',[('','missionStory'),('>1 · ','missionScene1'),('>2 · ','missionScene2'),('>3 · ','missionScene3'),('How did it go?','missionResults'),('>Reward','missionReward')]),  # '' is any heading: each mission has its own name
 ('firstPlaytest','10-first-playtest',[('One round, step by step','exampleRound'),('Playtest sheet','playtestSheet'),('>After the game','playtestQuestions')]),
]
def book(setting):
    pages=[]; sections=[]; own=load('settings/'+setting)['heroes']['heroes'] if setting!='medieval' else []; heroes=[{**h,**next((x for x in own if x['id']==h['id']),{})} for h in load('heroes')['heroes']]
    for page,file,want in SECTIONS:
        f='rules/'+('' if setting=='medieval' or page in CORE else setting+'/')+file+'.md'; L=open(f'{ROOT}/{f}',encoding='utf-8').read().rstrip('\n').split('\n')
        def stop(what): raise SystemExit(f'sections.py: {f}: {what}. Look at SECTIONS in tools/sections.py.')
        heads=[(i,len(m[1]),m[2]) for i,l in enumerate(L) for m in [re.match(r'(##+) (.+)',l)] if m]
        if want=='heroes':
            heads=[h for h in heads if h[2] not in('Abilities','Gear')]; want=[(f"LEVEL {h['level']} · {h['name']} · ",'hero'+h['id'][0].upper()+h['id'][1:]) for h in heroes if (h['level']==1)==(page=='starterHeroes')]
        if len(heads)!=len(want): stop(f'{len(heads)} headings, not {len(want)}: {[h[2] for h in heads]}')
        def first(i):  # the name of the setting, printed over a heading, belongs to it
            j=i-1
            while j>=0 and not L[j]: j-=1
            return j if j>4 and re.fullmatch(r'\*[\w ]+:\*',L[j]) else i
        starts=[first(i) for i,_,_ in heads]; top=[not w[0].startswith('>') for w in want]; end=lambda a,b:b if L[b-1] else end(a,b-1)
        gm=any(l.startswith('GM ONLY') for l in L[:starts[0]])
        if not gm and any('GM ONLY' in l for l in L): stop('GM ONLY is not at the top of the page')
        title=re.fullmatch(r'# (.+?) · (.+)',L[0]); pages.append({'id':page,'name':title[2],'book':title[1],'file':f,'audience':'gm' if gm else 'players','intro':{'from':1,'to':end(0,starts[0])}}); parent=None
        for n,((i,depth,name),(start,id)) in enumerate(zip(heads,want)):
            if not name.startswith(start.removeprefix('>')): stop(f'the heading {name!r} is not {start!r}')
            if top[n]: parent=id
            nxt=next((starts[k] for k in range(n+1,len(heads)) if top[k] or not top[n]),len(L)); to=end(starts[n],nxt); short=re.split(r' - |(?<!\d) · ',name)[0] if want[0][1][:4]!='hero' or page=='yourHero' else name.split(' · ')[1]
            all_='For Players Too' in ' '.join(L[i:i+3]); sections.append({'id':id,'page':page,'name':short,'audience':'gm' if gm and not all_ else 'players','file':f,'from':starts[n]+1,'to':to,**({} if top[n] else {'parent':parent})})
    ids=[x['id'] for x in pages+sections]
    if len(ids)!=len(set(ids)): raise SystemExit(f'sections.py: an id is used twice: {sorted({i for i in ids if ids.count(i)>1})}')
    return {'setting':setting,'pages':pages,'sections':sections}
def files(): return {s:dump(book(s))+'\n' for s in SETTINGS}
def compare():
    """What is different between the files and the pages: a list of problems."""
    out=[]
    for s,new in files().items():
        f=f'{ROOT}/data/sections/{s}.json'
        if not os.path.exists(f) or open(f,encoding='utf-8').read()!=new: out.append(f'sections/{s}.json does not say the same as the pages: run "python3 tools/sections.py"')
    return out
if __name__=='__main__':
    if any(a in('-h','--help') for a in sys.argv[1:]): print(__doc__)
    elif '--check' in sys.argv: p=compare(); print('\n'.join(p) or 'sections: OK'); sys.exit(bool(p))
    else:
        os.makedirs(ROOT+'/data/sections',exist_ok=True); new=files()
        for s,t in new.items(): open(f'{ROOT}/data/sections/{s}.json','w',encoding='utf-8').write(t)
        print(f'{len(new)} lists written in data/sections')
