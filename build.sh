#!/bin/sh
# w64devkit(x86)의 gcc가 PATH에 있어야 한다. 쓰는 법: build.sh 1.0
set -e; cd "$(dirname "$0")"; mkdir -p build
echo "#define VER \"${1:-0}\"" > build/ver.h; windres -include build/ver.h src/version.rc build/version.o 2>/dev/null || { cat build/ver.h src/version.rc > build/v.rc; windres build/v.rc build/version.o; }
gcc $FLAGS -O2 -Wall -Wno-unused-function -Wno-missing-braces -Wno-misleading-indentation -shared -s -static-libgcc -o build/version.dll src/version.c src/version.def build/version.o -Wl,--enable-stdcall-fixup,--dynamicbase,--nxcompat,--no-insert-timestamp
