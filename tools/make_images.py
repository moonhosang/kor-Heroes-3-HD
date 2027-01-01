# HD 그림 묶음에서 영문을 지우고 한글을 얹어 KO 묶음을 만든다. 바뀐 4x4 칸만 다시 압축하므로 나머지는 원본과 같다
import sys,os,io,struct; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../work/py']
import numpy as np,cv2,pak; from PIL import Image,ImageDraw,ImageFont,ImageFilter
from concurrent.futures import ProcessPoolExecutor
G=r'C:\Program Files (x86)\Steam\steamapps\common\Heroes of Might & Magic III - HD Edition\data\LOC\EN'; OUT=H+'/../build/KO'
SERIF=r'C:\Windows\Fonts\NotoSerifKR-VF.ttf'; SANS=r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def font(px,w='Black',face=SERIF): f=ImageFont.truetype(face,px); f.set_variation_by_name(w); return f

# ---- DXT 칸 압축 ----
def enc(block,dxt5): # block: n,16,4 (RGBA)
    n=len(block); c=block[...,:3].astype(np.float32); a=block[...,3]; m=c.mean(1,keepdims=True); d=c-m; cov=np.einsum('nki,nkj->nij',d,d); w,v=np.linalg.eigh(cov); ax=v[:,:,2]
    t=np.einsum('nki,ni->nk',d,ax); lo=m[:,0]+ax*t.min(1)[:,None]; hi=m[:,0]+ax*t.max(1)[:,None]
    def q(x): x=np.clip(x,0,255); return ((np.rint(x[:,0]*31/255).astype(np.uint32)<<11)|(np.rint(x[:,1]*63/255).astype(np.uint32)<<5)|np.rint(x[:,2]*31/255).astype(np.uint32))
    def u(x): r=(x>>11)&31; g=(x>>5)&63; b=x&31; return np.stack([(r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2)],-1).astype(np.float32)
    best=None
    for k in (0,1/16,1/8): # 양끝을 조금 안으로 당긴 것도 재 보고 오차가 작은 쪽을 쓴다
        p,r=q(hi+(lo-hi)*k),q(lo+(hi-lo)*k); s=p<r; c0=np.where(s,r,p); c1=np.where(s,p,r); A,B=u(c0),u(c1); pal=np.stack([A,B,(2*A+B)/3,(A+2*B)/3],1)
        e=((c[:,:,None]-pal[:,None])**2).sum(-1); i=e.argmin(-1); i=np.where((c0==c1)[:,None],0,i); er=np.take_along_axis(e,i[...,None],-1).sum((1,2))
        if best is None: best=[c0,c1,i,er]
        else:
            z=er<best[3]
            for j,x in enumerate((c0,c1,i,er)): best[j]=np.where(z if x.ndim==1 else z[:,None],x,best[j])
    c0,c1,i,_=best; bits=(i.astype(np.uint64)<<(2*np.arange(16,dtype=np.uint64))).sum(1).astype(np.uint32)
    col=np.zeros((n,8),np.uint8); col[:,0]=c0&255; col[:,1]=c0>>8; col[:,2]=c1&255; col[:,3]=c1>>8
    for j in range(4): col[:,4+j]=(bits>>(8*j))&255
    if not dxt5: return col
    a=a.astype(np.float32); a0=a.max(1); a1=a.min(1); P=np.stack([a0,a1]+[((7-j)*a0+j*a1)/7 for j in range(1,7)],1); ai=np.abs(a[:,:,None]-P[:,None]).argmin(-1); ai=np.where((a0==a1)[:,None],0,ai).astype(np.uint64)
    ab=(ai<<(3*np.arange(16,dtype=np.uint64))).sum(1); al=np.zeros((n,8),np.uint8); al[:,0]=a0; al[:,1]=a1
    for j in range(6): al[:,2+j]=(ab>>np.uint64(8*j))&np.uint64(255)
    return np.concatenate([al,col],1)
