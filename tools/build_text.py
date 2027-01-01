# 번역을 영문 글 파일과 캠페인, 맵에 넣어 build/KO/H3BITMAP.LOD 와 build/KO_maps 를 만든다
import sys,os,gzip,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lod,units,maps
# <앞|뒤>는 화면에서 뒤앞 순서로 나온다. 영어 서식은 %d(수), %s(이름) 순서를 바꿀 수 없어서다. 풀기는 version.c의 order()가 한다
import re; ORDER=lambda t:re.sub(r'<([^<>|]*)\|([^<>|]*)>','\x01\\1\x02\\2\x03',t)
R=units.R; g=units.terms(); K=lambda s:s.replace('\n','\r\n') if 0 else s; miss=[]
def table(n): # 영문 칸 -> 한국어 칸
    u=units.units(n); ko=units.load(f'{R}/text/ko/{n}.txt'); t={}
    for k,c in u.items():
        v=ko.get(k) or units.auto(n,k,c,g)
        if v is None and not(n=='CRTRAITS' and k.endswith(':1')): miss.append((n,k,c[:30]))
        elif v is not None: t[c]=v
    return t
def text(n,b):
    T=[l.split('\t') for l in b.decode('cp1252').split('\r\n')]
    if n=='HOTRAITS':
        for r in T:
            v=g.get(('hero',r[0].strip().lower()))
            if v: r[0]=v
    else:
        t=table(n)
        for i,j,c in units.cells(n):
            if c in t: T[i][j]=t[c]
        if n=='CRTRAITS':
            for i,j,c in units.cells(n):
                if j==1: T[i][1]=T[i][0]
    return ORDER('\r\n'.join('\t'.join(r) for r in T)).encode('euc-kr','strict' if n!='CREDITS' else 'replace')
def mapdict():
    d={}
    for n in os.listdir(f'{R}/work/en_maps'):
        en=units.load(f'{R}/work/en_maps/{n}'); ko=units.load(f'{R}/text/ko_maps/{n}')
        for k in en: d[en[k]]=ko[k]
    return d
def mapfile(b,d):
    o=b''; hit=0
    for z,x in maps.parts(b):
        q=bytearray(); p=0
        for i,n,s in maps.strings(x):
            v=d.get(maps.norm(s))
            if v is None: continue
            if b'\r\n' in s: v=v.replace('\n','\r\n')
            v=v.encode('euc-kr'); q+=x[p:i]+len(v).to_bytes(4,'little')+v; p=i+4+n; hit+=1
        q+=x[p:]; o+=gzip.compress(bytes(q),9,mtime=0) if z else bytes(q)
    return o,hit
if __name__=='__main__':
    os.makedirs(f'{R}/build/KO',exist_ok=True); shutil.rmtree(f'{R}/build/KO_maps',ignore_errors=True); os.makedirs(f'{R}/build/KO_maps'); d=mapdict(); S=set(units.files())|{'HOTRAITS'}; h,r,f=lod.read(maps.G+r'\LOC\EN\H3BITMAP.LOD'); nt=nc=0
    for e in r:
        n=lod.name(e)
        if n.endswith('.TXT') and n[:-4] in S: lod.put(e,text(n[:-4],lod.data(e))); nt+=1
        elif n.endswith('.H3C'): b,k=mapfile(lod.data(e),d); lod.put(e,maps.resize(b)); nc+=k
    lod.write(f'{R}/build/KO/H3BITMAP.LOD',h,r,f); nm=0
    for n,b in maps.sources():
        if not n.endswith('.H3C'): b,k=mapfile(b,d); nm+=k; open(f'{R}/build/KO_maps/{n}','wb').write(b)
    print('글 파일',nt,'캠페인 글',nc,'맵 글',nm,'번역 없는 칸',len(miss),miss[:20])
