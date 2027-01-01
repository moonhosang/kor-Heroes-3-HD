// 히어로즈 3 HD 한글패치. 게임 폴더에 새로 놓이는 version.dll이다.
// 게임 파일은 고치지 않는다. 게임이 켜진 뒤 메모리에서 글자를 재고 그리는 함수 7개를 한글을 아는 것으로 바꾸고,
// data/LOC/EN 을 열 때 data/LOC/KO 에 같은 이름의 파일이 있으면 그것을 대신 연다.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <string.h>
#include <stdio.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define THIS __attribute__((thiscall))

// ---- 진짜 version.dll 로 넘기기 ----
static HMODULE real; static FARPROC fn[17];
static const char *names[17] = {"GetFileVersionInfoA","GetFileVersionInfoByHandle","GetFileVersionInfoExA","GetFileVersionInfoExW","GetFileVersionInfoSizeA","GetFileVersionInfoSizeExA","GetFileVersionInfoSizeExW","GetFileVersionInfoSizeW","GetFileVersionInfoW","VerFindFileA","VerFindFileW","VerInstallFileA","VerInstallFileW","VerLanguageNameA","VerLanguageNameW","VerQueryValueA","VerQueryValueW"};
FARPROC __cdecl resolve(int i)
{
    if (!real) { wchar_t p[MAX_PATH]; UINT n = GetSystemDirectoryW(p, MAX_PATH - 14); lstrcpyW(p + n, L"\\version.dll"); real = LoadLibraryW(p); }
    if (!fn[i]) fn[i] = GetProcAddress(real, names[i]);
    return fn[i];
}
#define FWD(i, n) __asm__(".globl _fwd_" #n "\n_fwd_" #n ":\n pushl $" #i "\n call _resolve\n addl $4,%esp\n jmp *%eax\n");
FWD(0,GetFileVersionInfoA) FWD(1,GetFileVersionInfoByHandle) FWD(2,GetFileVersionInfoExA) FWD(3,GetFileVersionInfoExW) FWD(4,GetFileVersionInfoSizeA) FWD(5,GetFileVersionInfoSizeExA) FWD(6,GetFileVersionInfoSizeExW) FWD(7,GetFileVersionInfoSizeW) FWD(8,GetFileVersionInfoW) FWD(9,VerFindFileA) FWD(10,VerFindFileW) FWD(11,VerInstallFileA) FWD(12,VerInstallFileW) FWD(13,VerLanguageNameA) FWD(14,VerLanguageNameW) FWD(15,VerQueryValueA) FWD(16,VerQueryValueW)

// ---- 기록 ----
static wchar_t root[MAX_PATH]; static u8 *base; static int ready, logged;
static void note(const char *f, ...)
{
    wchar_t p[MAX_PATH]; char s[512]; va_list a; DWORD w; va_start(a, f); wvsprintfA(s, f, a); va_end(a); lstrcatA(s, "\r\n");
    if (GetEnvironmentVariableW(L"LOCALAPPDATA", p, MAX_PATH - 40) == 0) return; lstrcatW(p, L"\\Heroes3HDKorean"); CreateDirectoryW(p, 0); lstrcatW(p, L"\\last.log");
    HANDLE h = CreateFileW(p, GENERIC_WRITE, FILE_SHARE_READ, 0, logged ? OPEN_ALWAYS : CREATE_ALWAYS, 0, 0); logged = 1; if (h == INVALID_HANDLE_VALUE) return;
    SetFilePointer(h, 0, 0, FILE_END); WriteFile(h, s, lstrlenA(s), &w, 0); CloseHandle(h);
}