def repack(dds,old,new):
    f=dds[84:88]; b5=f==b'DXT5'; assert f in(b'DXT1',b'DXT5'); sz=16 if b5 else 8; h,w=old.shape[:2]; cut=lambda x:x.reshape(h//4,4,w//4,4,4).swapaxes(1,2).reshape(-1,16,4)
    A,B=cut(old),cut(new); ch=np.where((A!=B).any((1,2)))[0]; d=np.frombuffer(dds,np.uint8).copy(); body=d[128:128+len(A)*sz].reshape(-1,sz); body[ch]=enc(B[ch],b5); d[128:128+len(A)*sz]=body.reshape(-1); return d.tobytes(),len(ch)

# ---- 지우고 쓰기 ----
def lum(a): return a[...,:3].astype(np.float32)@np.array([.3,.59,.11],np.float32)
def erase(a,box,mask,k,rad=3):
    x0,y0,x1,y1=box; m=np.zeros(a.shape[:2],np.uint8); m[y0:y1,x0:x1]=mask[y0:y1,x0:x1]*255
    b=cv2.inpaint(a[...,:3].copy(),m,rad*k/2,cv2.INPAINT_TELEA); g=cv2.GaussianBlur(a[...,:3].astype(np.float32),(0,0),1.5*k/2); grain=a[...,:3]-g
    gr=np.roll(grain,(7*k,0),(0,1)); ok=(np.roll(m,7*k,0)==0)&(m>0); o=b.astype(np.float32); o[ok]+=np.clip(gr[ok],-14,14); a[...,:3]=np.clip(o,0,255).astype(np.uint8)
def texfill(a,mask,k,ps=None,win=None,src=None): # 둘레와 가장 닮은 조각을 찾아 안쪽으로 채워 간다. 무늬와 선이 이어진다
    ps=(ps or 5)*k//2*2+1; r=ps//2; win=(win or 40)*k; h,w=mask.shape; im=a[...,:3].copy(); al=a[...,3]>200; m=mask&al; known=~m&al; conf=known.astype(np.float32); ok0=cv2.erode(known.astype(np.uint8),np.ones((ps,ps),np.uint8),borderValue=0)>0
    ok0[:r]=ok0[-r:]=False; ok0[:,:r]=ok0[:,-r:]=False
    if src is not None:
        o2=ok0&(cv2.erode(src.astype(np.uint8),np.ones((ps,ps),np.uint8),borderValue=0)>0); ok0=o2 if o2.sum()>200 else ok0&src
    avg=cv2.blur(im.astype(np.float32),(ps,ps)); gray=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype(np.float32)
    while m.any():
        edge=m&(cv2.dilate(known.astype(np.uint8),np.ones((3,3),np.uint8))>0)
        if not edge.any(): break
        c=cv2.boxFilter(conf,-1,(ps,ps)); g=cv2.morphologyEx(np.where(known,gray,0),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))*cv2.erode(known.astype(np.uint8),np.ones((3,3),np.uint8)); s=cv2.boxFilter(g,-1,(ps,ps)); pr=np.where(edge,c*(12+s),-1)
        while True:
            y,x=np.unravel_index(pr.argmax(),pr.shape)
            if pr[y,x]<=0: break
            y0,y1,x0,x1=max(0,y-r),min(h,y+r+1),max(0,x-r),min(w,x+r+1); pr[max(0,y-2*r):y+2*r+1,max(0,x-2*r):x+2*r+1]=-1; kn=known[y0:y1,x0:x1]; hole=m[y0:y1,x0:x1]
            sy0,sy1,sx0,sx1=max(0,y-win),min(h,y+win),max(0,x-win),min(w,x+win); R=im[sy0:sy1,sx0:sx1]; t=im[y0:y1,x0:x1]
            sc=cv2.matchTemplate(R,t,cv2.TM_SQDIFF,mask=np.repeat(kn[...,None].astype(np.uint8),3,2)); cy,cx=y-y0,x-x0; v=ok0[sy0+cy:sy0+cy+sc.shape[0],sx0+cx:sx0+cx+sc.shape[1]]; yy,xx=np.mgrid[:sc.shape[0],:sc.shape[1]]; dist=((yy+sy0-y0)**2+(xx+sx0-x0)**2)/(k*k); mu=t[kn].astype(np.float32).mean(0); av=avg[sy0+cy:sy0+cy+sc.shape[0],sx0+cx:sx0+cx+sc.shape[1]]; sc=np.where(v&np.isfinite(sc),sc+dist*kn.sum()*.18+((av-mu)**2).sum(-1)*hole.sum()*.5,np.inf)
            j=sc.argmin()
            if not np.isfinite(sc.flat[j]): im[y0:y1,x0:x1][hole]=cv2.inpaint(im,(m*255).astype(np.uint8),3,cv2.INPAINT_TELEA)[y0:y1,x0:x1][hole]
            else: qy,qx=np.unravel_index(j,sc.shape); im[y0:y1,x0:x1][hole]=R[qy:qy+y1-y0,qx:qx+x1-x0][hole]
            conf[y0:y1,x0:x1][hole]=c[y,x]*.9; gray[y0:y1,x0:x1]=cv2.cvtColor(im[y0:y1,x0:x1],cv2.COLOR_RGB2GRAY); known[y0:y1,x0:x1]|=hole; m[y0:y1,x0:x1]=False
    sm=cv2.GaussianBlur(mask.astype(np.float32),(0,0),.5*k)[...,None]; out=a[...,:3]*(1-sm)+im*sm; a[...,:3]=np.where(mask[...,None],im,np.where(al[...,None],out,a[...,:3])).astype(np.uint8)
def grow(m,r): return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
def layer(size,lines,px,cx,cy,w,sp,track=0,face=SERIF,left=None,k_=1.9):
    S=4; im=Image.new('L',(size[0]*S,size[1]*S)); d=ImageDraw.Draw(im); f=font(px*S,w,face); lh=px*sp*S; y=cy*S-lh*(len(lines)-1)/2
    for t in lines:
        W=sum(f.getlength(c)*(.55 if c==' ' and track>=k_ else 1) for c in t)+track*S*(len(t)-1); x=left*S if left is not None else cx*S-W/2
        for c in t: d.text((x,y),c,font=f,fill=255,anchor='lm'); x+=f.getlength(c)*(.55 if c==' ' and track>=k_ else 1)+track*S
        y+=lh
    return np.asarray(im.resize(size,Image.BOX),np.float32)/255
def over(a,m,col): m=m[...,None]; a[...,:3]=np.clip(a[...,:3]*(1-m)+np.asarray(col,np.float32)*m,0,255).astype(np.uint8)
def shift(m,x,y): return np.roll(m,(y,x),(0,1))
def bboxOf(m,box):
    x0,y0,x1,y1=box; s=m[y0:y1,x0:x1]; ys=np.where(s.sum(1)>=2)[0]; xs=np.where(s.sum(0)>=2)[0]
    return (x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1) if len(xs) and len(ys) else None

