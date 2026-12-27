#!/usr/bin/env python3
"""Publishes the version you are on: checks the data, adds and pushes the tag if it is not there yet, and makes a GitHub release with crit-and-run-data.zip.
The zip has data, rules and CHANGELOG.md, for apps. The newest one is always at https://github.com/riboniOE/crit-and-run/releases/latest/download/crit-and-run-data.zip
Run it on main, after the pull request is merged. It needs the GitHub command line, gh.
Usage: python3 tools/release.py             publish
       python3 tools/release.py --dry-run   check and make the zip and the notes in a temporary folder, but publish nothing"""
import json,os,re,subprocess,sys,tempfile
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DRY='--dry-run' in sys.argv
if any(a!='--dry-run' for a in sys.argv[1:]): print(__doc__); sys.exit(not {'-h','--help'}&set(sys.argv))
def run(*c,ok=False):
    r=subprocess.run(c,cwd=ROOT,capture_output=True,text=True)
    if r.returncode and not ok: sys.exit(f"release.py: {' '.join(c)} failed:\n{r.stdout}{r.stderr}")
    return '' if r.returncode else r.stdout.strip()
def stop(why):
    print('release.py: '+why)
    if not DRY: sys.exit(1)
version=json.load(open(ROOT+'/data/system.json',encoding='utf-8'))['version']; tag='v'+version
run('git','fetch','--tags','origin'); head=run('git','rev-parse','HEAD'); tagged=run('git','rev-parse','-q','--verify',tag+'^{commit}',ok=True)
if run('git','status','--porcelain'): stop('some changes are not committed.')
if head!=run('git','rev-parse','origin/main'): stop('this is not the newest commit of main on GitHub.')
if tagged and tagged!=head: stop(f'{tag} is already the tag of another commit, {tagged[:7]}. A new version needs a new number.')
if run('gh','release','view',tag,ok=True): stop(f'{tag} already has a release.')
log=open(ROOT+'/CHANGELOG.md',encoding='utf-8').read()
if re.search('^## Next version',log,re.M): stop('CHANGELOG.md still has "Next version". Give it the number.')
notes=re.search(rf'^## {re.escape(tag)} .*?\n(.+?)(?=^## |\Z)',log,re.M|re.S)
if not notes: sys.exit(f'release.py: CHANGELOG.md has nothing about {tag}.')
print(run(sys.executable,ROOT+'/tools/check_data.py').split('\n')[-1])
tmp=tempfile.mkdtemp(); z,n=tmp+'/crit-and-run-data.zip',tmp+'/notes.md'; run('git','archive','--format=zip','--prefix=crit-and-run/','-o',z,'HEAD','data','rules','CHANGELOG.md'); open(n,'w',encoding='utf-8').write(notes[1].strip()+'\n')
if DRY: print(f'{tag}, nothing published. Look at {z} and {n}'); sys.exit()
if not tagged: run('git','tag',tag)
run('git','push','origin',tag); print(run('gh','release','create',tag,z,'--verify-tag','--title',f'Crit & Run {tag}','--notes-file',n))
