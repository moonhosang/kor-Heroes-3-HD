# 용어집(text/glossary.tsv)을 만든다: 분류, 영문, 한국어, 근거(정발 명시/위키/미확인)
import re,os
R=os.path.join(os.path.dirname(__file__),'..'); N=lambda s:re.sub(r'[^a-z]','',s.lower()); out={}
fix={'Halberdier':'도끼창병','Centaur Captain':'켄타우로스 대장','Wood Elf':'우드 엘프','Dendroid Guard':'덴드로이드 가드','Gog':'고그','Efreeti':'이프리트','Efreet Sultan':'이프리트 술탄','Ballista':'쇠뇌','Ammo Cart':'탄약 수레','First Aid Tent':'응급치료 텐트','Mage':'마법사',
'Town Portal':'귀환','Dispel':'해제','Haste':'신속','Slow':'서행','Slayer':'괴물 사냥꾼','Air Shield':'공기의 방패','Inferno':'화염폭발','Implosion':'내파','Visions':'예견','Blind':'눈멀기','Berserk':'버서크','Anti-Magic':'마법 거부','Meteor Shower':'소나기 운석','Protection from Air':'대기 마법 방어','Prot. from Water':'물 마법 방어','Prot. from Earth':'대지 마법 방어',
"Pathfinding":'탐험술','Eagle Eye':'독수리의 눈','Air Magic':'대기 마법','Water Magic':'물 마법','Earth Magic':'대지 마법','Fire Magic':'불 마법','Necromancy':'심령술','Sorcery':'마술','Wisdom':'지혜','Intelligence':'지식','Offense':'공격술','Armorer':'갑옷술','First Aid':'응급치료','Resistance':'마법 저항','Leadership':'지휘력',
'Demoniac':'마귀','Heretic':'이교도','Charm of Mana':'마나 팔찌','Still Eye of the Dragon':'조용한 드래곤의 눈'}
guess={'Gold Golem':'황금 골렘','Diamond Golem':'다이아몬드 골렘','Catapult':'투석기','Fear ( disabled )':'공포','Stone Gaze':'석화 응시','Poison':'독','Bind':'속박','Disease':'질병','Paralyze':'마비','Age':'노화','Death Cloud':'죽음의 구름','Thunderbolt':'벼락','Dispel Helpful Spells':'이로운 마법 해제','Death Stare':'죽음의 응시','Spell Book':'마법책','Spell Scroll':'마법 스크롤','The Grail':'성궤','Glyph of Gallantry':'용기의 문장','Ring of Infinite Gems':'끊임없는 보석 반지'}
fix.update(guess); fix['Pendant of Negativity']='부정의 펜던트'
official={'Necromancy','Demoniac','Heretic','Charm of Mana','Inferno(town)'}
unsure=set(guess)-{'The Grail','Spell Scroll','Gold Golem','Diamond Golem','Catapult','Death Stare','Ring of Infinite Gems'}|{'Prot. from Water','Prot. from Earth','Air Shield','Offense'}
kind=''
for l in open(f'{R}/work/gloss_raw.txt',encoding='utf-8'):
    l=l.rstrip('\n')
    if l.startswith('##'): kind=l[3:]; continue
    en,_,v=l.partition(' => '); c=v.split(' ; ')[0]; c=c.split(':',1)[-1] if ':' in c else c
    for pre in v.split(' ; '):
        m=re.search(r'ruby\(([^,]+),',pre)
        if m: c=m[1]; break
    c=c.split('|')[-1]; c=re.sub(r'\[.*?\]|\(.*?\)|^[. ]+','',c).strip(' ,(')
    if kind=='creature' and ('/' in c or '레벨' in c):
        t=c.split('/')[-1].split(); w=c.split('/')[0].split(':')[-1].split(); c=' '.join(w) if ' '.join(w) in c.split('/')[-1] else t[-1]
    if kind=='class': c=c.split()[-1]
    if kind=='creature' and c.endswith(' 소환'): c=c[:-3]
    c=re.sub(r"^[A-Za-z' ]+(?=[가-힣])",'',c)
    c={'Death Knight':'죽음의 기사','Battle Mage':'전투 마법사'}.get(en,c) if kind=='class' else c
    c=fix.get(en,c); src='정발 명시' if en in official else '미확인' if en in unsure or c in('','-') else '위키'
    out[kind,en]=(c if c!='-' else '',src)
T={'Castle':'캐슬','Rampart':'램파트','Tower':'타워','Inferno':'인페르노','Necropolis':'네크로폴리스','Dungeon':'던전','Stronghold':'스트롱홀드','Fortress':'포트리스'}
for a,b in T.items(): out['town',a]=(b,'정발 명시' if a=='Inferno' else '위키')
K='''오린 발래스카 에드릭 실비아 하트_경 소샤 크리스챤 티리스 라이언 아델라 커스버트 아델레이드 잉엄 사냐 로이니스 케이틀린
메팔라 우프레틴 제노바 라일란드 토그림 이보르 클랜시 키레 코로니어스 울란드 엘리샤 젬 말콤 멜로디아 알라가 에어리스
피케드람 테인 죠세핀 닐라 토로사 파프너 리사 이오나 아스트럴 헤일론 세레나 다레미스 테오도러스 솔미르 사이라 아인
피오나 라쉬카 마리우스 이그나티어스 옥타비아 칼 파이어 니무스 에이든 크시론 액시스 올레마 칼리드 애쉬 지다르 크사르팍스
스트레이커 보키얼 모운더 차르나 타미카 이스라 클라비어스 갈스란 셉티나 아이슬린 산드로 님부스 싼트 크사이 비도미나 나가쉬
로렐라이 알라크 데이스 아지트 다마콘 거너 싱카 샤크티 알라마 재가 말레키스 제다이트 게온 데머 세핀로스 다크스톤
요그 거니슨 자바카스 시바 그레친 크렐리온 크랙_핵 타이락소 거드 베이 데싸 테렉 쥬빈 군둘라 오리스 사우럭
브론 드라콘 와이스탄 타자르 알킨 코백 거울프 브로길드 머란다 로식 보이 버디쉬 메리스트 스티그 안드라 티바'''.split()
H=[l.split('\t')[0].strip() for l in open(f'{R}/work/orig/HOTRAITS.TXT','rb').read().decode('cp1252').split('\r\n')[2:]]; H=[h for h in H if h]
assert len(H)==len(K)==128,(len(H),len(K))
for a,b in zip(H,K): out['hero',a]=(b.replace('_',' '),'위키')
with open(f'{R}/text/glossary.tsv','w',encoding='utf-8',newline='\n') as f:
    f.write('분류\t영문\t한국어\t근거\n'); [f.write(f'{k}\t{e}\t{v}\t{s}\n') for (k,e),(v,s) in out.items()]
bad=[(k,e,v) for (k,e),(v,s) in out.items() if not v or len(v)>18 or re.search(r'[A-Za-z|:/]',v)]; print(len(out),'비었거나 이상한 것',len(bad)); print(bad)
for (k,e),(v,_) in out.items():
    try: [c.encode('euc-kr') for c in v]
    except Exception as x: print('EUC-KR 밖',e,v)
