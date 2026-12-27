#!/usr/bin/env python3
"""Writes a plain-text (Markdown) copy of every page, so git can show which sentence changed.
Usage: python3 tools/rules_text.py [design folder] [output folder]"""
import os,re,shutil,sys
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES=[('Main','01-your-hero'),('Page2','02-how-to-play'),('GM1','03-run-the-game'),('GM2','04-game-tables'),('Monsters1','05-build-the-challenges'),('Monsters2','06-bestiary'),
       ('Compendium1','07-starter-heroes'),('Compendium2','08-veteran-heroes'),('Compendium3','09-first-mission'),('Compendium4','10-first-playtest')]
SETTINGS={'cyberpunk':'Cyber','wild-west':'West','buccaneering':'Pirate','outer-space':'Space','folclore':'Folk','nightmare':'Night'}  # folder in rules: how its pages start in design. Core pages are only in rules itself
JS=r'''()=>{
const st=e=>getComputedStyle(e), sq=s=>s.replace(/[\s\u00a0]+/g,' ');
const flex=e=>/flex|grid/.test(st(e).display), hidden=e=>st(e).display==='none';
const blocky=e=>{const d=st(e).display;return !/^inline|contents/.test(d)};
const BR='\u0001', cap=s=>s.replace(/^[a-z]/,c=>c.toUpperCase());
const nice=s=>sq(s).replace(/\*\*\s*\*\*/g,' ').replace(/ ([,.;:])/g,'$1').replace(/([^\s●○☐*])(●)/g,'$1 $2').replace(/\s+/g,' ').replace(/\s*\u0001\s*/g,BR).trim().replace(/^\u0001+|\u0001+$/g,'');
const para=s=>nice(s).split(BR).join('  \n');
const GREY='rgb(80, 103, 138)', SGf=e=>/^"?Space Grotesk/.test(st(e).fontFamily);
// small titles inside boxes: written in the title font, not all in capitals
function title(e){const x=nice(e.textContent); if(!x||x.length>130||!/[a-z]/.test(x)||e.querySelector('table,ul,ol')||e.closest('table')||[...e.querySelectorAll('*')].some(c=>st(c).display.includes('grid'))) return false; let sg=0,all=0,first=null;
  const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT); while(w.nextNode()){const n=w.currentNode; const L=n.data.trim().length; if(!L) continue; const f=SGf(n.parentElement); if(first===null)first=f; all+=L; if(f) sg+=L;}
  const bg=st(e).backgroundColor; const dark=!/rgba\(0, 0, 0, 0\)|rgb\(255, 255, 255\)/.test(bg); return !!first&&(sg/all>0.8||(dark&&flex(e)&&sg/all>0.1)); }
// small drawn shapes: checkboxes and AP circles
const shape=e=>{ if(e.tagName!=='SPAN'||e.textContent.trim()) return null; const r=e.getBoundingClientRect(),c=st(e);
  if(r.width<4||r.width>24||r.height>24||Math.abs(r.width-r.height)>3) return null;
  if(parseFloat(c.borderRadius)>=r.width/2-1||c.borderRadius==='50%'){const f=c.backgroundColor;return /rgba\(0, 0, 0, 0\)|rgb\(255, 255, 255\)/.test(f)?'○':'●';}
  return parseFloat(c.borderTopWidth)>0?'☐':null; };
function inl(n){
  if(n.nodeType===3) return sq(n.data); if(n.nodeType!==1||hidden(n)) return '';
  const t=n.tagName; if(t==='IMG'||t==='SCRIPT'||t==='STYLE') return ''; if(t==='BR') return BR;
  const s=shape(n); if(s) return s+(s==='☐'?' ':'');
  let kids=[...n.childNodes].map(k=>[k,inl(k)]).filter(k=>k[1]!=='');
  let out;
  if(flex(n)){const p=kids.filter(k=>k[1].trim()).map(k=>k[1].trim()); const sh=p.every(x=>/^[●○☐]$/.test(x)); out=p.join(sh?'':' · ');}
  else out=kids.map(([k,x])=>k.nodeType===1&&blocky(k)?' '+x+' ':x).join('');
  if((t==='B'||t==='STRONG')&&out.trim()){const a=out.match(/^\s*/)[0],b=out.match(/\s*$/)[0];return a+'**'+out.trim().replace(/\*\*/g,'')+'**'+b;}
  if(t==='SPAN'&&st(n).color===GREY&&st(n.parentElement).color!==GREY&&out.trim()&&!/\*/.test(out)&&n.closest('td,li,p')){const a=out.match(/^\s*/)[0],b=out.match(/\s*$/)[0];return a+'*'+out.trim()+'*'+b;}
  return out; }
function table(t){
  const cell=c=>nice(inl(c)).split(BR).join(' · ').replace(/\|/g,'\\|');
  const rows=[...t.rows].map(r=>{const o=[];for(const c of r.cells){o.push(cell(c));for(let i=1;i<c.colSpan;i++)o.push('');}return [r,o];});
  const w=Math.max(...rows.map(r=>r[1].length)); const L=o=>'| '+[...o,...Array(w-o.length).fill('')].join(' | ')+' |';
  const out=[]; let i=0; const head=rows[0]&&(rows[0][0].parentElement.tagName==='THEAD'||[...rows[0][0].cells].every(c=>c.tagName==='TH'));
  out.push(L(head?rows[i++][1].map(x=>x.replace(/\*\*/g,'')):Array(w).fill(' '))); out.push('|'+Array(w).fill('---').join('|')+'|');
  for(;i<rows.length;i++){const [r,o]=rows[i]; const h=r.parentElement.tagName==='THEAD'; out.push(L(o.map((x,k)=>{const c=r.cells[k];return x&&!x.includes('**')&&((c&&c.tagName==='TH')||h||r.cells.length===1)?'**'+x+'**':x;})));}
  return [out.join('\n')]; }
const hasBlock=e=>[...e.children].some(c=>!hidden(c)&&(blocky(c)||hasBlock(c)));
const heavy=e=>e.matches('table,ul,ol,h1,h2,h3')||!!e.querySelector('table,ul,ol,h1,h2,h3');
function blocks(e){
  if(e.nodeType===3){const x=nice(e.data);return x?[x]:[];} if(e.nodeType!==1||hidden(e)) return [];
  const t=e.tagName; if(/^(IMG|SCRIPT|STYLE)$/.test(t)) return []; if(e.matches('.mod>.tab')) return ['*'+nice(e.textContent)+':*']; /* the side tab of a module frame */ if(t==='TABLE') return e.rows.length?table(e):[];
  if(/^H[123]$/.test(t)){const k=[...e.children].filter(c=>c.textContent.trim()); const n=e.querySelector('.nt');
    if(n){const c=e.cloneNode(true);c.querySelector('.nt').remove();const a=cap(nice(c.textContent)),d=nice(n.textContent);return ['## '+a+(d?'\n\n*'+d+'*':'')];}
    if(flex(e)&&k.length>1){const d=k.slice(1).map(x=>nice(x.textContent)).filter(Boolean).join(' · ');return ['## '+cap(nice(k[0].textContent))+(d?'\n\n*'+d+'*':'')];}
    const x=cap(nice(e.textContent));return x?['## '+x]:[];}
  if(t==='UL'||t==='OL') return [[...e.children].map((li,i)=>(t==='OL'?(i+1)+'. ':'- ')+nice(inl(li))).join('\n')];
  {const n=t==='P'?e.querySelector(':scope>.nt'):null; if(n&&SGf(e)){const c=e.cloneNode(true);c.querySelector('.nt').remove();return ['### '+cap(nice(c.textContent))+'\n\n*'+nice(inl(n)).replace(/\*/g,'')+'*'];}}  // small title with a note
  if(title(e)){const x=flex(e)?nice(inl(e)):nice(inl(e)); return ['### '+x.replace(/\*/g,'').split(BR).join(' ')];}
  if(st(e).display.includes('grid')&&!heavy(e)){const n=st(e).gridTemplateColumns.split(' ').length,k=[...e.children]; if(n>=4&&k.length>=2*n&&k.length%n===0&&k.every(c=>nice(c.textContent).length<=30)){
    const o=[];for(let i=0;i<k.length;i+=n)o.push('| '+k.slice(i,i+n).map((c,j)=>{const x=nice(c.textContent);return i&&!j?'**'+x+'**':x;}).join(' | ')+' |'); o.splice(1,0,'|'+Array(n).fill('---').join('|')+'|'); return [o.join('\n')];}}
  {const k=[...e.children].filter(c=>nice(c.textContent)); if(t!=='P'&&k.length===2&&!heavy(e)&&k.every(c=>!hasBlock(c)&&blocky(c))&&title(k[0])&&nice(k[0].textContent).length<=30&&nice(k[1].textContent).length<=170) return ['**'+nice(k[0].textContent)+':** '+para(inl(k[1])).replace(/^\*|\*$/g,'')];}
  if(!hasBlock(e)&&!flex(e)||t==='P'&&!heavy(e)){const x=para(inl(e));return x&&!/^[☐○●\s·]+$/.test(x)?[x]:(/[○●]/.test(x)?[x]:[]);}
  if(flex(e)&&!heavy(e)){const p=[...e.childNodes].map(c=>nice(inl(c)).split(BR).join(' ')).filter(x=>x&&!/^[☐·\s]+$/.test(x)); const sum=p.join(' · ');
    const col=/column/.test(st(e).flexDirection)&&st(e).display.includes('flex');
    if(!col&&(sum.length<=170||p.every(x=>x.length<=46))) return sum?[sum]:[];}
  const out=[]; let run=''; const flush=()=>{const x=para(run);if(x&&!/^[☐·\s]+$/.test(x))out.push(x);run='';};
  for(const c of e.childNodes){ if(c.nodeType===3||(c.nodeType===1&&!blocky(c)&&!hasBlock(c)&&!flex(e))) run+=inl(c); else {flush();out.push(...blocks(c));} } flush(); if(e.matches('.mod')&&e.nextElementSibling) out.push('*Core:*'); return out; }
const q=document.querySelector('.qq')||document.body; const out=[]; let ver=''; const hd=q.querySelector('header');
if(hd){const img=hd.querySelector('img'); const all=[...hd.querySelectorAll('span')].map(s=>s.textContent.trim()).filter(Boolean); ver=all.find(x=>/^v\d[\d.]*$/.test(x))||''; const tags=all.filter(x=>x!==ver);  // the version stays out, so only rule changes show up
  const title=[...hd.querySelectorAll('p,h1,h2,div')].filter(x=>!x.querySelector('img')&&!x.querySelector('p,div,h1')).map(x=>nice(x.textContent)).filter(x=>x&&!all.includes(x)).sort((a,b)=>b.length-a.length)[0]||nice(hd.textContent);
  out.push('# '+title); if(tags.length) out.push('*'+tags.filter((x,i)=>tags.indexOf(x)===i).join(' · ')+'*'); }
for(const c of q.children) if(c!==hd) out.push(...blocks(c));
return [out.join('\n\n')+'\n', ver?q.innerText.replace(ver,''):q.innerText]; }'''
def browser(p):
    path=os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chrome')
    return p.chromium.launch(executable_path=path) if path else p.chromium.launch()