// ---- 게임의 글꼴 ----
typedef struct { int left, width, right; } Abc;
typedef struct { int code, uni, left, top, adv, w, h, x, y, cw, ch; u8 rot, valid, z[2]; } Hd; // 0x30 - 표의 +8부터
typedef struct { void *tex; int pad; Hd g[256]; } HdTable;
typedef struct
{
    void *vt; char name[12]; u8 a[12]; u8 head[32]; // head[5]: 높이(+0x21), head[6]: 첫 줄 내림(+0x22)
    Abc abc[256]; u32 off[256]; u8 pal[0x200]; u8 b[0x1c]; u8 *bits; HdTable *hd; void *tex2; u8 verd, c[3];
} Font;
_Static_assert(sizeof(Hd) == 0x30, "Hd"); _Static_assert(__builtin_offsetof(Font, abc) == 0x3c, "abc"); _Static_assert(__builtin_offsetof(Font, off) == 0xc3c, "off");
_Static_assert(__builtin_offsetof(Font, bits) == 0x1258, "bits"); _Static_assert(__builtin_offsetof(Font, hd) == 0x125c, "hd"); _Static_assert(__builtin_offsetof(Font, verd) == 0x1264, "verd");
typedef void (THIS *DrawChar)(Font *, int c, void *surf, int x, int y, int color);
static DrawChar drawChar;

#pragma pack(push, 1)
typedef struct { u16 x, y, w, h; short top; } Glyph;
typedef struct { char name[16]; u32 sdw, high; Glyph g[2350]; } Ko;
#pragma pack(pop)
static Ko *ko; static u8 *kosd; static int kon;

static void *slurp(const wchar_t *rel, DWORD *len)
{
    wchar_t p[MAX_PATH * 2]; lstrcpyW(p, root); lstrcatW(p, rel); HANDLE h = CreateFileW(p, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, 0, 0); if (h == INVALID_HANDLE_VALUE) return 0;
    DWORD n = GetFileSize(h, 0), r = 0; u8 *b = HeapAlloc(GetProcessHeap(), 0, n + 1); if (b) ReadFile(h, b, n, &r, 0); CloseHandle(h); if (r != n) return 0; b[n] = 0; *len = n; return b;
}
static void loadKo(void)
{
    static int done; DWORD n = 0; if (done) return; done = 1;
    u8 *b = slurp(*(u32 *)(base + 0x26d278) == 2 ? L"data\\LOC\\KO\\fonts_x2\\ko.bin" : L"data\\LOC\\KO\\fonts_x3\\ko.bin", &n);
    if (!b || n < 8 || memcmp(b, "H3KO", 4) || n < 8 + *(u32 *)(b + 4) * sizeof(Ko)) { note("ko.bin 을 읽지 못함 (%d)", n); return; }
    kon = *(u32 *)(b + 4); ko = (Ko *)(b + 8); kosd = slurp(L"data\\LOC\\KO\\fonts_x2\\ko_sd.bin", &n); note("glyph table: %d fonts, scale %d", kon, *(u32 *)(base + 0x26d278));
}
static Ko *koOf(Font *f, u8 **sd)
{
    static Font *lastF; static Ko *lastK; static u8 *lastS; loadKo();
    if (f != lastF || !lastK) { lastF = f; lastK = 0; u8 *s = kosd; for (int i = 0; i < kon; i++) { if (!lstrcmpiA(ko[i].name, f->name) || !_strnicmp(ko[i].name, f->name, 12)) { lastK = ko + i; lastS = s; break; } if (s) s += 2350 * ko[i].sdw * ko[i].high; } }
    if (sd) *sd = lastS; return lastK;
}

