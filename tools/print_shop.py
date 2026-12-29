#!/usr/bin/env python3
"""Makes the GM Screens for a print shop in pdf/, from the GM Screen PDFs and covers/<setting>-gm-screen-print.jpg. Run gm_screen.py first.
Page 1 is the players' side, page 2 the GM's side, each 840 x 297 mm in one piece, plus 3 mm of bleed. Small fold marks lie in the bleed, so they are cut off.
The colors are CMYK (FOGRA39, coated paper, about 300% ink at most). Dark text is pure black ink, so it stays sharp.
Usage: python3 tools/print_shop.py [output folder] [setting, like Wild-West]"""
import io,os,sys,zlib; import numpy as np; from PIL import Image,ImageCms; from pypdf import PdfReader,PdfWriter,PageObject,Transformation
from pypdf.generic import *
from build_pdf import ROOT,SETTINGS
HERE=os.path.dirname(os.path.abspath(__file__)); Image.MAX_IMAGE_PIXELS=None; N=NameObject; mm=72/25.4; W,H=846*mm,303*mm
def finish(p,w,color):
    # a fold mark at the top and bottom of each fold, 2 mm long, only in the bleed
    ops='q %s RG 0.5 w '%color+' '.join(f'{(3+210*i)*mm:.3f} {y0*mm:.3f} m {(3+210*i)*mm:.3f} {y1*mm:.3f} l S' for i in(1,2,3) for y0,y1 in((0,2),(301,303)))+' Q'
    s=DecodedStreamObject(); s.set_data(ops.encode()); q=PageObject.create_blank_page(width=W,height=H); q[NameObject('/Contents')]=s; p.merge_page(q)
    p.mediabox=p.cropbox=p.bleedbox=RectangleObject((0,0,W,H)); p.trimbox=p.artbox=RectangleObject((3*mm,3*mm,W-3*mm,H-3*mm))
def sides(setting):
    """Both sides in RGB, with the version"""
    im=Image.open(f'{ROOT}/covers/{setting.lower()}-gm-screen-print.jpg'); d=open(f'{ROOT}/covers/{setting.lower()}-gm-screen-print.jpg','rb').read()
    x=StreamObject(); x._data=d; x.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Image'),NameObject('/Width'):NumberObject(im.width),NameObject('/Height'):NumberObject(im.height),NameObject('/ColorSpace'):NameObject('/DeviceRGB'),NameObject('/BitsPerComponent'):NumberObject(8),NameObject('/Filter'):NameObject('/DCTDecode')})
    f=PageObject.create_blank_page(width=W,height=H); c=DecodedStreamObject(); c.set_data(f'q {W:.4f} 0 0 {H:.4f} 0 0 cm /Art Do Q'.encode())
    f[NameObject('/Resources')]=DictionaryObject({NameObject('/XObject'):DictionaryObject({NameObject('/Art'):x})}); f[NameObject('/Contents')]=c; finish(f,None,'1 1 1')
    r=PdfReader(f'{ROOT}/pdf/Crit-and-Run-{setting}-GM-Screen.pdf'); g=PageObject.create_blank_page(width=W,height=H)
    for i,n in enumerate((0,2,4,6)):
        p=r.pages[n]; b=p.mediabox; g.merge_transformed_page(p,Transformation().scale(210*mm/float(b.width),297*mm/float(b.height)).translate((3+210*i)*mm,3*mm))
    finish(g,None,'0 0 0'); return f,g,r.metadata.title.split(' - ')[0]
fo=ImageCms.getOpenProfile(HERE+'/FOGRA39L_coated.icc'); sr=ImageCms.createProfile('sRGB'); B=ImageCms.Flags.BLACKPOINTCOMPENSATION
to=ImageCms.buildTransform(sr,fo,'RGB','CMYK',renderingIntent=1,flags=B); back=ImageCms.buildTransform(fo,sr,'CMYK','RGB',renderingIntent=1,flags=B)
FIX={(1,19,45):(100,75,30,70),(0,122,250):(90,50,0,0),(80,103,138):(65,45,20,20),(255,176,32):(0,36,90,0),(255,122,217):(2,62,0,0),(255,255,255):(0,0,0,0),(0,0,0):(0,0,0,100)}; NAVY=(1,19,45)
def ink(c): return FIX.get(c) or tuple(round(v/2.55) for v in to.apply(Image.new('RGB',(1,1),c)).getpixel((0,0)))
def art(im):
    """Neon colors that ink can't reach lose the small trace of a second ink that would dull them"""
    out=[]
    for y in range(0,im.height,512):
        t=im.crop((0,y,im.width,min(y+512,im.height))); c=to.apply(t); a=np.asarray(c).astype('f4'); d=np.abs(np.asarray(back.apply(c)).astype('f4')-np.asarray(t)).max(2,keepdims=True); g=np.clip((d-12)/45,0,1)
        a[...,:3]*=1-g*.85*np.clip(1-a[...,:3]/64,0,1); top=a[...,:3].max(2,keepdims=True); a[...,:3]=np.where((a[...,:3]==top)&(top>70),a[...,:3]*(1+.07*g),a[...,:3]); out.append(np.clip(a+.5,0,255).astype('u1'))
    a=np.concatenate(out); tac=a.astype('u2').sum(2)/2.55; assert tac.max()<=300,f'too much ink: {tac.max():.0f}%'; return Image.fromarray(a,'CMYK')
