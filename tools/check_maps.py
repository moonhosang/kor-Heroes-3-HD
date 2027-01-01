# 맵·캠페인 번역 검사: 빠짐, 서식, 못 쓰는 글자. 인자로 파일 이름 앞부분을 주면 그것만 본다
import sys,glob,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import units
t=0
for p in sorted(glob.glob(units.R+'/work/en_maps/*.txt')):
    n=os.path.basename(p)
    if len(sys.argv)>1 and not any(n.startswith(a) for a in sys.argv[1:]): continue
    en=units.load(p); ko=units.load(f'{units.R}/text/ko_maps/{n}'); m=[k for k in en if k not in ko]; x=[k for k in ko if k not in en]; t+=len(m)
    if m or x: print(n,'빠짐',len(m),m[:5],'남는 것',x[:5])
    for k in en:
        if k in ko:
            for e in units.bad(en[k],ko[k]): print(n,k,e,'::',repr(ko[k][:50]))
print('빠진 단위',t)