// 한 글자를 읽는다. 한글이면 2바이트
static inline int pair(const u8 *s) { return s[0] >= 0xb0 && s[0] <= 0xc8 && s[1] >= 0xa1 && s[1] != 0xff; }
static inline int step(const u8 *s) { return pair(s) ? 2 : 1; }
static int wide(Font *f, const u8 *s)
{
    if (*s == '{' || *s == '}') return 0;
    if (pair(s)) { Ko *k = koOf(f, 0); return k ? k->sdw : 0; }
    Abc *a = f->abc + *s; return a->left + a->width + a->right;
}
static void put(Font *f, const u8 *s, void *surf, int x, int y, int color)
{
    if (!pair(s)) { drawChar(f, *s, surf, x, y, color); return; }
    u8 *sd; Ko *k = koOf(f, &sd); if (!k || !f->hd) return; int i = (s[0] - 0xb0) * 94 + s[1] - 0xa1; Glyph *g = k->g + i;
    // 게임의 그리기 함수를 그대로 쓰되, 한 글자만 든 가짜 글꼴을 건넨다. 색과 그림자는 게임이 정한 대로 나온다
    static Font t; static HdTable h; memcpy(&t, f, sizeof t); h.tex = f->hd->tex; h.pad = f->hd->pad;
    Hd *d = h.g + 128; memset(d, 0, sizeof *d); d->code = 128; d->uni = 128; d->top = g->top; d->adv = g->w; d->w = g->w; d->h = g->h; d->x = g->x; d->y = g->y; d->cw = g->w + 2 * h.pad; d->ch = g->h + 2 * h.pad; d->valid = 1;
    t.hd = &h; t.abc[128].left = 0; t.abc[128].width = k->sdw; t.abc[128].right = 0; t.off[128] = 0;
    static u8 blank[40 * 48]; t.bits = sd ? sd + i * k->sdw * k->high : blank;
    drawChar(&t, 128, surf, x, y, color);
}

// ---- 조사 ----
// "%s을(를)"처럼 앞말을 미리 알 수 없는 곳은 번역문에 을(를) 꼴로 적어 두고, 그리거나 잴 때 앞 글자의 받침을 보고 하나로 고른다
static int tail(const u8 *s, int i) // s[i) 바로 앞 글자의 받침: 0 없음, 8 ㄹ, 그 밖은 있음, -1 모름
{
    while (i > 0 && (strchr("{}\"')] ", s[i - 1]))) i--;
    if (i >= 2 && s[i - 1] >= 0xa1 && s[i - 2] >= 0xb0 && s[i - 2] <= 0xc8) { wchar_t w = 0; if (MultiByteToWideChar(949, 0, (char *)s + i - 2, 2, &w, 1) == 1 && w >= 0xac00 && w < 0xd7a4) return (w - 0xac00) % 28; return -1; }
    if (i < 1) return -1; int c = s[i - 1];
    if (c >= '0' && c <= '9') { static const u8 t[10] = {21, 8, 0, 16, 0, 0, 1, 8, 8, 0}; return t[c - '0']; }
    c |= 32; if (c == 'l') return 8; if (c == 'm' || c == 'n') return 4; return c >= 'a' && c <= 'z' ? 0 : -1;
}
// 우리말은 영어와 어순이 달라, 게임이 이어 붙이는 글은 서식에 \1앞\2뒤\3 꼴로 적어 두고(joins 표) 여기서 뒤앞 순서로 편다
static const u8 *order(const u8 *s)
{
    static u8 pool[4][16384]; static int turn; if (!s || !strchr((char *)s, 1) || strlen((char *)s) >= sizeof pool[0]) return s;
    u8 *o = pool[turn++ & 3]; int n = 0;
    while (*s)
    {
        const u8 *m = *s == 1 ? (u8 *)strchr((char *)s, 2) : 0, *e = m ? (u8 *)strchr((char *)m, 3) : 0; if (!e) { if (*s > 3) o[n++] = *s; s++; continue; }
        memcpy(o + n, m + 1, e - m - 1); n += e - m - 1; memcpy(o + n, s + 1, m - s - 1); n += m - s - 1; s = e + 1;
    }
    o[n] = 0; return o;
}
static const u8 *josa(const u8 *s)
{
    s = order(s);
    static const struct { const char *in, *with, *without; int ro; } J[] = {
        {"\xc0\xba(\xb4\xc2)", "\xc0\xba", "\xb4\xc2", 0}, {"\xc0\xcc(\xb0\xa1)", "\xc0\xcc", "\xb0\xa1", 0}, {"\xc0\xbb(\xb8\xa6)", "\xc0\xbb", "\xb8\xa6", 0},
        {"\xb0\xfa(\xbf\xcd)", "\xb0\xfa", "\xbf\xcd", 0}, {"\xc0\xcc(\xb6\xf3)", "\xc0\xcc\xb6\xf3", "\xb6\xf3", 0}, {"\xbe\xc6(\xbe\xdf)", "\xbe\xc6", "\xbe\xdf", 0}, {"(\xc0\xb8)\xb7\xce", "\xc0\xb8\xb7\xce", "\xb7\xce", 1}};
    static u8 pool[4][16384]; static int turn; if (!s || !strchr((char *)s, '(') || strlen((char *)s) >= sizeof pool[0]) return s;
    u8 *o = 0; int n = 0, i = 0;
    while (s[i])
    {
        int k = -1; if (s[i] == '(' || (pair(s + i) && s[i + 2] == '(')) for (unsigned j = 0; j < sizeof J / sizeof *J; j++) if (!strncmp((char *)s + i, J[j].in, strlen(J[j].in))) k = j;
        int t = k < 0 ? -1 : tail(s, i);
        if (t >= 0)
        {
            if (!o) { o = pool[turn++ & 3]; memcpy(o, s, i); n = i; }
            const char *w = (J[k].ro ? t && t != 8 : t) ? J[k].with : J[k].without; int l = strlen(w); memcpy(o + n, w, l); n += l; i += strlen(J[k].in); continue;
        }
        int l = step(s + i); if (o) memcpy(o + n, s + i, l), n += l; i += l;
    }
    if (!o) return s; o[n] = 0; return o;
}

