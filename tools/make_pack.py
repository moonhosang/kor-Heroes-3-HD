# 설치 꾸러미를 만든다: make_pack.py 1.0
# 게임 파일을 통째로 담지 않는다. "원본의 여기를 베끼고, 여기에 이 글을 넣어라"는 작업 목록만 담고, 설치기(setup/setup.cs)가 이용자의 원본으로 결과를 조립한다.
# 바뀐 덩이는 설치기 안의 압축기(Lz)로 묶어, 어느 컴퓨터에서 조립해도 한 바이트까지 같다(SHA-256으로 확인한다)
import os,sys,subprocess,struct,zlib,hashlib,glob,shutil,gzip
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(H+'/..'); sys.path.insert(0,H); import pak,lod,maps
G=os.environ.get('H3DIR',r'C:\Program Files (x86)\Steam\steamapps\common\Heroes of Might & Magic III - HD Edition')
def s7(s): b=s.encode(); assert len(b)<128; return bytes([len(b)])+b
I=lambda *v:struct.pack(f'<{len(v)}i',*v)
class Out:
    def __init__(s): s.ops=[]; s.b=bytearray(); s.ref=None; s.last=None
    def lit(s,d):
        if not d: return
        if s.last==2: s.ops[-1]+=bytes(d)
        else: s.ops.append(bytearray(d))
        s.last=2; s.b+=d
    def copy(s,f,off,d):
        if len(d)<32: return s.lit(d)
        if s.last and s.last!=2 and s.last[0]==f and s.last[1]+s.last[2]==off: n=s.last[2]+len(d); s.ops[-1]=('c',f,s.last[1],n); s.last=(f,s.last[1],n)
        else: s.ops.append(('c',f,off,len(d))); s.last=(f,off,len(d))
        s.b+=d
    def block(s,f,off,n,ref,new,gz): # ref: 원본 덩이를 푼 것(f의 off부터 n바이트가 deflate)
        if f is not None: s.ops.append(('r',f,off,n,len(ref)))
        s.ops.append(('b',gz,delta(ref if f is not None else b'',new),len(new))); s.last=None; s.b+=store(new,gz)
    def camp(s,f,off,n,ref,ko): # 캠페인: 압축된 맵들이 다시 압축되어 들어 있다. 안쪽 맵도 차이만 담는다
        h,_,at=maps.campaign(ko); h=bytearray(h); A=members(ref[ref.index(b'\x1f\x8b\x08'):]); j=ref.index(b'\x1f\x8b\x08'); B=members(ko[len(h):]); q=[]; z=[]
        for a,(p,m,x),(_,_,y) in zip(at,A,B): z.append(store(y,1)); struct.pack_into('<I',h,a,len(z[-1])); q.append((j+p,len(x),len(y),delta(x,y)))
        new=bytes(h)+b''.join(z); s.ops+=[('r',f,off,n,len(ref)),('b',0,[bytes(h)]+q,len(new))]; s.last=None; s.b+=store(new,0); return len(new)
    def dump(s):
        o=bytearray()
        for p in s.ops:
            if isinstance(p,bytearray): o+=b'\2'+I(len(p))+p
            elif p[0]=='c': o+=b'\1'+I(*p[1:])
            elif p[0]=='r': o+=b'\3'+I(*p[1:])
            else:
                o+=b'\4'+bytes([p[1]])+I(p[3])
                sub=lambda l:b''.join((b'\1'+I(*q)) if isinstance(q,tuple) and len(q)==2 else b'\3'+I(*q[:3])+sub(q[3]) if isinstance(q,tuple) else b'\2'+I(len(q))+q for q in l)+b'\0'
                o+=sub(p[2])
        return bytes(o+b'\0')
Z={}; WANT=[] # 한 번 돌며 묶을 것을 모으고(WANT), C# 도우미로 한꺼번에 묶은 뒤 다시 돈다
def store(d,gz):
    k=(hashlib.sha256(d).digest(),gz)
    if k not in Z: Z[k]=b''; WANT.append((k,d))
    return Z[k]
def squeeze():
    W=f'{R}/build'; csc=os.environ['WINDIR']+r'\Microsoft.NET\Framework64\v4.0.30319\csc.exe'; subprocess.run([csc,'-nologo','-langversion:5','-o+','-out:'+(W+'/pack.exe').replace('/','\\'),'-main:P',(R+'/setup/setup.cs').replace('/','\\'),(R+'/tools/pack.cs').replace('/','\\')],check=True)
    with open(W+'/p.in','wb') as f:
        for (h,g),d in WANT: f.write(struct.pack('<BI',g,len(d))+d)
    subprocess.run([W+'/pack.exe',W+'/p.in',W+'/p.out'],check=True); b=open(W+'/p.out','rb').read(); i=0
    for (h,g),d in WANT:
        n=struct.unpack_from('<I',b,i)[0]; z=b[i+4:i+4+n]; i+=4+n; assert zlib.decompress(z,31 if g else 15)==d; Z[(h,g)]=z
    os.remove(W+'/p.in'); os.remove(W+'/p.out'); WANT.clear()