def clean(path):
    m=open(path,encoding='utf-8').read(); m=re.sub(r'<script.*?</script>','',m,flags=re.S)
    for t in ('<x-dc>','</x-dc>','<helmet>','</helmet>'): m=m.replace(t,'')
    return m
def words(s): return sorted(re.findall(r"[^\W_]+",s.lower()))
def main(src,out,pages):
    os.makedirs(out,exist_ok=True); bad=0
    with sync_playwright() as p:
        b=browser(p); pg=b.new_page(viewport={'width':794,'height':1123})
        for page,name in pages:
            f=f'{src}/{page}.dc.html'
            if not os.path.exists(f): continue
            pg.set_content(clean(f)); md,plain=pg.evaluate(JS)
            open(f'{out}/{name}.md','w',encoding='utf-8').write(re.sub(r'^(\*(\w+)\*)\n\n\*\2:\*$',r'\1',md,count=1,flags=re.M))  # a page with one label says it once
            a,c=words(plain),words(md.replace('*Core:*',''))
            if a!=c:
                from collections import Counter
                d1,d2=Counter(a)-Counter(c),Counter(c)-Counter(a); bad+=1; print(name,'CHECK missing',dict(d1),'extra',dict(d2))
        b.close()
    print('text copy written to',out,'' if not bad else f'({bad} pages to check)')
if __name__=='__main__' and any(x.startswith('-') for x in sys.argv[1:]): print(__doc__); sys.exit()
if __name__=='__main__':
    a=sys.argv[1:]; src=a[0] if a else ROOT+'/design'; out=a[1] if len(a)>1 else ROOT+'/rules'; main(src,out,PAGES)
    for s,first in SETTINGS.items(): main(src,f'{out}/{s}',[(first+p,n) for p,n in PAGES])