// 한 줄이 끝나는 자리를 찾는다. from부터 읽어 그릴 끝(to)과 다음 줄의 시작(next), 폭을 준다. loose이면 낱말 중간에서도 끊는다
typedef struct { int to, next, width; } Cut;
static Cut cut(Font *f, const u8 *s, int from, int max, int loose)
{
    Cut c; int i = from, w = 0, sp = -1, spw = 0;
    while (s[i] && s[i] != '\n')
    {
        int a = wide(f, s + i); if (s[i] == ' ') { sp = i; spw = w; }
        if (w + a > max && s[i] != ' ' && i > from)
        {
            if (sp > from && !loose) { c.to = sp; c.next = sp + 1; c.width = spw; return c; }
            c.to = i; c.next = i; c.width = w; return c;
        }
        w += a; i += step(s + i);
    }
    c.to = i; c.next = s[i] ? i + 1 : i; c.width = w; while (c.to > from && s[c.to - 1] == ' ' && c.width > max) { c.to--; c.width -= wide(f, (const u8 *)" "); } return c;
}

static int THIS lineCount(Font *f, const u8 *s, int max) { s = josa(s); int n = 0, i = 0, len = strlen((char *)s); while (i < len) { i = cut(f, s, i, max, 0).next; n++; } return n; }
static int THIS lineWidth(Font *f, const u8 *s) { s = josa(s); int w = 0; for (; *s; s += step(s)) if (*s != '\n') w += wide(f, s); return w; }
static int THIS longest(Font *f, const u8 *s) { s = josa(s); int w = 0, m = 0; for (; *s; s += step(s)) { if (*s == '\n') w = 0; else w += wide(f, s); if (w > m) m = w; } return m; }
static int THIS wordWidth(Font *f, const u8 *s) { s = josa(s); int w = 0, m = 0; for (; *s; s += step(s)) { if (*s == '\n' || *s == ' ') w = 0; else w += wide(f, s); if (w > m) m = w; } return m; }
static int THIS wrapWidth(Font *f, const u8 *s, int max) { s = josa(s); int m = 0, i = 0, len = strlen((char *)s); while (i < len) { Cut c = cut(f, s, i, max, 0); if (c.width > m) m = c.width; i = c.next; } return m; }