def delta(a,b):
    if len(a)==len(b) and len(a)>=64:
        n=len(a)//16*16; x=np.frombuffer(a[:n],'u1').reshape(-1,16); y=np.frombuffer(b[:n],'u1').reshape(-1,16); same=(x==y).all(1); e=np.flatnonzero(np.diff(same))+1; e=[0,*e.tolist(),len(same)]; r=[]
        for p,q in zip(e,e[1:]): r.append((p*16,(q-p)*16) if same[p] else b[p*16:q*16])
        if n<len(b): r.append(b[n:])
        return r
    K=12; ix={}
    for i in range(0,len(a)-K,4): ix.setdefault(a[i:i+K],i)
    r=[]; i=j=0
    while i<len(b)-K:
        p=ix.get(b[i:i+K])
        if p is None: i+=1; continue
        q=i; m=p
        while q>j and m>0 and b[q-1]==a[m-1]: q-=1; m-=1
        n=i-q+K; st=4096
        while st:
            if b[q+n:q+n+st]==a[m+n:m+n+st] and q+n+st<=len(b) and m+n+st<=len(a): n+=st
            else: st//=2
        if n<24: i+=1; continue
        if q>j: r.append(b[j:q])
        r.append((m,n)); i=j=q+n
    if j<len(b): r.append(b[j:])
    return r
def dpak(o,f,en,ko):
    A=pak.read(en); B=pak.read(ko); raw=open(en,'rb').read(); _,t=struct.unpack_from('<II',raw); t+=4; at=[]
    for e in A: at.append(struct.unpack_from('<I',raw,t+20)[0]); t+=40+8*len(e['z'])
    o.lit(b'\0'*8); T=bytearray(struct.pack('<I',len(B))); assert len(A)==len(B)
    for a,b,p in zip(A,B,at):
        start=len(o.b); assert a['name']==b['name']
        if a['info']==b['info']: o.copy(f,p,b['info'])
        else: o.lit(b['info'])
        q=p+len(a['info']); cs=[]; us=[]
        for i,z in enumerate(b['z']):
            n0=len(o.b)
            if z==a['z'][i]: o.copy(f,q,z); us.append(b['u'][i])
            else: d=zlib.decompress(z); x=zlib.decompress(a['z'][i]); o.block(f,q+2,len(a['z'][i])-6,x,d,0); us.append(len(d))
            cs.append(len(o.b)-n0); q+=len(a['z'][i])
        assert sum(cs)<=sum(us),b['name'] # 게임이 이것을 확인하고, 어기면 멈춘다
        k=len(cs); T+=b['raw']+struct.pack('<5I',start,len(b['info']),k,sum(cs),sum(us))+struct.pack(f'<{k}I',*cs)+struct.pack(f'<{k}I',*us)
    n=len(o.b); o.lit(T); h=struct.pack('<II',4,n); o.b[:8]=h; o.ops[0][:8]=h
def dlod(o,f,en,ko):
    raw=open(en,'rb').read(); N=struct.unpack_from('<I',raw,8)[0]; A={}
    for i in range(N): n,off,size,typ,cs=struct.unpack_from('<16sIIII',raw,92+32*i); A[n.split(b'\0')[0].upper()]=(off,size,cs)
    head,B,first=lod.read(ko); z=bytearray(head)+b'\0'*(first-len(head)); o.lit(bytes(z)); T=[]
    for n,typ,size,cs,d in B:
        at=len(o.b); a=A.get(n.split(b'\0')[0].upper()); x=raw[a[0]:a[0]+(a[2] or a[1])] if a else None
        if a and x==d: o.copy(f,a[0],d); T.append((n,at,size,typ,cs)); continue
        new=zlib.decompress(d) if cs else d
        if n.upper().split(b'\0')[0].endswith(b'.H3C'): w=o.camp(f,a[0]+(2 if a[2] else 0),a[2]-6 if a[2] else -1,zlib.decompress(x) if a[2] else x,new); T.append((n,at,w,typ,len(o.b)-at)); continue
        if len(store(new,0))>=len(new): o.lit(new); T.append((n,at,len(new),typ,0)); continue
        if a and a[2]: o.block(f,a[0]+2,a[2]-6,zlib.decompress(x),new,0)
        else: o.block(None,0,0,b'',new,0)
        T.append((n,at,len(new),typ,len(o.b)-at))
    t=b''.join(struct.pack('<16sIIII',*q) for q in T); o.b[len(head):len(head)+len(t)]=t; o.ops[0][len(head):len(head)+len(t)]=t
