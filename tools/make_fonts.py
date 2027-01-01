# 영문 글자판 아래에 한글 2350자를 이어 붙이고, 글자 자리를 ko.bin에 적는다
import struct,os,sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageFont,ImageDraw
G=r'C:\Program Files (x86)\Steam\steamapps\common\Heroes of Might & Magic III - HD Edition\data\LOC\EN'
SERIF=r'C:\Windows\Fonts\NotoSerifKR-VF.ttf'; SANS=r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
# 이름: (x2 글자 크기, 기본 글꼴, 굵기, SD 폭)
F={'BIGFONT.FNT':(34,SERIF,'Bold',16),'CALLI10R.FNT':(23,SERIF,'SemiBold',11),'CREDITS.FNT':(42,SERIF,'Bold',20),'HISCORE.FNT':(34,SERIF,'Bold',16),'MEDFONT.FNT':(28,SERIF,'SemiBold',13),'SMALFONT.FNT':(22,SERIF,'SemiBold',10),'TIMES08R.FNT':(21,SERIF,'SemiBold',10),'TINY.FNT':(16.5,SANS,'Medium',8),'VERD10B.FNT':(24,SANS,'Bold',12)}
H=[bytes([a,b]).decode('euc-kr') for a in range(0xb0,0xc9) for b in range(0xa1,0xff)]
CAP={}
def one(job):
    n,x,out=job; s,face,wt,sdw=F[n]; f=ImageFont.truetype(face,s*x/2); f.set_variation_by_name(wt)
    im=Image.open(f'{G}/fonts_x{x}/{n}.png').convert('RGBA'); cap={int(l.split()[0]):list(map(int,l.split())) for l in open(f'{G}/fonts_x{x}/{n}.txt') if l.strip()}[65][3]
    # 한글의 가운데를 대문자의 가운데보다 아주 조금 아래에 둔다
    box=f.getbbox('가힣를뷁',anchor='ls'); up=round((cap-box[1]-box[3])/2-0.0*cap) ; top0=cap/2+(-box[1]+box[3])/2-0.02*s*x/2
    pad=4; cells=[]
    for c in H: cells.append((c,f.getbbox(c,anchor='ls')))
    cw=max(b[2]-b[0] for _,b in cells)+2*pad; ch=max(b[3]-b[1] for _,b in cells)+2*pad
    W=max(im.width,2048 if cw*ch*2350>1024*2048 else 1024); W=min(W,2048); per=W//cw; rows=-(-2350//per); h=im.height+rows*ch; h=-(-h//256)*256
    A=Image.new('RGBA',(W,h),(254,254,254,0)); A.paste(im,(0,0)); m=Image.new('L',(W,h),0); d=ImageDraw.Draw(m); rec=[]
    base=-box[1]; asc=round(top0)
    for i,(c,b) in enumerate(cells):
        px,py=(i%per)*cw,im.height+(i//per)*ch; d.text((px+pad-b[0],py+pad-b[1]),c,font=f,fill=255,anchor='ls')
        top=asc-(b[1]-box[1])            # 기준선에서 글자 꼭대기까지
        rec.append(struct.pack('<HHHHh',px,py,b[2]-b[0],b[3]-b[1],top))
    w=Image.new('RGBA',(W,h),(254,254,254,255)); w.putalpha(m); A.paste(w.crop((0,im.height,W,h)),(0,im.height))
    os.makedirs(f'{out}/fonts_x{x}',exist_ok=True); A.save(f'{out}/fonts_x{x}/{n}.png',optimize=False,compress_level=7)
    # 구식(SD) 화면용 점 글자
    hh=open(os.path.join(os.path.dirname(__file__),'..','work','orig',n),'rb').read()[5]; ss=min(sdw*1.08,hh*0.95); g=ImageFont.truetype(SANS,round(ss)); g.set_variation_by_name('Medium'); sd=bytearray()
    if x==2:
        for c in H:
            t=Image.new('L',(sdw,hh),0); ImageDraw.Draw(t).text((sdw/2,hh/2),c,font=g,fill=255,anchor='mm'); sd+=bytes(255 if v>105 else 0 for v in t.tobytes())
    return n,x,sdw,hh,A.size,b''.join(rec),bytes(sd)
if __name__=='__main__':
    out=sys.argv[1]; jobs=[(n,x,out) for n in F for x in(2,3)]
    with ProcessPoolExecutor(6) as e: R=list(e.map(one,jobs))
    for x in(2,3):
        b=b'H3KO'+struct.pack('<I',9)
        for n,X,sdw,hh,sz,rec,sd in R:
            if X==x: b+=n.encode().ljust(16,b'\0')+struct.pack('<II',sdw,hh)+rec; print(n,x,sz,os.path.getsize(f'{out}/fonts_x{x}/{n}.png'))
        open(f'{out}/fonts_x{x}/ko.bin','wb').write(b)
    open(f'{out}/fonts_x2/ko_sd.bin','wb').write(b''.join(r[6] for r in R if r[1]==2)); 
