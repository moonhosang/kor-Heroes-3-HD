import struct,zlib
def read(path):
    d=open(path,'rb').read(); assert d[:4]==b'LOD\0'; n=struct.unpack_from('<I',d,8)[0]; r=[]
    for i in range(n):
        raw16,off,size,typ,cs=struct.unpack_from('<16sIIII',d,92+32*i); raw=d[off:off+(cs or size)]; r.append([raw16,typ,size,cs,raw])
    return d[:92],r,min(struct.unpack_from('<I',d,92+32*i+16)[0] for i in range(n))
def name(e): return e[0].split(b'\0')[0].decode('latin1').upper()
def data(e): return zlib.decompress(e[4]) if e[3] else e[4]
def put(e,b): z=zlib.compress(b,9); e[2],e[3],e[4]=len(b),len(z),z
def write(path,head,r,first):
    t=bytearray(head); off=first; body=bytearray()
    for n,typ,size,cs,raw in r: t+=struct.pack('<16sIIII',n,off+len(body),size,typ,cs); body+=raw
    assert len(t)<=first; open(path,'wb').write(bytes(t).ljust(first,b'\0')+body)
