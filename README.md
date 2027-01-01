# (kor) Heroes of Might & Magic III - HD Edition

Heroes of Might & Magic III - HD Edition(히어로즈 오브 마이트 앤 매직 3 HD, Steam)를 한국어로 즐기기 위한 비공식 **한글패치**입니다. 글, 캠페인, 맵, 그림에 그려진 글자까지 한국어로 바뀝니다. 용어는 한국어 정발판에서 쓰던 것을 따랐습니다.

![시스템 설정](images/options.jpg)
![저장 화면](images/save.jpg)

## 설치
게임을 끄고, 시작 단추에서 **PowerShell**을 찾아 연 뒤 아래 한 줄을 붙여 넣고 Enter를 누르세요.

```powershell
[Net.ServicePointManager]::SecurityProtocol=3072; irm https://github.com/moonhosang/kor-Heroes-3-HD/releases/latest/download/install.ps1 | iex
```

창이 뜨면 **설치**를 누르면 됩니다. 게임 폴더는 저절로 찾습니다.

![설치 창](images/setup.png)

한 줄 설치가 안 되면 릴리스의 `Heroes3HD-Korean-1.0.zip`을 받아 압축을 풀고 `설치.cmd`를 실행하세요.

### 버전 바꾸기와 제거
- **어떤 버전이든 그냥 실행하면 그 버전이 됩니다.** 올리든 내리든 먼저 제거할 필요가 없습니다.
- 같은 창에서 **제거**를 누르면 게임이 처음 상태로 돌아갑니다.

## 안전한가
- **설치 exe가 없습니다.** PowerShell은 시동만 하고, 나머지는 누구나 읽을 수 있는 C# 소스 `setup.cs`를 그 자리에서 컴파일해 실행합니다.
- **따로 설치할 것이 없습니다.** 윈도우 8부터 기본으로 들어 있는 것만 씁니다.
- **게임의 원본 파일은 하나도 고치지 않습니다.** `version.dll`, `data\LOC\KO`, `data\maps\KO`를 더할 뿐입니다.
- 받은 파일과 만들어진 파일은 모두 SHA-256으로 확인합니다.
- 실행 파일은 글자를 그리는 `version.dll` 하나이며 소스는 `src/version.c`입니다. 서명이 없어 백신이 처음에 잠시 검사할 수 있습니다.

## 알아 두기
- Steam에서 게임 언어는 **영어**여야 합니다. 영어 파일을 재료로 한글 파일을 만듭니다.
- 설치에는 디스크 공간이 약 180MB 필요합니다.
- 게임을 켜기 전에 나오는 작은 실행기와 맵 편집기, 음성, 제작진 이름은 영어로 남습니다.
- 게임이 업데이트되어 안이 달라지면 패치는 손대지 않고 물러나 영어로 나옵니다.

## 직접 만들기
Python 3(NumPy, Pillow, OpenCV)과 32비트 gcc(w64devkit)가 필요합니다. 쓰는 사람에게는 필요 없습니다.

```
sh build.sh 1.0
python tools/make_fonts.py
python tools/make_images.py
python tools/build_text.py
python tools/make_pack.py 1.0
```

번역은 `text/ko`와 `text/ko_maps`에 있습니다.

## 저작권과 출처
Ubisoft와 관계없는 비공식 패치이며, 게임이 있어야 쓸 수 있습니다. 게임의 권리는 Ubisoft에 있습니다. 글꼴은 Noto Serif KR과 Noto Sans KR(SIL Open Font License)입니다. 용어는 한국어 정발판과 나무위키의 표기를 참고했습니다.