def brush(a,box,m,m0,k): # 가로 결 금속: 줄마다 왼쪽·가운데·오른쪽의 밝기를 읽어 잇고, 결은 새로 그린다
    x0,y0,x1,y1=box; c=a[y0:y1,x0:x1,:3].astype(np.float32); q=m[y0:y1,x0:x1]; free=~m0[y0:y1,x0:x1]; h,w=q.shape; an=[]
    for s,e in((0,.34),(.25,.75),(.66,1)):
        s,e=int(w*s),int(w*e); v=np.full((h,3),np.nan,np.float32)
        for y in range(h):
            f=free[y,s:e]
            if f.sum()>=3*k: v[y]=np.median(c[y,s:e][f],0)
        ok=~np.isnan(v[:,0]); an.append(np.stack([np.interp(np.arange(h),np.where(ok)[0],v[ok,i]) for i in range(3)],-1) if ok.sum()>h*.3 else None)
    g=[v for v in an if v is not None]; g=g or [np.repeat(np.median(c[free],0)[None],h,0)]; an=[v if v is not None else np.mean(g,0) for v in an]; an=[cv2.GaussianBlur(v.astype(np.float32)[:,None],(1,0) if 0 else (1,2*int(3*k)+1),1.5*k,borderType=cv2.BORDER_REPLICATE).reshape(h,3) for v in an]
    t=np.linspace(0,1,w)[None,:,None]; lo=np.where(t<.5,an[0][:,None]*(1-2*t)+an[1][:,None]*2*t,an[1][:,None]*(2-2*t)+an[2][:,None]*(2*t-1))
    r=np.random.default_rng(7).normal(size=(h,w)).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),sigmaX=7*k,sigmaY=.45*k); r/=r.std(); new=lo*(1+.022*r[...,None]); s=cv2.GaussianBlur(q.astype(np.float32),(0,0),2*k); s=np.where(q,1,np.clip(s*1.6,0,1))[...,None]; a[y0:y1,x0:x1,:3]=np.clip(c*(1-s)+new*s,0,255).astype(np.uint8)
def brassMask(a,k,mx):
    h,w=a.shape[:2]; box=(int(w*mx),int(h*.11),int(w*(1-mx)),int(h*.89)); x0,y0,x1,y1=box; L=lum(a); R=L[y0:y1,x0:x1]; med=np.maximum(np.median(R,1,keepdims=True),np.percentile(R,55)); core=np.zeros((h,w),bool); core[y0:y1,x0:x1]=R<med*.62; return core