static int plain(int color) { return color & 0x100 ? color & ~0x100 : color + 9; }
// { }로 감싼 곳은 강조색(다음 번호)으로 그린다. 강조는 줄이 바뀌어도 이어져야 하므로 호출한 쪽이 상태를 들고 있다
static void line(Font *f, const u8 *s, int from, int to, void *surf, int x, int y, int color, int right, int cursor, int *strong)
{
    int c = plain(color), i; if (from < to && !pair(s + from) && f->abc[s[from]].left < 0) x -= f->abc[s[from]].left;
    for (i = from; i < to; i += step(s + i))
    {
        if (s[i] == '{') { *strong = 1; continue; } if (s[i] == '}') { *strong = 0; continue; }
        int a = wide(f, s + i); if (x + a > right) break;
        int q = c + *strong; put(f, s + i, surf, x, y, q); if (cursor == i) drawChar(f, '_', surf, x, y, c); x += a;
    }
    if (cursor == i && i == to) drawChar(f, '_', surf, x, y, c + *strong);
}
#ifdef AUDIT // 배포하지 않는 검사용: 그린 글마다 한 번씩 칸 크기와 필요한 높이를 적는다
static void audit(Font *f, const u8 *s, int w, int h)
{
    static u32 seen[65536]; u32 k = 2166136261u ^ w; for (const u8 *p = s; *p; p++) k = (k ^ *p) * 16777619; k |= 1; u32 i = k >> 16; while (seen[i] && seen[i] != k) i = (i + 1) & 65535; if (seen[i]) return; seen[i] = k;
    static HANDLE out; if (!out) { wchar_t p[MAX_PATH]; ExpandEnvironmentStringsW(L"%LOCALAPPDATA%\\Heroes3HDKorean\\drawn.tsv", p, MAX_PATH); out = CreateFileW(p, FILE_APPEND_DATA, FILE_SHARE_READ, 0, OPEN_ALWAYS, 0, 0); }
    char b[4096]; int n = wsprintfA(b, "%d\t%d\t%d\t%d\t", w, h, lineCount(f, s, w) * f->head[5], longest(f, s)); for (; *s && n < 4090; s++) { if (*s == '\n') b[n++] = '\\', b[n++] = 'n'; else b[n++] = *s; } b[n++] = '\n'; DWORD d; WriteFile(out, b, n, &d, 0);
}
#endif
static void THIS drawText(Font *f, const u8 *s, void *surf, int x, int y, int w, int h, int color, int align, int cursor)
{
    if (!s) return; if (cursor == -1) s = josa(s); int len = strlen((char *)s), high = f->head[5], top = 0, i = 0, strong = 0;
#ifdef AUDIT
    if (cursor == -1 && len) audit(f, s, w, h);
#endif
    if (!len) { if (cursor != -1) drawChar(f, '_', surf, x, y, plain(color)); return; }
    if (align & 4) { align &= ~4; int all = lineCount(f, s, w) * high; if (all < h) top = (h - all) / 2; else if (h < 2 * high) top = (h - high) / 2; }
    if (align & 8) { align &= ~8; int all = lineCount(f, s, w) * high; if (all < h) top = h - all; }
    while (i < len)
    {
        if (top + high > h && top != 0) break;
        Cut c = cut(f, s, i, w, top + 2 * high > h); int dx = align == 1 ? (w - c.width) / 2 : align == 2 ? w - c.width : 0; int yy = y + top + (signed char)f->head[6];
        if (yy >= y && yy + high <= y + h) line(f, s, i, c.to, surf, x + dx, yy, color, x + w, cursor, &strong);
        top += high; i = c.next;
    }
}

