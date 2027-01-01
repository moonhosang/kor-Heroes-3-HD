#!/bin/sh
# 저장소와 설치된 게임만으로 패치를 처음부터 만든다. 쓰는 법: sh rebuild.sh 1.0
# 필요한 것: 원본 게임(영어), Python 3(numpy, Pillow, opencv-python-headless), w64devkit(x86)의 gcc, Noto Serif KR와 Noto Sans KR
set -e; cd "$(dirname "$0")"; export PYTHONUTF8=1; V=${1:?버전}
mkdir -p work/orig work/en work/en_maps build/KO/fonts_x2 build/KO/fonts_x3
python - <<'P'
import sys; sys.path.insert(0,'tools'); import lod,maps
for e in lod.read(maps.G+r'\LOC\EN\H3BITMAP.LOD')[1]:
    if lod.name(e)[-4:] in('.TXT','.FNT'): open('work/orig/'+lod.name(e),'wb').write(lod.data(e))
import shutil
for x in 'x2','x3': shutil.copy(maps.G+rf'\LOC\EN\fonts_{x}\fontList.txt',f'build/KO/fonts_{x}')
P
python tools/units.py extract; python tools/maps.py extract; python tools/units.py check
sh build.sh "$V"
python tools/make_fonts.py build/KO
python tools/make_images.py 2 3
python tools/build_text.py
python tools/make_pack.py "$V"
