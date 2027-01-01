# 게임 글 파일을 번역 단위로 나누고(extract), 번역을 검사하고(check), 다시 합친다(join은 build_text.py가 쓴다)
import re,os,sys,glob
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); O=f'{R}/work/orig'
SKIP='BALLIST BUILDING CRANIM CREDITS CRGENERC EDITOR EDITRCMD HEROES HOTRAITS MOVEMENT OBJECTS OBJTMPLT WALLS MONOLITH'.split()
# 파일: (시작 줄, 번역하는 칸 또는 None=전부)
CFG={'ARTRAITS':(2,(0,21)),'ARRAYTXT':(1,None),'CAMPBTTN':(1,None),'CAMPDIAG':(0,(1,)),'CAMPHIGH':(0,None),'CRBANKS':(2,(0,)),'CRTRAITS':(2,(0,1,22)),'GENRLTXT':(1,None),'HCTRAITS':(2,(0,)),'HELP':(2,(0,1)),'HEROSPEC':(2,(0,1,2)),'REGIONS':(1,(0,)),'SPTRAITS':(3,(0,1,28,29,30,31)),'SSTRAITS':(2,(0,1,2,3))}
SEC=re.compile(r'^(//|gs[A-Z]|g[A-Z][A-Za-z]+$|[A-Z]+_[A-Z_]+ *$|Note: Do not|Insert all data)')
def rows(n): return [l.split('\t') for l in open(f'{O}/{n}.TXT','rb').read().decode('cp1252').split('\r\n')]
def cells(n):
    a,cs=CFG.get(n,(0,None)); T=rows(n)
    for i in range(a,len(T)):
        for j,c in enumerate(T[i]):
            if (cs is None or j in cs) and re.search('[A-Za-z]',c) and not SEC.match(c): yield i,j,c
def files(): return [n for n in (os.path.basename(p)[:-4] for p in sorted(glob.glob(f'{O}/*.TXT'))) if n not in SKIP]
def units(n):
    u={}
    for i,j,c in cells(n): u.setdefault(c,f'{i}:{j}')
    return {k:c for c,k in u.items()}
def load(p):
    if not os.path.exists(p): return {}
    o={}; s=open(p,encoding='utf-8').read().replace('\r\n','\n')
    for b in re.split(r'(?m)^### ',s)[1:]: k,_,t=b.partition('\n'); o[k.strip()]=t[:-1] if t.endswith('\n') else t
    return o
def dump(p,u): open(p,'w',encoding='utf-8',newline='\n').write(''.join(f'### {k}\n{t}\n' for k,t in u.items()))
FMT=re.compile(r'%[-+0-9.]*[a-zA-Z%]')
def bad(en,ko):
    e=[]
    if FMT.findall(en)!=FMT.findall(ko): e.append(f'서식 {FMT.findall(en)} -> {FMT.findall(ko)}')
    if en.count('{')!=ko.count('{') or en.count('}')!=ko.count('}'): e.append('중괄호 수')
    if en.startswith('{') and '\n\n' in en and '\n\n' not in ko: e.append('제목 뒤 빈 줄')
    if '\t' in ko or '\r' in ko: e.append('탭')
    x=sorted({c for c in ko if not(c=='\n' or ' '<=c<='~' or c in '©®™' and c in en or '가'<=c<='힣' and in2350(c))})
    if x: e.append('못 쓰는 글자 '+''.join(x))
    if not ko.strip(): e.append('빔')
    lw=re.findall(r'(?<![%A-Za-z])[a-z]{3,}',ko)
    if len(lw)>1 and re.search('[가-힣]',ko): e.append('영문 남음 '+' '.join(lw[:5]))
    return e
def in2350(c):
    try: b=c.encode('euc-kr'); return len(b)==2 and 0xb0<=b[0]<=0xc8
    except Exception: return False
def terms():
    g={}; k=''
    for l in open(f'{R}/text/glossary.tsv',encoding='utf-8').read().split('\n')[1:]:
        if l: a,b,c,_=l.split('\t'); g[a,b.strip().lower()]=c
    for l in open(f'{R}/text/terms.txt',encoding='utf-8'):
        l=l.strip()
        if l.startswith('['): k=l[1:-1]
        elif l and l[0]!='#': a,_,b=l.partition('='); g[k,a.lower()]=b
    return g
# 이름뿐인 칸은 용어집으로 채운다
AUTO={('ARTRAITS',0):['artifact'],('CRTRAITS',0):['creature'],('HCTRAITS',0):['class'],('SPTRAITS',0):['spell'],('SSTRAITS',0):['skill'],('TOWNTYPE',0):['town'],('OBJNAMES',0):['place'],('MINENAME',0):['place'],('GARRISON',0):['place'],('CRBANKS',0):['place'],('CRGEN1',0):['dwelling'],('CRGEN4',0):['dwelling'],('DWELLING',0):['dwelling','building'],('BLDGNEUT',0):['building'],('BLDGSPEC',0):['building'],('RESTYPES',0):['common'],('TERRNAME',0):['common'],('SKILLLEV',0):['common'],('PRISKILL',0):['common'],('PLCOLORS',0):['common'],('ARTSLOTS',0):['common'],('HEROSPEC',0):['spell','skill']}
def auto(n,k,c,g):
    s=c.strip().strip('"').lower(); up=s.startswith('upg. ')
    for kd in AUTO.get((n,int(k.split(':')[1])),[]):
        v=g.get((kd,s[5:] if up else s))
        if v: return ('향상된 ' if up else '')+v
if __name__=='__main__':
    g=terms(); todo=0
    for n in files():
        u=units(n); ko=load(f'{R}/text/ko/{n}.txt'); a={k:auto(n,k,c,g) for k,c in u.items()}
        if sys.argv[1]=='extract':
            rest={k:c for k,c in u.items() if not a[k]}
            if n=='CRTRAITS':
                plural={r[1]:r[0] for r in rows(n) if len(r)>1}; rest={k:c for k,c in rest.items() if not(k.endswith(':1'))}
            todo+=sum(map(len,rest.values())); print(n,len(u),'남음',len(rest),sum(map(len,rest.values())),end=' | ')
            if rest: dump(f'{R}/work/en/{n}.txt',rest)
        else:
            en=load(f'{R}/work/en/{n}.txt'); m=[k for k in en if k not in ko]; x=[k for k in ko if k not in en]; todo+=len(m)
            if m or x: print(f'{n}: 빠짐 {len(m)} {m[:6]} 남는 것 {x[:4]}')
            for k in en:
                if k in ko:
                    for e in bad(en[k],ko[k]): print(f'{n} {k}: {e} :: {ko[k][:60]!r}')
    print('\n합계',todo)