// ---- 바꿔 끼우기 ----
// 코드에 박힌 서식과 영어. at은 push 명령에서 그 글의 주소가 적힌 자리다. was가 그대로일 때만 now로 돌린다
#define SWAP(a, b) "\1" a "\2" b " \3"
static const struct { u32 at; const char *was, *now; } joins[] = {
    // "고용 창병" → "창병 고용"
    {0x128f36, "%s %s", SWAP("%s", "%s")}, {0x1294cc, "%s %s", SWAP("%s", "%s")}, {0x19c508, "%s %s", SWAP("%s", "%s")},
    // "5 목재", "5 창병", "5 마나" → "목재 5", "창병 5", "마나 5"
    {0xb67cb, "%d %s", SWAP("%d", "%s")}, {0xb646a, "%d %s", SWAP("%d", "%s")}, {0xf5933, "%d %s", SWAP("%d", "%s")}, {0xf595e, "+%d %s", SWAP("+%d", "%s")},
    {0xf59a5, "%d %s", SWAP("%d", "%s")}, {0xf5b18, "%d %s", SWAP("%d", "%s")}, {0x126eca, "%d %s", SWAP("%d", "%s")}, {0x126edc, "%d %s", SWAP("%d", "%s")},
    {0x126eea, "%d %s", SWAP("%d", "%s")}, {0x126f29, "%dk %s", SWAP("%dk", "%s")}, {0x13d9a4, "%d %s", SWAP("%d", "%s")},
    {0x1a476, "%i %s", SWAP("%i", "%s")}, {0x1a5d7, "%i %s", SWAP("%i", "%s")}, {0x1a662, "%i %s", SWAP("%i", "%s")},
    // 새 날과 새 주를 알리는 "일 3", "주 2" → "3일", "2주차"
    {0x5730b, "%s %d", "\1%s\2%d\3\xc2\xf7"}, {0x57387, "%s %d", "\1%s\2%d\3"},
    // "수비대 소수의 창병" → "수비대: 소수의 창병"
    {0xd726, "(%s %s %s)", "(%s: %s %s)"}, {0xfa2c, " - %s %s %s", " - %s: %s %s"}, {0x186ab, "\n\n%s %s %s", "\n\n%s: %s %s"},
    // 글자 수를 따로 넘기므로 길이를 맞춘다
    {0x1a617, "\n\nIncome:\n", "\n\n\xbc\xf6\xc0\xd4:  \n"}};
static void joinAll(void)
{
    int done = 0; for (unsigned i = 0; i < sizeof joins / sizeof *joins; i++)
    {
        u8 *at = base + joins[i].at - 1; const char *now = *(const char **)(at + 1); DWORD o; if (*at != 0x68 || (u8 *)now < base + 0x1fc000 || (u8 *)now > base + 0x3e0000 || strcmp(now, joins[i].was)) continue;
        VirtualProtect(at, 5, PAGE_EXECUTE_READWRITE, &o); *(const char **)(at + 1) = joins[i].now; VirtualProtect(at, 5, o, &o); FlushInstructionCache(GetCurrentProcess(), at, 5); done++;
    }
    note("phrases %d/%d", done, (int)(sizeof joins / sizeof *joins));
}
static void jump(void *at, void *to) { DWORD o; VirtualProtect(at, 5, PAGE_EXECUTE_READWRITE, &o); *(u8 *)at = 0xe9; *(int *)((u8 *)at + 1) = (u8 *)to - (u8 *)at - 5; VirtualProtect(at, 5, o, &o); FlushInstructionCache(GetCurrentProcess(), at, 5); }
static const struct { u32 at; u8 sig[12]; void *to; } spots[] = {
    {0xc0660, {0x55,0x8b,0xec,0x83,0xec,0x0c,0x53,0x56,0x57,0x8b,0xf9,0x8b}, 0},
    {0xc08f0, {0x55,0x8b,0xec,0x83,0xec,0x20,0x53,0x8b,0x5d,0x08,0x56,0x57}, drawText},
    {0xc0be0, {0x55,0x8b,0xec,0x83,0xec,0x0c,0x53,0x8b,0x5d,0x08,0x56,0x8b}, lineCount},
    {0xc0cd0, {0x55,0x8b,0xec,0x51,0x53,0x56,0x57,0x8b,0x7d,0x08,0x8b,0xdf}, lineWidth},
    {0xc0d40, {0x55,0x8b,0xec,0x83,0xec,0x08,0x53,0x57,0x8b,0x7d,0x08,0x89}, longest},
    {0xc0de0, {0x55,0x8b,0xec,0x8b,0x55,0x08,0x53,0x57,0x33,0xff,0x80,0x3a}, wordWidth},
    {0xc0e50, {0x55,0x8b,0xec,0x83,0xec,0x0c,0x53,0x8b,0x5d,0x08,0x57,0x8b}, wrapWidth}};