def brass(a,k,lines,mx,px,sp=1.15,ref=None):
    h,w=a.shape[:2]; box=(int(w*mx),int(h*.11),int(w*(1-mx)),int(h*.89)); x0,y0,x1,y1=box; own=brassMask(a,k,mx); core=own; src=a.copy(); L=lum(a)
    if ref is not None and ref.shape==(h,w):
        core=grow(ref,k)
        if own.sum()<ref.sum()*1.6: core=core|own
    b=bboxOf(ref if ref is not None and ref.shape==(h,w) else core,box); m=grow(core,int(2.5*k)); m[:y0]=m[y1:]=False; m[:,:x0]=m[:,x1:]=False
    m0=m.copy()
    if ref is not None or own.any():
        q=bboxOf(m,box) or box; m[max(y0,q[1]):min(y1,q[3]),max(x0,q[0]):min(x1,q[2])]=True
    ys=L[h//2-3*k:h//2+3*k]; free=~m0[h//2-3*k:h//2+3*k]; hb=L[y0:y0+2*k,x0:x1]; hf=np.median(np.abs(np.diff(hb,axis=1))); best=(1e9,0)
    if hf>14:
        for p in range(3,14*k):
            f=free[:,p:]&free[:,:-p]
            if f.sum()>40: e=np.abs(ys[:,p:]-ys[:,:-p])[f].mean(); best=min(best,(e,p))
    if hf>14 and best[0]<hf*1.2: # 빗금 무늬
        p=best[1]
        for y in range(y0,y1):
            for x in range(x0,x1):
                if m0[y,x]: a[y,x,:3]=a[y,x-p,:3]
    else: brush(a,box,m,m0,k)
    use=ref if ref is not None and ref.shape==(h,w) else own; dark=src[use].reshape(-1,4)[:,:3]; dark=dark[np.argsort(dark.sum(1))[:max(8,len(dark)//3)]].mean(0); hi=np.percentile(src[y0:y1,x0:x1,:3],97,axis=(0,1))
    t=layer((w,h),lines,px*k,w/2,((b[1]+b[3])/2 if ref is not None else h/2)+.3*k,'Black',sp,.6*k); e=max(1,k//2)
    if hf>14 and best[0]<hf*1.2: z=m&False; z[y0:y1,x0:x1]=True; over(a,np.clip(cv2.GaussianBlur(grow(t>.4,2*k).astype(np.float32),(0,0),1.2*k),0,1)*.8*z,src[y0:y1,x0:x1,:3].reshape(-1,3).mean(0)*1.25)
    over(a,np.clip(shift(t,e,e)-t,0,1)*.75,hi); over(a,t,dark)
def glow(a,k,lines,box,px,sp=1.15,thr=None,left=None,w='Black',face=SERIF,track=.3,center=None,inset=1): # 어두운 바탕 위의 밝은 글자
    h,W=a.shape[:2]; x0,y0,x1,y1=box; L=lum(a); R=L[y0:y1,x0:x1]; bg=np.median(R); th=thr or bg+(np.percentile(R,98)-bg)*.34; core=np.zeros((h,W),bool); core[y0:y1,x0:x1]=R>th; b=bboxOf(core,box)
    if not b: raise SystemExit('글자를 못 찾음 '+str(lines))
    src=a[core].reshape(-1,4)[:,:3].astype(np.float32); br=src[np.argsort(src.sum(1))]; hi=br[-max(4,len(br)//8):].mean(0); mid=np.median(br[len(br)//2:],0)
    q_=np.zeros_like(core); q_[y0:y1,x0:x1]=True; m=grow(core|shift(core,k,k),int(2.6*k))&q_; ib=np.zeros_like(core); ib[y0+inset*k:y1-inset*k,x0+k:x1-k]=True; texfill(a,m,k,5,30,ib) if inset==1 else erase(a,box,m,k,4); cy=center if center is not None else (b[1]+b[3])/2; t=layer((W,h),lines,px*k,(b[0]+b[2])/2,cy,w,sp,track*k,face,left=b[0] if left else None)
    e=max(1,int(round(.8*k))); over(a,np.clip(shift(t,e,e)+shift(t,max(1,e//2),max(1,e//2)),0,1)*.85,(6,4,2)); g=np.linspace(0,1,h)[:,None]; span=np.clip((np.arange(h)-b[1])/(b[3]-b[1]),0,1); mix=np.abs(np.mod(span*len(lines),1)-.45)*1.6; mix=np.clip(mix,0,1)[:,None,None]
    col=hi*(1-mix)+mid*mix; mm=t[...,None]; a[...,:3]=np.clip(a[...,:3]*(1-mm)+col*mm,0,255).astype(np.uint8)
def title(a,k,lines,px,sp=1.0,box=None,ready=False,soft=False): # 메인 메뉴: 그림 위의 금빛 큰 글자
    h,w=a.shape[:2]; c=a[...,:3].astype(np.float32); al=a[...,3]>0; a[...]=a; r,g,b=c[...,0],c[...,1],c[...,2]; L=lum(a)
    x0,y0,x1,y1=box; z=np.zeros((h,w),bool); z[y0:y1,x0:x1]=True
    gold=z&al&(r>g-6)&(r-b>14)&(L>70); pale=z&al&(L>150)&(r>g-8)&(g>b-4); core=gold|pale
    n,lab,st,_=cv2.connectedComponentsWithStats(core.astype(np.uint8),connectivity=8); keep=np.zeros(n,bool)
    for i in range(1,n): keep[i]=st[i,4]>12*k*k
    core=keep[lab]; dark=z&al&grow(core,2*k)&(L<95); m=grow(core|dark,int(1.5*k))
    if soft: erase(a,box,m&al,k,5)
    elif not ready: texfill(a,m&z&al,k)
    a0=a
    cx,cy=(x0+x1)/2,(y0+y1)/2; t=layer((w,h),lines,px*k,cx,cy,'Black',sp,1.0*k); B=lambda m,s:cv2.GaussianBlur(m,(0,0),s*k/2)
    va=a[...,3].astype(np.float32)/255; sh=np.clip(B(shift(grow(t>.5,k//2).astype(np.float32),int(1.5*k),int(1.5*k)),2.2)*.9,0,1)*va; over(a,sh,(18,12,6)); edge=np.clip(B(grow(t>.4,max(1,k//2)).astype(np.float32),.7),0,1)*va; over(a,edge,(58,40,14))
    stops=[(0,(122,92,30)),(.22,(214,178,84)),(.45,(255,244,190)),(.55,(250,226,140)),(.72,(196,152,58)),(1,(244,222,150))]; lh=px*k*sp; top=cy-lh*len(lines)/2; pos=np.mod((np.arange(h)-top)/lh,1); pos=np.clip((pos-.08)/.84,0,1)
    col=np.stack([np.interp(pos,[s for s,_ in stops],[c[i] for _,c in stops]) for i in range(3)],-1)[:,None]; mm=(t*va)[...,None]; a[...,:3]=np.clip(a[...,:3]*(1-mm)+col*mm,0,255).astype(np.uint8)
    lt=np.clip(t-shift(t,max(1,k//2),max(1,k//2)),0,1)*va; over(a,lt*.55,(255,252,226))

B1,B2=.16,.08
BRASS={'CAMPRST':(['다시 시작'],.035,16),'CAMPCN':(['취소'],.2,18),'CAMPLD':(['불러오기'],.2,18),'CBBEGIB':(['시작'],B1,18),'CBCANCB':(['뒤로'],B1,18),'CBRESTB':(['다시 시작'],.035,16),'CODEFAUL':(['기본값'],B2,15.5),'GSPBGIN':(['시작'],B1,18),'GSPEXIT':(['나가기'],B1,18),
'SCNRBACK':(['뒤로'],B1,18),'SCNRBEG':(['시작'],B1,18),'SCNREXI':(['나가기'],B1,18),'SCNRLOD':(['불러오기'],B1,18),'SCNRNEX':(['다음'],B1,18),'SCNRSAV':(['저장'],B1,18),'SOLOAD':(['불러오기'],B2,15.5),'SOMAIN':(['메인 메뉴'],B2,15.5),'SOQUIT':(['게임 종료'],.05,15.5),'SOSAVE':(['저장하기'],B2,15.5),
'SORETRN':(['게임으로','돌아가기'],.05,13.5),'SORSTRT':(['시나리오','다시 시작'],.03,13.5),'MUBEXIT':(['나가기'],B2,15.5)}
GLOW={'HISCCAM':('캠페인',23,1.5),'HISCEXT':('나가기',23,1.5),'HISCRES':('초기화',23,1.5),'HISCSTA':('일반',23,1.7)}
DARK={'ICM011':(['다음 유닛'],15),'ICM012':(['전투 시작'],15),'ISAVE':(['저장'],16),'TPMRKR':None,'TRRECB':(['동맹에게','받기'],13),'SCBUTT3':(['시나리오 이름'],11)}
TITLE={'MMENUNG':['새 게임'],'MMENULG':['불러오기'],'MMENUHS':['최고기록'],'MMENUCR':['제작진'],'MMENUQT':['종료'],'GTSINGL':['단일','시나리오'],'GTMULTI':['멀티','플레이'],'GTCAMPN':['캠페인'],'GTTUTOR':['튜토리얼'],'GTBACK':['뒤로']}
POS={'MMENUNG':(1040,8),'MMENULG':(1040,228),'MMENUHS':(1040,448),'MMENUCR':(1040,668),'MMENUQT':(1040,862),'GTSINGL':(1052,14),'GTMULTI':(1052,234),'GTCAMPN':(1052,454),'GTTUTOR':(1052,674),'GTBACK':(1052,854)}
def clean(x):
    e=next(e for e in pak.read(f'{G}/../../bitmap_DXT_com_x{x}.pak') if e['name']=='GAMSELBK'); return np.asarray(Image.open(io.BytesIO(pak.block(e,0))).convert('RGB'))[:600*x,:800*x]
# 아이콘마다 글자 줄의 위치와, 그 높이에서 아이콘의 왼쪽·오른쪽 끝 (기본 크기 좌표: y, 왼쪽, 오른쪽)
ICON={'MMENUNG':([61],[(58,79,173),(66,78,168),(75,73,165),(86,70,167)]),'MMENULG':([61],[(56,79,172),(66,79,171),(78,80,165),(87,82,163)]),'MMENUHS':([57],[(50,92,160),(57,91,160),(59,87,166),(84,87,166)]),
'MMENUCR':([54.5],[(50,93,148),(68,93,151),(74,92,160),(82,92,169)]),'MMENUQT':([65],[(60,84,160),(75,85,160),(90,83,160)]),'GTBACK':([70],[(66,78,155),(80,79,155),(95,77,155)]),
'GTSINGL':([35.5,72],[(30,83,160),(40,86,160),(58,89,158),(71,90,152),(88,90,151),(97,84,150)]),'GTMULTI':([40,76],[(36,81,164),(48,86,159),(63,86,157),(76,79,155),(90,78,156),(103,72,163)]),
'GTCAMPN':([53.5],[(50,76,156),(60,73,163),(68,70,168),(80,70,188)]),'GTTUTOR':([52.5],[(48,71,163),(54,76,161),(60,86,159),(70,96,159),(80,106,159)])}
def frameOf(r,n,t,x):
    e=r[n]; f=next(f for f in info(e) if f[0].endswith(t)); fx,fy,w,h,rot=map(int,f[6:11]); c=np.asarray(Image.open(io.BytesIO(pak.block(e,int(f[1])))).convert('RGBA'))[fy:fy+h,fx:fx+w]; return np.ascontiguousarray(np.rot90(c,-1) if rot else c).copy()
def skyOf(n,sky,c,k): q=np.zeros_like(c[...,:3]); s=sky[round(POS[n][1]*k/2):,round(POS[n][0]*k/2):][:c.shape[0],:c.shape[1]]; q[:s.shape[0],:s.shape[1]]=s; return q
def ramp(r,sky,k): # 글자의 세로 색띠
    c=frameOf(r,'MMENUNG','N',k); s=skyOf('MMENUNG',sky,c,k); y0=round(61*k); H_=24*k; o=[]
    for y in range(y0,y0+H_):
        q=c[y,28*k:68*k,:3].astype(int); g=(np.abs(q-s[y,28*k:68*k]).max(-1)>45)&(q[:,0]>q[:,2]+12)&(q[:,0]>90); o.append(np.median(q[g],0) if g.sum()>3*k else (np.nan,)*3)
    o=np.array(o); ok=~np.isnan(o[:,0]); return np.stack([np.interp(np.arange(H_),np.where(ok)[0],o[ok,i]) for i in range(3)],-1)
def wipe(a,n,t,k,r,sky,rp,pair=False,solo=False): # 메뉴 단추에서 영문을 지운다
    h,w=a.shape[:2]; s=skyOf(n,sky,a,k); N=frameOf(r,n,'N',k); dx=dy=0
    if t!='N':
        y0,y1,x0,x1=82*k,112*k,80*k,160*k; T=N[y0:y1,x0:x1,:3].copy(); R=a[y0-5*k:y1+5*k,x0-5*k:x1+5*k,:3].copy(); _,_,p,_=cv2.minMaxLoc(cv2.matchTemplate(R,T,cv2.TM_SQDIFF_NORMED)); dx,dy=p[0]-5*k,p[1]-5*k
    tops,prof=ICON[n]; al=a[...,3]>0; yy=(np.arange(h)-dy)/k; lx=np.interp(yy,[q[0] for q in prof],[q[1] for q in prof])*k+dx; rx=np.interp(yy,[q[0] for q in prof],[q[2] for q in prof])*k+dx; X=np.arange(w)[None]; ins=(X>=lx[:,None])&(X<=rx[:,None]); band=np.zeros((h,w),bool); let=np.zeros((h,w),bool)
    for top in tops:
        best=(-1,0)
        for q in range(-3*k,3*k+1): # 글자 줄의 정확한 높이
            y0=round(top*k)+dy+q; c=a[y0:y0+len(rp),:,:3].astype(float); v=(np.abs(c-rp[:,None]).max(-1)<16).sum(); best=max(best,(v,q))
        y0=round(top*k)+dy+best[1]; c=a[y0:y0+len(rp),:,:3].astype(float); e=np.abs(c-rp[:,None]).max(-1); st_=e<30; wk=(e<62)&(c[...,0]>c[...,2]+4); _,lb=cv2.connectedComponents(wk.astype(np.uint8),connectivity=4); use=np.bincount(lb[st_],minlength=lb.max()+1)>12*k; use[0]=False; near=grow(st_,2*k); let[y0:y0+len(rp)]|=st_|(use[lb]&near); band[y0-round(3.5*k):y0+len(rp)+round(4.5*k)]=True
    let=cv2.morphologyEx(let.astype(np.uint8),cv2.MORPH_OPEN,np.ones((k,k),np.uint8))>0; nl,lab,st,_=cv2.connectedComponentsWithStats(let.astype(np.uint8),connectivity=8); let=(st[:,4]>10*k*k)[lab]&(lab>0)
    if t!='N' and not solo: o_=shift(wipe(N.copy(),n,'N',k,r,sky,rp,solo=True),dx,dy); hh=min(h,len(o_)); ww=min(w,o_.shape[1]); let[:hh,:ww]|=o_[:hh,:ww]
    if solo: return let
    m=grow(let,round(3.4*k))&ins&band&al; o=band&~ins&al
    if t=='H': band=grow(band,2*k); o=band&~ins&al; wide=grow(band,17*k); o|=wide&al&((X<lx.min()-7*k)|(X>rx.max()+7*k)); ic=np.zeros((h,w),bool); hh,ww=min(h,N.shape[0]),min(w,N.shape[1]); ic[:hh,:ww]=(np.abs(N[:hh,:ww,:3].astype(int)-s[:hh,:ww]).max(-1)>14); o&=band|~grow(ic,2*k)
    fe=cv2.GaussianBlur(o.astype(np.float32),(0,0),.7*k); fe=np.where(o,np.maximum(fe,.5),0)*1.0; fe=np.clip((fe-.5)*2.2,0,1)
    if t=='H': fe=np.where(al,cv2.GaussianBlur(grow(o,2*k).astype(np.float32),(0,0),2.5*k)*(~ins|~band),0)
    fe[o&(cv2.erode((o|~al).astype(np.uint8),np.ones((3,3),np.uint8))>0)]=1; a[...,:3]=(a[...,:3]*(1-fe[...,None])+s*fe[...,None]).astype(np.uint8)
    if pair: return m,(dx,dy)
    mate={'MMENUQT':'GTBACK','GTBACK':'MMENUQT'}.get(n)
    if mate:
        b=frameOf(r,mate,t,k); mb,_=wipe(b.copy(),mate,t,k,r,sky,rp,True); T=a[84*k+dy:112*k+dy,90*k:150*k,:3].copy(); q=cv2.matchTemplate(b[...,:3].copy(),T,cv2.TM_SQDIFF_NORMED); _,_,pp,_=cv2.minMaxLoc(q); ox,oy=pp[0]-90*k,pp[1]-84*k-dy
        ys,xs=np.where(m); by,bx=ys+oy,xs+ox; ok=(by>=0)&(by<b.shape[0])&(bx>=0)&(bx<b.shape[1]); ys,xs,by,bx=ys[ok],xs[ok],by[ok],bx[ok]; ok=~mb[by,bx]; a[ys[ok],xs[ok],:3]=b[by[ok],bx[ok],:3]; m=m.copy(); m[ys[ok],xs[ok]]=False
    texfill(a,m,k,src=(X>=lx[:,None]+2*k)&(X<=rx[:,None]-2*k)&(yy[:,None]>tops[0]-22)&(yy[:,None]<tops[-1]+46)); return o,ins&band
def info(e): return [l.split() for l in e['info'].decode().split('\r\n') if l.strip()]
RP={}
def sprite(job):
    x,i,prev=job; r=pak.read(f'{G}/sprite_DXT_loc_x{x}.pak'); e=r[i]; n=e['name']; k=x
    if not any(n in t for t in(BRASS,GLOW,DARK,TITLE)) and n!='CMPSCAN': return i,None,None
    D=[pak.block(e,j) for j in range(len(e['z']))]; sky=clean(x) if n in TITLE else None; refs={}; A=[np.asarray(Image.open(io.BytesIO(d)).convert('RGBA')).copy() for d in D]; O=[a.copy() for a in A]; shots=[]
    ref=None
    if n in BRASS:
        fs=info(e); f=next((f for f in fs if f[0].endswith('N')),None) or next(f for f in fs if f[0].endswith('H')); fx,fy,w,h,rot=map(int,f[6:11]); c=A[int(f[1])][fy:fy+h,fx:fx+w]; ref=brassMask(np.rot90(c,-1) if rot else c,k,BRASS[n][1])
    for f in info(e):
        fn,b=f[0],int(f[1]); fx,fy,w,h,rot=map(int,f[6:11]); c=A[b][fy:fy+h,fx:fx+w].copy()
        if rot: c=np.ascontiguousarray(np.rot90(c,-1))
        H_,W_=c.shape[:2]
        if n in BRASS: L,mx,px=BRASS[n]; brass(c,k,L,mx,px,ref=ref)
        elif n in GLOW: t,px,sp=GLOW[n]; glow(c,k,list(t),(int(W_*.15),int(H_*.03),int(W_*.85),int(H_*.97)),px,sp)
        elif n=='TPMRKR': glow(c,k,['교환'] if '1' in fn else ['자원/','플레이어'],(3*k,3*k,W_-3*k,H_-3*k),15 if '1' in fn else 10.5,1.1)
        elif n in DARK: glow(c,k,DARK[n][0],((4 if n=='ISAVE' else 5)*k,(5 if n=='ISAVE' else 4)*k,W_-(4 if n=='ISAVE' else 5)*k,H_-(5 if n=='ISAVE' else 4)*k),DARK[n][1])
        elif n=='CMPSCAN': title(c,k,['뒤로'],38,soft=True,box=(8*k,28*k,W_-8*k,66*k))
        else:
            t=fn[-1]; o,ins=wipe(c,n,t,k,{q['name']:q for q in r},sky,RP[k] if k in RP else RP.setdefault(k,ramp({q['name']:q for q in r},sky,k))); tops=ICON[n][0]; two=len(tops)==2; yc=(tops[0]+tops[-1])/2+12+(1 if t=='S' else 0); hh=42 if two else 24
            if t=='H':
                g=layer((W_,H_),TITLE[n],(34 if two else 37)*k,W_/2,yc*k,'Black',1.06,1.0*k); g=np.maximum(g,ins.astype(np.float32)); g=np.clip(cv2.GaussianBlur(grow(g>.4,2*k).astype(np.float32),(0,0),2.2*k)*.85,0,1)*(c[...,3]>0)*cv2.GaussianBlur(o.astype(np.float32),(0,0),k); over(c,g*o,(236,246,255))
            title(c,k,TITLE[n],34 if two else 37,1.06,box=(10*k,int((yc-hh)*k),W_-10*k,int((yc+hh)*k)),ready=True)
        shots.append((fn,Image.fromarray(c))); A[b][fy:fy+h,fx:fx+w]=np.rot90(c,1) if rot else c
    for j in range(len(D)): D[j],_=repack(D[j],O[j],A[j])
    import zlib; return i,[(zlib.compress(d,9),len(d)) for d in D],shots if prev else None
TY={'MMENUNG':72,'MMENULG':70,'MMENUHS':69,'MMENUCR':68,'MMENUQT':77,'GTSINGL':66,'GTMULTI':73,'GTCAMPN':65,'GTTUTOR':66,'GTBACK':82}
TRADE={'TPMRKPTS':461,'TPMRKRES':461,'TPMRKCRS':461,'TPMRKABS':476,'TPMRKASS':498,'ALTARMON':451}
def sub(a,k,b): x0,y0,x1,y1=(round(v*k) for v in b); return a[y0:y1,x0:x1]
def stone(a,k,box,src): # 넓게 지울 때: 같은 그림의 깨끗한 돌을 통째로 옮기고 밝기 흐름을 맞춘 뒤 가장자리를 섞는다
    x0,y0,x1,y1=(round(v*k) for v in box); sx,sy=(round(v*k) for v in src); h,w=y1-y0,x1-x0; d=a[y0:y1,x0:x1,:3].astype(np.float32); q=a[sy:sy+h,sx:sx+w,:3].astype(np.float32)
    lo=lambda z:cv2.GaussianBlur(z,(0,0),14*k,borderType=cv2.BORDER_REFLECT); q=q-lo(q)*.8+q.mean((0,1))*.8+(d.mean((0,1))-q.mean((0,1)))
    m=np.zeros((h,w),np.float32); e=3*k; m[e:-e,e:-e]=1; m=cv2.GaussianBlur(m,(0,0),1.3*k)[...,None]; a[y0:y1,x0:x1,:3]=np.clip(d*(1-m)+q*m,0,255).astype(np.uint8)
def bitmap(job):
    x,i,prev=job; r=pak.read(f'{G}/bitmap_DXT_loc_x{x}.pak'); e=r[i]; n=e['name']; k=x; b=n.split('_')[0]
    d=pak.block(e,0); o=np.asarray(Image.open(io.BytesIO(d)).convert('RGBA')); a=o.copy()
    if b in TRADE: c=sub(a,k,(238,TRADE[b]-10,350,TRADE[b]+10)); glow(c,k,['교역 수량'],(2*k,int(1.5*k),c.shape[1]-2*k,c.shape[0]-int(1.5*k)),13,inset=3)
    elif b=='ADVOPTS':
        for cy,t in zip((49,106,164,222,281),('세계 지도','퍼즐 지도','땅 파기','시나리오 정보','상대 차례 다시 보기')): c=sub(a,k,(80,cy-21,266,cy+21)); glow(c,k,[t],(2*k,2*k,c.shape[1]-2*k,c.shape[0]-2*k),16,left=True,center=c.shape[0]/2)
    elif b in('COMOPBCK','SYSOPBCK'):
        bt=[(246,357,'CODEFAUL'),(357,357,'SORETRN')] if b[0]=='C' else [(244,296,'SOLOAD'),(356,296,'SOSAVE'),(244,355,'SORSTRT'),(356,355,'SOMAIN'),(244,413,'SOQUIT'),(356,413,'SORETRN')]
        sp={q['name']:q for q in pak.read(f'{G}/sprite_DXT_loc_x{x}.pak')}
        for X,Y,s in bt: # 단추 그림과 같은 것이 구워져 있으므로 완성한 단추를 그대로 얹는다
            f=frameOf(sp,s,'H',k); ff=f.copy(); L,mx,px=BRASS[s]; brass(f,k,L,mx,px,ref=brassMask(ff,k,mx)); x0,y0=round((X-6)*k),round((Y-6)*k); R_=a[y0:y0+f.shape[0]+12*k,x0:x0+f.shape[1]+12*k]; _,_,p,_=cv2.minMaxLoc(cv2.matchTemplate(R_[...,:3].copy(),ff[...,:3].copy(),cv2.TM_SQDIFF_NORMED)); R_[p[1]:p[1]+f.shape[0],p[0]:p[0]+f.shape[1],:3]=f[...,:3]
    elif b=='QUESTLOG':
        c=sub(a,k,(94,45,290,94)); L=lum(c); g=cv2.GaussianBlur(L,(0,0),14*k); q=c[...,:3].astype(int); m=(L<g-16)|(L>g+26)|(q[...,0]-q[...,1]<12); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((k,k),np.uint8))>0; src=c.copy(); txt=src[(L<g-22)][:,:3]; h,w=m.shape
        m=grow(m,2*k); m[:2*k]=m[-2*k:]=False; m[:,:2*k]=m[:,-2*k:]=False; texfill(c,m,k,9,50); t=layer((w,h),['퀘스트 기록'],31*k,w/2,h/2-4*k,'Bold',1,1.5*k); e_=max(1,k//2); over(c,np.clip(shift(t,-e_,-e_)-t,0,1)*.7,(70,62,30)); over(c,np.clip(shift(t,e_,e_)-t,0,1)*.6,(236,214,170)); over(c,t*.92,(124,108,56))
    elif b=='SCSELBCK': c=sub(a,k,(86,87,268,112)); glow(c,k,['시나리오 이름'],(3*k,3*k,c.shape[1]-3*k,c.shape[0]-3*k),14)
    elif b=='CAMPBACK':
        c=sub(a,k,(120,0,720,56)); title(c,k,[' '],40,box=(8*k,3*k,592*k,53*k)); [stone(a,k,b_,s_) for b_,s_ in(((130,4,284,53),(316,78)),((295,4,467,53),(340,84)),((477,4,702,53),(307,80)))]; title(c,k,['캠페인 선택'],40,box=(8*k,3*k,592*k,53*k),ready=True); c=sub(a,k,(655,500,795,568)); title(c,k,['취소'],38,box=(8*k,16*k,132*k,52*k))
    elif b in('NEWGAME','LOADGAME'): 
        c=sub(a,k,(0,0,300,48)); def_=lambda q:grow((lambda u,L:((u[...,0]>u[...,2]+8)&(L>75))|(L<80)|((L>205)&(u[...,0]>=u[...,2]-4)))(q[...,:3].astype(int),lum(q)),round(3.5*k))
        t=[z for z in r if z['name']==('LOADGAME' if b[0]=='N' else 'NEWGAME')][0]; t=np.asarray(Image.open(io.BytesIO(pak.block(t,0))).convert('RGBA'))[:48*k,:300*k]; z_=np.zeros(c.shape[:2],bool); z_[5*k:43*k,(50 if b[0]=='N' else 42)*k:(250 if b[0]=='N' else 260)*k]=True
        df=np.abs(t[...,:3].astype(int)-c[...,:3]).max(-1)>12; gold=lambda q:(q[...,0].astype(int)>q[...,2].astype(int)+10); mine=grow(cv2.morphologyEx((def_(c)&(grow(df,2*k)|def_(t))).astype(np.uint8),cv2.MORPH_OPEN,np.ones((k,k),np.uint8))>0,k)&z_; his=def_(t); c[mine&~his,:3]=t[mine&~his,:3]; mm=grow(mine&his,k)&z_; c[...,:3]=cv2.inpaint(c[...,:3].copy(),mm.astype(np.uint8)*255,3*k,cv2.INPAINT_TELEA)
        title(c,k,['새 게임' if b[0]=='N' else '불러오기'],41,box=(40*k,3*k,262*k,45*k),ready=True)
    else: return i,None,None
    import zlib; z,_=repack(d,o,a); return i,[(zlib.compress(z,9),len(z))],[(n,Image.fromarray(a))] if prev and ('_' not in n or n.endswith('_RED')) else None
def run(kind,f,ex,x,prev):
    r=pak.read(f'{G}/{kind}_DXT_loc_x{x}.pak'); sh=[]
    for i,z,s in ex.map(f,[(x,i,prev) for i in range(len(r))]):
        if z: r[i]['z']=[a for a,_ in z]; r[i]['u']=[u for _,u in z]
        sh+=s or []
    pak.write(f'{OUT}/{kind}_DXT_loc_x{x}.pak',r); return sh
def sheet(sh,out,sc,W=1750):
    Z=Image.new('RGB',(W,4000),(90,0,90)); X=Y=mh=0
    for n,im in sh:
        im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
        if X+im.width>W: X=0; Y+=mh+4; mh=0
        Z.paste(im,(X,Y),im); X+=im.width+4; mh=max(mh,im.height)
    Z.crop((0,0,W,Y+mh)).save(H+'/../work/'+out)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    with ProcessPoolExecutor(6) as ex:
        for x in map(int,sys.argv[1:] or '23'):
            s=run('sprite',sprite,ex,x,x==2); b=run('bitmap',bitmap,ex,x,x==2)
            if x==2:
                sheet([q for q in s if q[0][:2] in('MM','GT','CM')],'s1.png',.8,1620); sheet([q for q in s if q[0][:2] not in('MM','GT','CM','HI')],'s2.png',.8); import pickle; pickle.dump([(n,i) for n,i in b],open(H+'/../work/b.pkl','wb'))
    print('ok')
