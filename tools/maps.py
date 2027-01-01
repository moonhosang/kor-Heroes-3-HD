# 맵(.h3m/.tut)과 캠페인(.h3c)의 글을 꺼내고 되넣는다. 글은 모두 길이(u32)+내용이다. 캠페인 머리에는 맵마다 압축 크기가 적혀 있어 함께 고쳐야 한다(campaign)
import re,struct,zlib,gzip,os,sys,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lod,units
G=r'C:\Program Files (x86)\Steam\steamapps\common\Heroes of Might & Magic III - HD Edition\data'; R=units.R
OK=re.compile(rb'[\x20-\x7e\r\n\t\x80-\xff]+\Z')
def strings(b):
    i=0; o=[]
    while i+4<len(b):
        n=b[i]|b[i+1]<<8|b[i+2]<<16|b[i+3]<<24
        if 3<=n<=20000 and i+4+n<=len(b):
            s=b[i+4:i+4+n]
            if OK.match(s) and re.search(rb'[A-Za-z]{2}',s) and not re.search(rb'(?i)\.(def|h3m|tut)\Z',s) and sum(c>127 for c in s)*8<n: o.append((i,n,s)); i+=4+n; continue
        i+=1
    return o
def parts(b): # 이어 붙은 gzip 덩어리들. 앞에 평문 머리가 있으면 그것도 준다
    o=[]; i=0
    while i<len(b):
        j=b.find(b'\x1f\x8b\x08',i); 
        if j<0: o.append((0,b[i:])); break
        if j>i: o.append((0,b[i:j]))
        d=zlib.decompressobj(31); o.append((1,d.decompress(b[j:]))); i=len(b)-len(d.unused_data)
    return o
def campaign(b): # 캠페인을 이어 붙은 조각으로 나눠 (머리, [맵 조각]), 머리 속 크기 자리를 함께 준다
    j=b.index(b'\x1f\x8b\x08'); h=b[:j]; o=[]
    while j<len(b): d=zlib.decompressobj(31); d.decompress(b[j:]); e=len(b)-len(d.unused_data); o.append(b[j:e]); j=e
    at=[a.end() for a in re.finditer(rb'(?i)[\w \-\']+\.h3m',h)]; assert len(at)==len(o),(len(at),len(o)); return h,o,at
def resize(b): # 머리의 크기를 실제 조각에 맞춘다
    h,o,at=campaign(b); h=bytearray(h)
    for a,x in zip(at,o): struct.pack_into('<I',h,a,len(x))
    return bytes(h)+b''.join(o)
def sources():
    for p in sorted(glob.glob(G+r'\maps\EN\*')): yield os.path.basename(p),open(p,'rb').read()
    h,r,f=lod.read(G+r'\LOC\EN\H3BITMAP.LOD')
    for e in r:
        if lod.name(e).endswith('.H3C'): yield lod.name(e),lod.data(e)
def norm(s): return s.decode('cp1252','replace').replace('\r\n','\n')
if __name__=='__main__' and sys.argv[1]=='extract':
    seen={}; tot=0; U={}
    for n,b in sources():
        u={}; k=0
        for z,x in parts(b):
            for i,l,s in strings(x):
                t=norm(s)
                if t not in seen: seen[t]=n; u[f'{k}']=t; k+=1
        U[n]=u; c=sum(map(len,u.values())); tot+=c; print(n,len(u),c,end=' | ')
    print('\n합계',sum(map(len,U.values())),tot)
    os.makedirs(f'{R}/work/en_maps',exist_ok=True)
    for n,u in U.items(): units.dump(f'{R}/work/en_maps/{n}.txt',u)