def ops(st,r):
    cs=ContentStream(st,r); new=[]; cur=None; stack=[]; k=lambda c:[FloatObject(v/100) for v in c]
    for o,op in cs.operations:
        if op==b'q': stack.append(cur)
        if op==b'Q': cur=stack.pop()
        if op in(b'rg',b'RG'):
            c=tuple(round(float(x)*255) for x in o)
            if op==b'rg': cur=c
            new.append((k(ink(c)),b'k' if op==b'rg' else b'K')); continue
        assert op not in(b'g',b'G',b'cs',b'CS',b'sc',b'scn',b'sh'),op
        if op in(b'Tj',b'TJ') and cur==NAVY: new+=[([N('/InkOver')],b'gs'),(k((0,0,0,100)),b'k'),(o,op),(k(ink(NAVY)),b'k'),([N('/InkOut')],b'gs')] # black text prints over the light boxes, so no white gaps show
        else: new.append((o,op))
    cs.operations=new; return cs
def intent(w):
    w._root_object[N('/OutputIntents')]=ArrayObject([DictionaryObject({N('/Type'):N('/OutputIntent'),N('/S'):N('/GTS_PDFX'),N('/OutputConditionIdentifier'):TextStringObject('FOGRA39'),N('/OutputCondition'):TextStringObject('Coated paper, ISO 12647-2:2004'),N('/RegistryName'):TextStringObject('http://www.color.org'),N('/Info'):TextStringObject('Coated FOGRA39 (ISO 12647-2:2004)')})])
def main(out,s):
    os.makedirs(out,exist_ok=True); f,g,v=sides(s); n=s.replace('-',' '); w=PdfWriter(); w.add_page(f); w.add_page(g); w.compress_identical_objects(); b=io.BytesIO(); w.write(b); w=PdfWriter(clone_from=b)
    for i,p in enumerate(w.pages):
        p[N('/Contents')]=w._add_object(ops(p.get_contents(),w)); xo=p['/Resources']['/XObject']
        if i: g=p['/Resources']['/ExtGState'].get_object(); g[N('/InkOver')]=DictionaryObject({N('/op'):BooleanObject(True),N('/OPM'):NumberObject(1)}); g[N('/InkOut')]=DictionaryObject({N('/op'):BooleanObject(False),N('/OPM'):NumberObject(0)})
        for k in xo:
            x=xo[k].get_object(); assert x['/Subtype']=='/Image'
            if i==0: im=art(Image.open(f'{ROOT}/covers/{s.lower()}-gm-screen-print.jpg').convert('RGB'))
            else: # the logo: white stays white, the mask stays
                im=Image.frombytes('RGB',(x['/Width'],x['/Height']),x.get_data()); m=x.get('/SMask'); a=np.asarray(to.apply(im)).copy()
                for c in((0,122,250),(255,176,32),(255,255,255),(1,19,45),(253,253,253)): a[np.abs(np.asarray(im).astype(int)-c).max(2)<6]=[round(v*2.55) for v in (FIX.get(c) or (0,0,0,0))]
                im=Image.fromarray(a,'CMYK')
            y=StreamObject(); y.update({N('/Type'):N('/XObject'),N('/Subtype'):N('/Image'),N('/Width'):NumberObject(im.width),N('/Height'):NumberObject(im.height),N('/ColorSpace'):N('/DeviceCMYK'),N('/BitsPerComponent'):NumberObject(8)})
            if i==0:
                b=io.BytesIO(); im.save(b,'JPEG',quality=94,subsampling=0,dpi=(300,300)); y._data=b.getvalue(); y[N('/Filter')]=N('/DCTDecode'); y[N('/Decode')]=ArrayObject([NumberObject(v) for v in(1,0)*4]) # these JPEGs hold the inks upside down
            else: y._data=zlib.compress(im.tobytes(),9); y[N('/Filter')]=N('/FlateDecode'); y[N('/SMask')]=x.raw_get('/SMask')
            xo[k]=w._add_object(y)
        if '/Group' in p: del p['/Group']
    for i,t in enumerate(("players' side","GM's side")): w.add_outline_item(f'{n}, {t}',i)
    w.compress_identical_objects(remove_unreferenced=True); intent(w); w.add_metadata({'/Title':f'{v} - {n} - GM Screen, print shop, CMYK'}); f=f'{out}/Crit-and-Run-{s}-GM-Screen-Print-Shop-CMYK.pdf'; w.write(f); print(f'{v}: the print-shop GM Screen for {n}, {os.path.getsize(f)//1024} KB')
if __name__=='__main__':
    a=sys.argv[1:]
    if any(x.startswith('-') for x in a): print(__doc__); sys.exit()
    for s in a[1:] or ('Medieval',*SETTINGS): main(os.path.abspath(a[0]) if a else ROOT+'/pdf',s)
