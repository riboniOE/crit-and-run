#!/usr/bin/env python3
"""Makes the PDFs in pdf/ from the pages in design/, plus a preview picture for each setting: one All Books PDF and the four separate books. Each All Books PDF starts with its cover from covers/. The separate books have no cover, so a book of 2 pages prints on one sheet. It stops if a page no longer fits on A4, or if text is cut off in a box.
Usage: python3 tools/build_pdf.py [output folder]"""
import os,re,shutil,sys,tempfile
from playwright.sync_api import sync_playwright
from pypdf import PdfReader,PdfWriter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DESIGN=ROOT+'/design'; A=DESIGN+'/assets/'
# Claude Design stores pictures and fonts under these names
ASSETS={'cdfeee439625c12cb66e6954d2b65fde':'logo.png','fcc80497af6a0223fe794e59eb7fbb81':'SpaceGrotesk_700Bold.ttf','df1d1879a9fbe8b9c61d50cc71a79bff':'Inter_400Regular.ttf','c80828124716e796988e28a1a09d271d':'Inter_700Bold.ttf'}
BOOKS=[('Hero-Handbook',"Hero's Handbook",[('Main','Your Hero'),('Page2','How To Play')]),
       ('Game-Master-Handbook',"Game Master's Handbook",[('GM1','Run The Game'),('GM2','Game Tables')]),
       ('Enemies-Handbook','Enemies Handbook',[('Monsters1','Build The Challenges'),('Monsters2','Bestiary')]),
       ('Compendium-Handbook','Compendium Handbook',[('Compendium1','Starter Heroes'),('Compendium2','Veteran Heroes'),('Compendium3','First Mission'),('Compendium4','First Playtest')])]
# setting: how its pages start in design. Core pages are the same in every setting
SETTINGS={'Cyberpunk':'Cyber','Wild-West':'West','Buccaneering':'Pirate','Outer-Space':'Space','Folclore':'Folk','Nightmare':'Night'}
CORE={'Page2','GM1','GM2'}
def browser(p):
    path=os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chrome')
    return p.chromium.launch(executable_path=path) if path else p.chromium.launch()
def page_html(name):
    m=open(f'{DESIGN}/{name}.dc.html',encoding='utf-8').read()
    for k,f in ASSETS.items(): m=m.replace('/_blob/'+k,'file://'+A+f)
    assert '/_blob/' not in m,f'{name}: a picture or font is missing from design/assets'
    m=re.sub(r'<script.*?</script>','',m,flags=re.S)
    for t in ('<x-dc>','</x-dc>','<helmet>','</helmet>'): m=m.replace(t,'')
    return m.replace('</style>','@page{size:794px 1123px;margin:0}html,body{margin:0}\n</style>',1)
def main(out,setting=None):
    first=SETTINGS.get(setting,''); books=[(f,t,[(n if n in CORE else first+n,x) for n,x in l]) for f,t,l in BOOKS]; game=setting or 'Medieval'; name_all=f'Crit-and-Run-{game}-All-Books'
    os.makedirs(out,exist_ok=True); tmp=tempfile.mkdtemp()
    version=re.search(r'>(v\d[\d.]*)</span>',open(f'{DESIGN}/Main.dc.html',encoding='utf-8').read()).group(1)
    everything=PdfWriter(); n=1; shots=[] # page 0 is the cover
    with sync_playwright() as p:
        b=browser(p); pg=b.new_page(viewport={'width':794,'height':1123},offline=True) # offline, so every page uses the fonts in design/assets
        cover=f'{ROOT}/covers/{(setting or "Medieval").lower()}-portrait.jpg'; assert os.path.exists(cover),f'{cover} is missing'
        h=f'{tmp}/cover.html'; open(h,'w').write(f'<style>@page{{size:794px 1123px;margin:0}}body{{margin:0}}img{{display:block;width:794px;height:1123px}}</style><img src="file://{cover}">')
        pg.goto('file://'+h); pg.pdf(path=f'{tmp}/cover.pdf',width='794px',height='1123px',print_background=True,page_ranges='1')
        everything.append(f'{tmp}/cover.pdf',import_outline=False); everything.add_outline_item('Cover',0)
        for file,title,pages in books:
            book=PdfWriter()
            for name,_ in pages:
                h=f'{tmp}/{name}.html'; open(h,'w',encoding='utf-8').write(page_html(name))
                pg.goto('file://'+h); pg.evaluate('document.fonts.ready.then(()=>1)'); pg.wait_for_timeout(700)
                high,last=pg.evaluate("(()=>{const q=document.querySelector('.qq');return [q.scrollHeight,Math.max(...[...q.querySelectorAll('*')].map(e=>e.getBoundingClientRect().bottom+(e.classList.contains('mod')?6.5:0)))]})()")
                assert high<=1123 and last<=1108,f'{name} is too long: the last line or frame ends at {last:.0f} px, the limit is 1108'
                cut=pg.evaluate("[...document.querySelectorAll('.qq *')].filter(e=>/hidden|clip/.test(getComputedStyle(e).overflowY)&&e.clientHeight>0&&e.scrollHeight>e.clientHeight+1).map(e=>e.innerText.slice(0,40).replace(/\\s+/g,' '))")
                assert not cut,f'{name}: text is cut off at the bottom of the box "{cut[0]}..."'
                pg.pdf(path=f'{tmp}/{name}.pdf',width='794px',height='1123px',print_background=True,margin=dict(top='0',right='0',bottom='0',left='0'),page_ranges='1')
                pg.screenshot(path=f'{tmp}/{name}.png'); shots.append(f'{tmp}/{name}.png')
                book.append(f'{tmp}/{name}.pdf'); everything.append(f'{tmp}/{name}.pdf',import_outline=False)
            top=everything.add_outline_item(title,n)
            for i,(_,t) in enumerate(pages): everything.add_outline_item(t,n+i,parent=top)
            n+=len(pages); label=f'{game} - {file}'.replace('-',' ').replace('   ',' - ')
            book.add_metadata({'/Title':f'Crit and Run {version} - {label}'})
            book.write(f'{out}/Crit-and-Run-{game}-{file}.pdf')
        everything.set_page_label(0,0,prefix='Cover'); everything.set_page_label(1,n-1,style='/D',start=1) # so page 7 is still page 7
        everything.compress_identical_objects(); everything.add_metadata({'/Title':f'Crit and Run {version} - {(setting or "Medieval").replace("-"," ")} - All Books'}); everything.write(f'{out}/{name_all}.pdf')
        pg.set_viewport_size({'width':1990,'height':1140}); h=f'{tmp}/preview.html'
        open(h,'w').write('<body style="margin:0;padding:14px;background:#C9D6EA;display:grid;grid-template-columns:repeat(5,1fr);gap:14px">'+''.join(f'<img src="file://{s}" style="width:100%;display:block">' for s in shots))
        pg.goto('file://'+h); pg.wait_for_timeout(500); pg.screenshot(path=f"{out}/preview{'-'+setting.lower() if setting else ''}.jpg",type='jpeg',quality=82,full_page=True); b.close()
    assert len(PdfReader(f'{out}/{name_all}.pdf').pages)==n
    shutil.rmtree(tmp); print(f'{version}: a cover and {n-1} pages, five PDFs and a preview for {game} in {out}')
if __name__=='__main__' and any(x.startswith('-') for x in sys.argv[1:]): print(__doc__); sys.exit()
if __name__=='__main__':
    for s in (None,*SETTINGS): main(os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else ROOT+'/pdf',s)
