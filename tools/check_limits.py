# 게임이 정한 글 길이를 넘는 곳을 찾는다(맵 이름 59바이트, 설명 349바이트: 넘으면 게임이 멈춘다)
import sys,glob,os,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lod,maps
R=maps.R; F=len(sys.argv)>1 # 인자가 있으면 설치 결과(build/final)를 본다
S=[(os.path.basename(p),open(p,'rb').read()) for p in sorted(glob.glob(R+('/build/final/data/maps/KO/*' if F else '/build/KO_maps/*')))]
S+=[(lod.name(e),lod.data(e)) for e in lod.read(R+('/build/final/data/LOC/KO/H3BITMAP.LOD' if F else '/build/KO/H3BITMAP.LOD'))[1] if lod.name(e).endswith('.H3C')]; bad=0; E=dict(maps.sources()); E={k.upper():v for k,v in E.items()}
def s(x,i): n=struct.unpack_from('<I',x,i)[0]; return x[i+4:i+4+n],i+4+n
def head(x): a,i=s(x,10); return a,s(x,i)[0]
for n,b in S:
    k=0; P=maps.parts(b); Q=maps.parts(E[n.upper()]); assert len(P)==len(Q)
    for (z,x),(_,y) in zip(P,Q):
        if struct.unpack_from('<I',x)[0] not in(14,21,28) : continue
        a,d=head(x); ea,ed=head(y)
        for w,v,ev,l in(('이름',a,ea,59),('설명',d,ed,349)):
            if len(v)>l: bad+=1; print(n,w,len(v),'>',l,'(원문',len(ev),')',v.decode('euc-kr','replace')[:400])
        k+=1
    if not k: bad+=1; print(n,'맵 머리를 못 찾음')
    if n.endswith('.H3C') and maps.resize(b)!=b: bad+=1; print(n,'캠페인 머리의 맵 크기가 실제와 다름')
print('넘는 곳',bad); sys.exit(bad>0)