// 게임은 글자판만 "nearest"로 읽어, 화면에 맞춰 줄일 때 획의 점이 빠진다. 바로 뒤에서 쓰는 "linear"로 바꿔 매끄럽게 한다
static void smooth(void)
{
    u8 *at = base + 0x8a04a; DWORD o; if (*at != 0x68 || strcmp(*(char **)(at + 1), "nearest") || strcmp((char *)base + 0x210474, "linear")) { note("filter: unknown shape"); return; }
    VirtualProtect(at, 5, PAGE_EXECUTE_READWRITE, &o); *(u8 **)(at + 1) = base + 0x210474; VirtualProtect(at, 5, o, &o); FlushInstructionCache(GetCurrentProcess(), at, 5);
}
// 게임의 글자 셰이더는 그림자를 섞을 때 비율이 1을 넘어(rgbaTex.a*2.0) 반투명 가장자리가 굳고 계단처럼 보인다.
// 같은 자리에 더 짧은 셰이더를 덮어써 글자를 그림자 위에 바르게 얹는다. 쓰는 uniform은 원본과 같다
static const char FONT_FS[] =
"precision mediump float;\nvarying vec2 v_texCoord;\nvarying vec4 v_color;\nuniform sampler2D texSampler;\nuniform vec4 fontColor;\n"
"uniform float enable_shadow;\nuniform float enable_outline;\nuniform vec2 texSize;\nuniform vec2 screenSize;\n"
"float at(vec2 o) { return texture2D(texSampler, v_texCoord + o / texSize).a; }\n"
"void main()\n{\n"
"  float k = clamp(1.0 - (screenSize.y - 600.0) / 600.0, 0.0, 1.0);\n"
"  float a = clamp((at(vec2(0.0, 0.0)) - 0.15 * k) / (1.0 - 0.84 * k - 0.15 * k), 0.0, 1.0);\n"
"  float s = 0.0;\n"
"  if (enable_shadow == 1.0) s = max(at(vec2(-1.0, -1.0)), at(vec2(-2.0, -2.0)));\n"
"  if (enable_outline == 1.0) s = clamp(0.5 * (at(vec2(-1.0, 1.0)) + at(vec2(0.0, 1.0)) + at(vec2(1.0, 1.0)) + at(vec2(-1.0, 0.0))"
" + at(vec2(1.0, 0.0)) + at(vec2(-1.0, -1.0)) + at(vec2(0.0, -1.0)) + at(vec2(1.0, -1.0))), 0.0, 1.0);\n"
"  float o = a + s * (1.0 - a);\n"
"  vec4 c = v_color * fontColor;\n"
"  gl_FragColor = vec4(c.bgr * (a / max(o, 0.001)), o * c.a);\n}\n";
static void shade(void)
{
    char *at = (char *)base + 0x3d3fa8; DWORD o; if (strncmp(at, "//used for SDF", 14) || strlen(at) != 2817 || sizeof FONT_FS > 2817) { note("font shader: unknown shape"); return; }
    VirtualProtect(at, 2818, PAGE_READWRITE, &o); memcpy(at, FONT_FS, sizeof FONT_FS); VirtualProtect(at, 2818, o, &o); note("font shader replaced");
}
// 게임 코드가 준비되면(모두 아는 모양일 때만) 한 번 바꾼다. 게임이 업데이트되어 모양이 다르면 손대지 않고 영어로 둔다
static int arm(void)
{
    if (ready) return ready > 0; for (unsigned i = 0; i < sizeof spots / sizeof *spots; i++) if (memcmp(base + spots[i].at, spots[i].sig, 12)) return 0;
    ready = 1; drawChar = (DrawChar)(base + 0xc0660); for (unsigned i = 1; i < sizeof spots / sizeof *spots; i++) jump(base + spots[i].at, spots[i].to); joinAll(); smooth(); shade(); note("text engine ready"); return 1;
}