def members(b):
    r=[]; i=0
    while i<len(b):
        assert b[i:i+3]==b'\x1f\x8b\x08',(i,b[i:i+4]); fl=b[i+3]; p=i+10
        if fl&4: p+=2+struct.unpack_from('<H',b,p)[0]
        for bit in(8,16):
            if fl&bit: p=b.index(b'\0',p)+1
        if fl&2: p+=2
        d=zlib.decompressobj(-15); x=d.decompress(b[p:])+d.flush(); n=len(b)-p-len(d.unused_data); r.append((p,n,x)); i=p+n+8
    return r
def dmap(o,f,en,ko):
    A=members(open(en,'rb').read()); B=members(open(ko,'rb').read()); assert len(A)==len(B)
    for (p,n,x),(_,_,y) in zip(A,B): o.block(f,p,n,x,y,1)
if __name__=='__main__':
    ver=sys.argv[1]; F=f'{R}/build/final'; shutil.rmtree(F,ignore_errors=True); src=[]; outs=[]
    def sid(p):
        if p not in src: src.append(p)
        return src.index(p)
    todo=[(f'{R}/build/version.dll','version.dll')]
    for d,t in((f'{R}/build/KO','data/LOC/KO'),(f'{R}/build/KO_maps','data/maps/KO')):
        for q,_,fs in os.walk(d): todo+=[(os.path.join(q,x),t+'/'+os.path.relpath(os.path.join(q,x),d).replace('\\','/')) for x in sorted(fs)]
    while True:
        outs=[]
        for p,t in sorted(todo,key=lambda z:z[1]):
            e=t.replace('LOC/KO','LOC/EN').replace('maps/KO','maps/EN'); en=f'{G}/{e}'; o=Out()
            if t.endswith('.pak'): dpak(o,sid(e),en,p)
            elif t.endswith('.LOD'): dlod(o,sid(e),en,p)
            elif '/maps/' in t: dmap(o,sid(e),en,p)
            else: o.lit(open(p,'rb').read())
            d=bytes(o.b); os.makedirs(os.path.dirname(f'{F}/{t}'),exist_ok=True); open(f'{F}/{t}','wb').write(d); outs.append((t,d,o.dump()))
        if not WANT: break
        squeeze()
    subprocess.run([sys.executable,H+'/check_limits.py','final'],check=True) # 게임을 멈추게 할 것이 있으면 꾸러미를 만들지 않는다
    b=bytearray(b'H3KO\1'+s7(ver)+I(len(src)))
    for p in src: d=open(f'{G}/{p}','rb').read(); b+=s7(p)+I(len(d))+hashlib.sha256(d).digest()
    b+=I(len(outs))
    for t,d,ops in outs: b+=s7(t)+I(len(d))+hashlib.sha256(d).digest()
    for t,d,ops in outs: b+=ops
    os.makedirs(f'{R}/dist',exist_ok=True); D=f'{R}/dist/{ver}'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
    import io; z=io.BytesIO(); g=gzip.GzipFile('', 'wb',9,z,0); g.write(b); g.close(); open(f'{D}/data.bin','wb').write(z.getvalue())
    shutil.copy(f'{R}/setup/setup.cs',f'{D}/setup.cs'); sh=lambda n:hashlib.sha256(open(f'{D}/{n}','rb').read()).hexdigest().upper()
    ps=open(f'{R}/setup/install.ps1',encoding='ascii').read().replace('@VER@',ver).replace('@CS@',sh('setup.cs')).replace('@DATA@',sh('data.bin')); open(f'{D}/install.ps1','w',encoding='ascii',newline='\r\n').write(ps)
    open(f'{D}/설치.cmd','wb').write(open(f'{R}/setup/install.cmd',encoding='ascii').read().replace('\n','\r\n').encode('ascii'))
    # 올릴 것은 둘뿐이다: 저장소 맨 위의 zip과, 한 줄 설치가 부르는 install.ps1. 시각을 고정해 언제 만들어도 같은 zip이 된다
    import zipfile; shutil.copy(f'{R}/NOTO_LICENSE.txt',D)
    with zipfile.ZipFile(f'{R}/Heroes3HD_Korean_Patch_v{ver}.zip','w') as Z:
        for n in ('data.bin','install.ps1','setup.cs','설치.cmd','NOTO_LICENSE.txt'):
            i=zipfile.ZipInfo(f'Heroes3HD_Korean_Patch_v{ver}/{n}',(2027,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; Z.writestr(i,open(f'{D}/{n}','rb').read())
    open(f'{R}/install.ps1','wb').write(open(f'{D}/install.ps1','rb').read())
    print(ver,'파일',len(outs),'결과',sum(len(d) for _,d,_ in outs),'작업',len(b),'꾸러미',len(z.getvalue()))
