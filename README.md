# (kor) Heroes of Might & Magic III - HD Edition

Heroes of Might & Magic III - HD Edition(히어로즈 오브 마이트 앤 매직 3 HD, Steam) 비공식 한국어 패치입니다. 메뉴, 도움말, 유닛과 마법 설명, 캠페인, 시나리오 맵, 영상 자막은 물론 그림에 그려진 글자까지 번역했습니다. 용어는 한국어 정발판과 국내 팬들이 써 온 말을 따랐습니다.

> ### ⚠️ 이름이 `- HD Edition`으로 끝나는 게임만 됩니다
> Steam에는 이름이 비슷한 히어로즈 3가 여러 개 있습니다. **한글 이름으로 나오는 "히어로즈 오브 마이트 앤 매직 III"는 다른 게임입니다.** 그 게임에는 **[전용 한국어 패치](https://github.com/moonhosang/kor-Heroes-of-Might-and-Magic-III)** 를 쓰세요. [어느 게임인지 확인하기](#내-게임이-맞는지-확인하기)

**[내 게임이 맞는지 확인하기](#내-게임이-맞는지-확인하기)** · **[설치하러 가기](#설치)** · [게임 폴더를 못 찾을 때](#게임-폴더를-못-찾을-때) · [제거와 버전 바꾸기](#제거와-버전-바꾸기)

![메인 메뉴](images/menu.jpg)

## 이렇게 한글로 나옵니다

**영웅**: 능력치, 특기, 기술, 아티팩트
![영웅 화면](images/hero.jpg)

**타운 회관**: 건물 이름과 설명
![회관](images/hall.jpg)

**마법책**
![마법책](images/spell.jpg)

**레벨 업**: 이름에 맞춰 조사(은/는, 을/를)가 저절로 바뀝니다
![레벨 업](images/level.jpg)

**시나리오**: 맵 이름과 설명, 승리 조건
![저장 화면](images/save.jpg)

## 내 게임이 맞는지 확인하기
Steam 라이브러리에서 이름을 보세요. **영어 이름 끝에 `- HD Edition`이 붙어 있으면 맞습니다.**

![라이브러리에서 HD Edition이 맞는 게임이고 나머지 둘은 다른 게임이다](images/which.png)

| Steam에 나오는 이름 | 이 패치 | 어떤 게임인가 | 게임 폴더의 실행 파일 |
|---|---|---|---|
| **[Heroes of Might & Magic III - HD Edition](https://store.steampowered.com/app/297000/)** | **됩니다** | 2015년에 나온 HD판. 원작 "에라시아의 부활"만 들어 있고 확장팩은 없음 | `HOMM3 2.0.exe` |
| [히어로즈 오브 마이트 앤 매직 III](https://store.steampowered.com/app/4921760/) | 안 됩니다. [전용 패치](https://github.com/moonhosang/kor-Heroes-of-Might-and-Magic-III)가 있습니다 | 2026년 8월 Steam에 나온 1999년 원작. 확장팩 "아마겟돈 블레이드"와 "쉐도우 오브 데스"가 들어 있음 | `heroes3.exe` |
| [Heroes of Might and Magic III: Horn of the Abyss](https://store.steampowered.com/app/5061200/) | 안 됩니다 | 팬이 만든 확장팩 | `h3hota.exe` |

- **이름이 한글이라고 한국어판은 아닙니다.** Steam 상점에서 제목만 한글로 보이는 것이고, 세 게임 모두 공식 한국어가 없습니다.
- **셋 다 있어도 괜찮습니다.** 설치기는 HD Edition만 찾아 설치하고 나머지 두 게임은 건드리지 않습니다.
- HD Edition이 없고 다른 히어로즈 3만 있으면 이 패치를 쓸 수 없습니다. 파일을 그 폴더에 복사해 넣어도 한글로 나오지 않습니다.

## 설치
컴퓨터를 잘 몰라도 그대로 따라 하면 됩니다. 1분이면 끝납니다. **게임이 켜져 있으면 먼저 끄세요.** 게임 이름이 `- HD Edition`으로 끝나는지도 [먼저 확인하세요](#내-게임이-맞는지-확인하기).

### 1. 키보드에서 윈도우 키를 누른 채 R을 누릅니다
윈도우 키는 키보드 왼쪽 아래에 있는 창문 모양 키입니다.

![윈도우 키와 R](images/step1.png)

### 2. `cmd`라고 쓰고 "확인"을 누릅니다
화면 왼쪽 아래에 작은 창이 뜹니다. 까만 창이 열리면 잘된 것입니다.

![실행 창에 cmd를 쓰고 확인을 누른다](images/step2.png)

### 3. 아래 한 줄을 복사합니다
회색 상자 오른쪽 끝의 **네모 두 개가 겹친 단추**를 누르면 복사됩니다.

```
powershell "[Net.ServicePointManager]::SecurityProtocol=3072; irm https://github.com/moonhosang/kor-Heroes-3-HD/raw/main/install.ps1 | iex"
```

![회색 상자 오른쪽의 복사 단추](images/step3.png)

### 4. 까만 창을 누르고, 붙여 넣은 뒤 Enter를 누릅니다
붙여 넣기는 까만 창 안에서 **마우스 오른쪽 단추를 한 번 누르면** 됩니다. `Ctrl`을 누른 채 `V`를 눌러도 됩니다. 아래처럼 글이 나타나면 키보드의 **Enter**를 누르세요.

![까만 창에 한 줄을 붙여 넣은 모습](images/step4.png)

### 5. 잠깐 기다립니다
약 30MB를 내려받습니다. 까만 창을 닫지 마세요.

![내려받는 중](images/step5.png)

### 6. 설치 창이 뜨면 "설치"를 누릅니다
게임 폴더는 저절로 찾습니다.

![설치 단추](images/step6.png)

"이 앱이 디바이스를 변경할 수 있도록 허용하시겠어요?"라는 창이 뜨면 "예"를 누르세요. 게임 폴더에 쓸 권한이 없을 때만 나옵니다.

### 7. "설치했습니다"가 나오면 끝입니다
창을 모두 닫고, Steam에서 **`Heroes of Might & Magic III - HD Edition`**을 켜세요. 한글 이름으로 나오는 히어로즈 3를 켜면 영어로 나옵니다.

![설치 완료](images/step7.png)

> Steam에서 게임 언어는 **영어**여야 합니다. Steam에서 게임을 오른쪽 단추로 눌러 **속성 > 일반 > 언어**에서 볼 수 있습니다.

### 까만 창이 싫다면: 파일로 설치하기
1. **[패치 내려받기 (v1.0)](https://github.com/moonhosang/kor-Heroes-3-HD/raw/main/Heroes3HD_Korean_Patch_v1.0.zip)**를 누르면 바로 내려받습니다.
2. 내려받은 파일을 오른쪽 단추로 눌러 **"압축 풀기"**를 고릅니다. 풀지 않고 안에서 바로 실행하면 되지 않습니다.
3. 풀린 폴더에서 **`설치.cmd`**를 두 번 누릅니다. 파란 "Windows의 PC 보호" 창이 뜨면 **"추가 정보 > 실행"**을 누르세요. 인터넷에서 받은 파일이라 나오는 경고입니다.
4. 위의 6번부터 이어서 하면 됩니다.

## 게임 폴더를 못 찾을 때
보통은 저절로 찾으므로 건너뛰어도 됩니다. 설치 창에 게임 폴더가 나오지 않을 때만 하세요. 그 전에 [HD Edition이 맞는지](#내-게임이-맞는지-확인하기)부터 보세요. 다른 히어로즈 3만 설치되어 있으면 설치기가 게임을 찾지 못합니다.

**1. Steam 라이브러리에서 게임을 오른쪽 단추로 누르고 "관리 > 로컬 파일 탐색"을 누릅니다.**

![관리에서 로컬 파일 탐색](images/path1.png)

"속성 > 설치된 파일"에서 "로컬 파일 탐색"을 눌러도 같습니다.

![속성의 설치된 파일](images/steam.png)

**2. 게임 폴더가 열리면 맨 위 주소 칸의 빈 곳을 누르고, `Ctrl`을 누른 채 `C`를 눌러 주소를 복사합니다.** `HOMM3 2.0`이 보이면 맞는 폴더입니다. `heroes3`나 `h3hota`가 보이면 다른 게임의 폴더입니다.

![게임 폴더와 주소 칸](images/path2.png)

**3. 설치 창에서 "폴더 고르기"를 누르고, 아래 "파일 이름" 칸에 `Ctrl`+`V`로 붙여 넣은 뒤 "열기"를 누릅니다.**

![파일 이름 칸에 주소를 붙여 넣는다](images/path3.png)

**4. 게임 폴더로 옮겨 가면 `HOMM3 2.0`을 누르고 "열기"를 누릅니다.** 이제 "설치"를 누르면 됩니다.

![HOMM3 2.0을 고른다](images/path4.png)

## 제거와 버전 바꾸기
- **제거**: 설치할 때와 똑같이 한 뒤 "설치" 대신 **"제거"**를 누릅니다. 게임이 처음 상태로 돌아갑니다.
- **버전 바꾸기**: 어떤 버전이든 그냥 실행해 설치하면 그 버전이 됩니다. 올리든 내리든 먼저 제거할 필요가 없습니다.

## 문제가 생기면
- **"게임 파일이 원본과 다릅니다"**: 다른 한글패치나 모드가 게임 파일을 바꾼 경우입니다. 위 그림의 "게임 파일 무결성 검사"를 누르고, 끝나면 다시 설치하세요.
- **"Download failed"**: 인터넷 연결을 확인하거나 위의 "파일로 설치하기"로 하세요.
- **게임이 영어로 나온다**: 먼저 켠 게임이 [HD Edition인지](#내-게임이-맞는지-확인하기) 보세요. 맞다면 Steam의 게임 언어가 영어인지 보세요. 게임이 업데이트되어 안이 달라졌다면 패치가 스스로 물러난 것입니다. `%LOCALAPPDATA%\Heroes3HDKorean\last.log`를 Issues에 올려 주세요.
- 글자가 잘리거나 어색한 곳은 Issues에 스크린샷으로 알려 주세요.

## 백신 예외로 두기
위의 방법으로도 백신이 자꾸 `version.dll`을(를) 막거나 지울 때 쓰는 **마지막 방법**입니다. 백신 전체를 끄지 말고, `version.dll` **하나만** 예외로 두세요. 아래는 윈도우 백신(Windows 보안) 기준이며, 다른 백신은 그 백신의 "예외"나 "허용" 설정에 같은 파일를 넣으면 됩니다.

1. 검색에 **"Windows 보안"**을 쳐서 엽니다.
2. **"바이러스 및 위협 방지"**를 누르고, "바이러스 및 위협 방지 설정" 아래의 **"설정 관리"**를 누릅니다.
3. 맨 아래 **"제외"**에서 **"제외 추가 또는 제거"**를 누릅니다. "예"가 뜨면 누릅니다.
4. "제외 추가 > 파일"를 누르고, 게임 폴더의 **`version.dll`**을(를) 고릅니다. 게임 폴더는 Steam에서 게임을 오른쪽 단추로 눌러 속성 > 설치된 파일 > 로컬 파일 탐색으로 엽니다. 파일가 보이지 않으면 한글패치를 먼저 설치하세요.

이 파일의 소스는 [`src/version.c`](src/version.c)에 공개되어 있어 직접 확인할 수 있습니다.

**되돌리기**: 같은 화면(3번)에서 그 파일를 골라 **"제거"**를 누릅니다. 한글패치를 지운 뒤에는 예외도 없애 주세요.

> 예외로 둔 곳은 백신이 검사하지 않습니다. 그 파일에는 한글패치 파일만 두고, 백신 전체를 끄지는 마세요.

## 안전한가
- **설치 exe가 없습니다.** PowerShell은 시작만 하고, 나머지는 누구나 읽을 수 있는 C# 소스 [`setup/setup.cs`](setup/setup.cs)를 윈도우에 들어 있는 컴파일러로 그 자리에서 만들어 실행합니다.
- **따로 설치할 것이 없습니다.** 윈도우 8부터 기본으로 들어 있는 것만 씁니다.
- **게임의 원본 파일은 하나도 고치지 않습니다.** `version.dll`, `data\LOC\KO`, `data\maps\KO`를 더할 뿐입니다.
- 실행 파일은 게임 안에서 한글을 그리는 `version.dll` 하나이며 소스는 [`src/version.c`](src/version.c)입니다. 게임이 켜져 있는 동안 메모리에서 글자 그리는 부분을 바꿉니다. 서명이 없어 백신이 경고하거나 잠시 검사할 수 있습니다.
- 시작 프로그램 등록과 레지스트리 쓰기가 없습니다. 인터넷에는 패치를 내려받을 때만 접속합니다.
- 내려받은 파일과 만들어진 파일은 모두 SHA-256으로 확인합니다.

| 파일 | SHA-256 |
|---|---|
| `Heroes3HD_Korean_Patch_v1.0.zip` | `3a3e41dd25c08a0aee1257d7fcdce552b8732a7c88b7a6573ff2399bad562abb` |
| `install.ps1` | `0da68d86856622d3ee074bb2f715ad19341a680060c523148adcea02ba125fa1` |
| `version.dll` | `6884cacfd280ae3b196b4492db33265f2666015a882c3657fb192ecfdd5c7ecf` |

## 알아두기
- 2027년 1월 현재 Steam판에서 만들었습니다. 디스크 공간은 약 180MB 필요합니다.
- 윈도우 11, 1920x1080에서 확인했습니다. 윈도우 8과 10에서 돌도록 만들었지만 **실제 기기에서는 아직 확인하지 못했습니다.**
- 게임에서는 메뉴, 캠페인 시작, 모험 지도, 영웅, 타운, 회관, 고용, 선술집, 마법책, 전투, 레벨 업, 저장 화면을 확인했습니다. **시장, 퍼즐 지도, 튜토리얼과 캠페인 뒷부분은 아직 게임에서 보지 못했습니다.**
- 게임 전에 나오는 작은 실행기, 맵 편집기, 음성, 제작진 이름은 영어로 남습니다.
- 번역은 Claude로 했으며 사람이 전체를 감수하지는 않았습니다.

## 저장소 구성
- `text/`: 번역문. [`STYLE.md`](text/STYLE.md)는 번역 지침, `glossary.tsv`와 `terms.txt`는 용어집
- `src/`: `version.dll` 소스, `setup/`: 설치기 소스, `tools/`: 빌드와 검사 도구
- `rebuild.sh`: 저장소와 게임만으로 처음부터 다시 만들기
- [`PROMPTS.md`](PROMPTS.md): 만든 방법, 목표와 원칙, 다시 쓸 수 있는 프롬프트

## 글꼴과 권리
한글은 Noto Serif KR과 Noto Sans KR입니다([SIL Open Font License 1.1](NOTO_LICENSE.txt)). 패치의 글꼴 그림에는 나란히 쓰이는 게임의 영문 글자가 함께 들어 있습니다. 그 밖의 게임 자료는 바뀐 부분만 담고 나머지는 사용자의 게임 파일에서 가져오므로 정품 게임이 필요합니다. 용어는 한국어 정발판과 나무위키의 표기를 참고했습니다. Heroes of Might & Magic은 소유자의 상표이며 이 패치와 관련이 없습니다.

## 한국어 패치 목록
| 게임 | 한글 이름 | 공개한 날 | 최근 수정 |
|---|---|---|---|
| [Super Mega Baseball 4](https://github.com/moonhosang/kor-Super-Mega-Baseball-4) | 슈퍼 메가 베이스볼 4 | 2026-12-29 |  |
| [Field of Glory II](https://github.com/moonhosang/kor-Field-of-Glory-2) | 필드 오브 글로리 2 | 2026-12-30 |  |
| [Field of Glory II: Medieval](https://github.com/moonhosang/kor-Field-of-Glory-2-Medieval) | 필드 오브 글로리 2: 미디블 | 2026-12-30 |  |
| [Sengoku Jidai](https://github.com/moonhosang/kor-Sengoku-Jidai) | 전국시대 - 필드 오브 글로리 | 2026-12-30 |  |
| [Sonic Adventure DX](https://github.com/moonhosang/kor-Sonic-Adventure-DX) | 소닉 어드벤처 DX | 2026-12-30 |  |
| [Wizardry 8](https://github.com/moonhosang/kor-Wizardry-8) | 위저드리 8 | 2026-12-31 |  |
| [Stranger of Sword City](https://github.com/moonhosang/kor-Stranger-of-Sword-City) | 스트레인저 오브 소드 시티 | 2026-12-31 |  |
| [Mordheim: City of the Damned](https://github.com/moonhosang/kor-Mordheim) | 모드하임: 저주받은 자들의 도시 | 2026-12-31 |  |
| [METAL GEAR SOLID V: THE PHANTOM PAIN](https://github.com/moonhosang/kor-Metal-Gear-Solid-V) | 메탈기어 솔리드 V: 더 팬텀 페인 | 2026-12-31 | 2027-01-01 (v1.1) |
| [Warhammer: Vermintide 2](https://github.com/moonhosang/kor-Warhammer-Vermintide-2) | 워해머: 버민타이드 2 | 2026-12-31 | 2027-01-02 (v1.2.12) |
| [Heroes of Might & Magic III - HD Edition](https://github.com/moonhosang/kor-Heroes-3-HD) | 히어로즈 오브 마이트 앤 매직 3 HD | 2027-01-01 |  |
| [Mary Skelter Finale](https://github.com/moonhosang/kor-Mary-Skelter-Finale) | 신옥탑 메리스켈터 Finale | 2027-01-02 |  |
| [XenoShyft](https://github.com/moonhosang/kor-XenoShyft) | 제노쉬프트 | 2027-01-02 |  |
| [Heroes of Might and Magic III](https://github.com/moonhosang/kor-Heroes-of-Might-and-Magic-III) | 히어로즈 오브 마이트 앤 매직 III | 2027-01-02 |  |
| [Fell Seal: Arbiter's Mark](https://github.com/moonhosang/kor-Fell-Seal-Arbiters-Mark) | 펠 씰: 아비터의 표식 | 2027-01-03 |  |
| [The Witcher Adventure Game](https://github.com/moonhosang/kor-The-Witcher-Adventure-Game) | 위쳐 어드벤처 게임 | 2027-01-03 |  |