typedef HANDLE (WINAPI *OpenW)(LPCWSTR, DWORD, DWORD, LPSECURITY_ATTRIBUTES, DWORD, DWORD, HANDLE); static OpenW openW;
// 경로에서 LOC/EN 이나 maps/EN 을 찾아 KO 로 바꾼 것이 있으면 그것을 연다
static int swap(const wchar_t *p, wchar_t *q)
{
    int n = lstrlenW(p); if (n < 8 || n >= MAX_PATH * 2) return 0;
    for (int i = n - 4; i >= 4; i--)
        if ((p[i] == '/' || p[i] == '\\') && (p[i + 1] | 32) == 'e' && (p[i + 2] | 32) == 'n' && (p[i + 3] == '/' || p[i + 3] == '\\') && (!_wcsnicmp(p + i - 3, L"LOC", 3) || !_wcsnicmp(p + i - 4, L"maps", 4)))
        { lstrcpyW(q, p); q[i + 1] = 'K'; q[i + 2] = 'O'; return GetFileAttributesW(q) != INVALID_FILE_ATTRIBUTES; }
    return 0;
}
static HANDLE WINAPI myOpenW(LPCWSTR p, DWORD a, DWORD s, LPSECURITY_ATTRIBUTES sa, DWORD d, DWORD fl, HANDLE t)
{
    wchar_t q[MAX_PATH * 2]; if (p && !(a & GENERIC_WRITE) && d == OPEN_EXISTING && swap(p, q) && arm()) p = q;
    return openW(p, a, s, sa, d, fl, t);
}
static void hookOpen(void)
{
    u8 *at = (u8 *)GetProcAddress(GetModuleHandleA("kernelbase.dll"), "CreateFileW"); static const u8 sig[5] = {0x8b, 0xff, 0x55, 0x8b, 0xec};
    if (!at || memcmp(at, sig, 5)) { note("CreateFileW: unknown shape %x %x %x", at ? at[0] : 0, at ? at[1] : 0, at ? at[2] : 0); return; }
    u8 *t = VirtualAlloc(0, 32, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE); memcpy(t, at, 5); t[5] = 0xe9; *(int *)(t + 6) = (at + 5) - (t + 10); openW = (OpenW)t; jump(at, myOpenW);
}

BOOL WINAPI DllMain(HINSTANCE h, DWORD why, LPVOID r)
{
    if (why != DLL_PROCESS_ATTACH) return TRUE; DisableThreadLibraryCalls(h);
    int n = GetModuleFileNameW(0, root, MAX_PATH); wchar_t *e = root + n; while (e > root && e[-1] != '\\') e--;
    int game = !lstrcmpiW(e, L"HOMM3 2.0.exe"); *e = 0; if (!game) return TRUE; // 실행기와 맵 편집기에서는 아무 일도 하지 않는다
    base = (u8 *)GetModuleHandleW(0); note("Heroes 3 HD Korean"); hookOpen(); return TRUE;
}
