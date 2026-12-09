"""Clean SRT plus optional authored word emphasis in a safe low-center band."""
from functools import lru_cache
from pathlib import Path
from PIL import ImageDraw,ImageFont
try:
    import os
    OSFONT=os.getenv('KAMPUNG_FONT','')
except ImportError:
    OSFONT=''
FONTS=(OSFONT,'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
       '/System/Library/Fonts/Supplemental/Arial Bold.ttf','C:/Windows/Fonts/arialbd.ttf',
       'DejaVuSans-Bold.ttf')
@lru_cache(maxsize=24)
def font(px):
    for f in FONTS:
        if f:
            try:return ImageFont.truetype(f,px)
            except OSError:pass
    return ImageFont.load_default(size=px)

def token_lines(tokens, measure, maxpx):
    lines=[]; a=[]
    for token in tokens:
        if a and measure(' '.join(x[1] for x in a+[token]))>maxpx:
            lines.append(a);a=[]
        a.append(token)
    if a:lines.append(a)
    return lines

def measure_lines(text,w):
    f=font(round(.040*w))
    return token_lines(enumerate(text.split()),f.getlength,w*.72)

def paint(img,cues,t,rimba=False):
    active=None
    row=next((b for b in cues if b['start']<=t<b['end']),None)
    if row is None:return
    w,h=img.size; f=font(round(.040*w)); d=ImageDraw.Draw(img)
    lines=measure_lines(row['text'],w)
    line=round(w*.061); y=round(h*.769-(len(lines)-1)*line*.5)
    words=row.get('words') or []
    if words:
        active=max((i for i,x in enumerate(words) if x['t']<=t),default=-1)
    if row.get('speaker'):
        tag=font(round(.021*w))
        d.text((w/2,y-line*.79),row['speaker'].upper(),font=tag,anchor='mm',fill='#e3c5a4',
               stroke_width=max(1,w//390),stroke_fill='#382b35')
    for i,a in enumerate(lines):
        st=' '.join(k[1] for k in a); start=(w-f.getlength(st))/2
        for j,(idx,word) in enumerate(a):
            co='#f0dfc7' if active is None or idx<=active else '#c9b1a5'
            if active is not None and idx==active:co='#ffd094'
            if rimba:co=('#f5f1e8' if active is None or idx<=active else '#b6b4af') if idx!=active else '#fff7e4'
            offset=f.getlength(' '.join(b[1] for b in a[:j])+(' ' if j else ''))
            d.text((start+offset,y+i*line),word,font=f,fill=co,anchor='lm',stroke_width=max(1,w//465),stroke_fill='#382c35')

def fmt(t):
    q=round(t*1000)
    return f"{q//3600000:02d}:{q//60000%60:02d}:{q//1000%60:02d},{q%1000:03d}"

def srt(path,plan,shots,enabled=True):
    rows=[]
    if enabled:
        for e,s in zip(plan['timeline'],shots):
            for b in s.get('captions',[]):
                lines=[' '.join(z[1] for z in a) for a in measure_lines(b['text'],1080)]
                rows.append(f"{len(rows)+1}\n{fmt(e['start']+b['start'])} --> {fmt(min(e['end'],e['start']+b['end']))}\n"+'\n'.join(lines))
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text('\n\n'.join(rows)+ ('\n' if rows else ''),encoding='utf-8')
