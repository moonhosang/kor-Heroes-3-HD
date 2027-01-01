# HD 그림 묶음(.pak): u32 판(4), u32 목차 자리 / 목차: u32 개수, {이름20, 자리, 배치글 길이, 덩이 수, 압축합, 원래합, 압축[], 원래[]}
import struct,zlib
def read(p):
    b=open(p,'rb').read(); v,o=struct.unpack_from('<II',b); assert v==4; n=struct.unpack_from('<I',b,o)[0]; o+=4; r=[]
    for _ in range(n):
        nm=b[o:o+20]; at,il,k,cs,rs=struct.unpack_from('<5I',b,o+20); c=struct.unpack_from(f'<{k}I',b,o+40); u=struct.unpack_from(f'<{k}I',b,o+40+4*k); o+=40+8*k
        assert sum(c)==cs and sum(u)==rs; q=at+il; z=[]
        for x in c: z.append(b[q:q+x]); q+=x
        r.append({'raw':nm,'name':nm.split(b'\0')[0].decode(),'info':b[at:at+il],'z':z,'u':list(u)})
    assert o==len(b),(o,len(b)); return r
def block(e,i): return zlib.decompress(e['z'][i])
def put(e,i,d): e['z'][i]=zlib.compress(d,9); e['u'][i]=len(d)
def write(p,r):
    b=bytearray(8); t=bytearray(struct.pack('<I',len(r)))
    for e in r:
        k=len(e['z']); t+=e['raw']+struct.pack('<5I',len(b),len(e['info']),k,sum(map(len,e['z'])),sum(e['u']))+struct.pack(f'<{k}I',*map(len,e['z']))+struct.pack(f'<{k}I',*e['u']); b+=e['info']+b''.join(e['z'])
    struct.pack_into('<II',b,0,4,len(b)); open(p,'wb').write(b+t)
