// 히어로즈 3 HD 한글패치 설치기. 윈도우 8에 들어 있는 것(.NET 4.5, C# 5)만 쓴다
// 원본 파일은 고치지 않는다. 게임 폴더에 version.dll, data\LOC\KO, data\maps\KO를 더할 뿐이고, 제거하면 그대로 없어진다
// 설치는 늘 "이 버전의 상태로 맞추기"다. 무엇이 깔려 있든 같은 길을 지나므로 올리기, 내리기, 다시 설치가 모두 된다
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

namespace H3Ko
{
    public class Oops : Exception { public Oops(string s) : base(s) { } }

    // ---- 꾸러미: 원본에서 베낄 곳과 새로 넣을 것을 적은 작업 목록 ----
    class Item { public string Path; public long Size; public string Hash; }
    class Pack : IDisposable
    {
        public string Version; public List<Item> Src = new List<Item>(), Files = new List<Item>(); readonly BinaryReader r;
        public Pack(string file)
        {
            r = new BinaryReader(new BufferedStream(new GZipStream(File.OpenRead(file), CompressionMode.Decompress), 1 << 16), Encoding.UTF8);
            if (Encoding.ASCII.GetString(r.ReadBytes(5)) != "H3KO\u0001") throw new Oops("패치 꾸러미를 읽을 수 없습니다. 다시 내려받으십시오.");
            Version = r.ReadString(); Read(Src); Read(Files);
        }
        void Read(List<Item> l) { for (int n = r.ReadInt32(); n > 0; n--) l.Add(new Item { Path = r.ReadString(), Size = r.ReadInt32(), Hash = Util.Hex(r.ReadBytes(32)) }); }
        public void Dispose() { r.Close(); }

        public void Build(string game, string to, Action<double> step)
        {
            var s = new FileStream[Src.Count]; double all = Files.Sum(f => (double)f.Size), done = 0;
            try
            {
                foreach (var f in Files)
                {
                    string p = Util.Join(to, f.Path); Directory.CreateDirectory(Path.GetDirectoryName(p));
                    using (var h = SHA256.Create())
                    {
                        using (var o = new CryptoStream(new FileStream(p, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 16), h, CryptoStreamMode.Write)) One(o, game, s);
                        if (Util.Hex(h.Hash) != f.Hash) throw new Oops("조립한 파일이 기대와 다릅니다: " + f.Path);
                    }
                    done += f.Size; step(done / all);
                }
            }
            finally { foreach (var x in s) if (x != null) x.Dispose(); }
        }
        FileStream Open(string game, FileStream[] s, int i) { return s[i] ?? (s[i] = File.OpenRead(Util.Join(game, Src[i].Path))); }
        void One(Stream o, string game, FileStream[] s)
        {
            byte[] held = null, buf = new byte[1 << 16];
            for (; ; )
                switch (r.ReadByte())
                {
                    case 0: return;
                    case 1: // 원본에서 그대로
                        { var f = Open(game, s, r.ReadInt32()); f.Position = r.ReadInt32(); for (int n = r.ReadInt32(); n > 0; ) { int k = f.Read(buf, 0, Math.Min(n, buf.Length)); if (k <= 0) throw new EndOfStreamException(); o.Write(buf, 0, k); n -= k; } break; }
                    case 2: { var d = r.ReadBytes(r.ReadInt32()); o.Write(d, 0, d.Length); break; }
                    case 3: // 원본의 압축 덩이를 풀어 들고 있는다
                        {
                            var f = Open(game, s, r.ReadInt32()); f.Position = r.ReadInt32(); bool raw = r.ReadInt32() < 0; held = Fill(f, r.ReadInt32(), raw);
                            break;
                        }
                    case 4:
                        {
                            bool gz = r.ReadByte() != 0; var z = Lz.Pack(Block(held, r.ReadInt32()), gz); o.Write(z, 0, z.Length); break;
                        }
                    default: throw new Oops("패치 꾸러미가 손상되었습니다. 다시 내려받으십시오.");
                }
        }
        static byte[] Fill(Stream f, int size, bool raw) { var d = new byte[size]; using (var z = raw ? null : new DeflateStream(f, CompressionMode.Decompress, true)) for (int n = 0, k; n < size; n += k) if ((k = (raw ? f : z).Read(d, n, size - n)) <= 0) throw new EndOfStreamException(); return d; }
        byte[] Block(byte[] held, int size) // 1 들고 있는 것에서 베낌, 2 새 내용, 3 안에 든 압축 덩이
        {
            var d = new byte[size]; int at = 0;
            for (int op; (op = r.ReadByte()) != 0; )
            {
                byte[] x = held; int a = 0, n;
                if (op == 1) { a = r.ReadInt32(); n = r.ReadInt32(); }
                else if (op == 2) { x = r.ReadBytes(r.ReadInt32()); n = x.Length; }
                else { int from = r.ReadInt32(), was = r.ReadInt32(), now = r.ReadInt32(); x = Lz.Pack(Block(Fill(new MemoryStream(held, from, held.Length - from), was, false), now), true); n = x.Length; }
                Buffer.BlockCopy(x, a, d, at, n); at += n;
            }
            return d;
        }
    }

    // 어느 컴퓨터, 어느 .NET에서나 한 바이트까지 같은 결과를 내는 deflate(윈도우의 것은 판마다 결과가 다르다). 꾸러미를 만들 때도 이 코드를 쓴다
    public static class Lz
    {
        static readonly int[] LB = { 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258 }, LX = { 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0 };
        static readonly int[] DB = { 1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577 }, DX = { 0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13 };
        static readonly int[] C = new int[288], N = new int[288], D = new int[30], LC = new int[259], DC = new int[512];
        static int Rev(int v, int n) { int r = 0; for (; n > 0; n--, v >>= 1) r = r << 1 | v & 1; return r; }
        static Lz()
        {
            for (int i = 0; i < 288; i++) { N[i] = i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8; C[i] = Rev(i < 144 ? 48 + i : i < 256 ? 400 + i - 144 : i < 280 ? i - 256 : 192 + i - 280, N[i]); }
            for (int i = 0; i < 30; i++) D[i] = Rev(i, 5); for (int i = 0; i < 29; i++) for (int l = LB[i]; l < 259 && (i == 28 || l < LB[i + 1]); l++) LC[l] = i;
            for (int i = 0; i < 30; i++) for (int d = DB[i]; d < (i == 29 ? 32769 : DB[i + 1]); d++) DC[d <= 256 ? d - 1 : 256 + (d - 1 >> 7)] = i;
        }
        public static byte[] Pack(byte[] d, bool gz)
        {
            var o = new byte[d.Length + d.Length / 7 + 64]; int p = 0, held = 0, i = 0, n = d.Length; ulong bits = 0; foreach (byte x in gz ? new byte[] { 0x1f, 0x8b, 8, 0, 0, 0, 0, 0, 0, 11 } : new byte[] { 0x78, 0x9c }) o[p++] = x;
            var head = new int[1 << 15]; for (int k = 0; k < head.Length; k++) head[k] = -1; var prev = new int[32768];
            Action<int, int> put = delegate(int v, int c) { bits |= (ulong)(uint)v << held; held += c; while (held >= 8) { o[p++] = (byte)bits; bits >>= 8; held -= 8; } };
            put(3, 3);
            while (i < n)
            {
                int best = 0, from = 0;
                if (i + 4 <= n)
                {
                    int h = (int)((uint)(d[i] | d[i + 1] << 8 | d[i + 2] << 16 | d[i + 3] << 24) * 2654435761u >> 17), m = head[h], top = Math.Min(258, n - i);
                    for (int t = 24; m >= 0 && i - m <= 32768 && t > 0; t--) { if (d[m + best] == d[i + best]) { int l = 0; while (l < top && d[m + l] == d[i + l]) l++; if (l > best) { best = l; from = m; if (l == top) break; } } int q = prev[m & 32767]; if (q >= m) break; m = q; }
                }
                int go = best >= 4 ? best : 1;
                if (go == 1) put(C[d[i]], N[d[i]]);
                else { int a = LC[best], e = i - from, b = DC[e <= 256 ? e - 1 : 256 + (e - 1 >> 7)]; put(C[257 + a], N[257 + a]); put(best - LB[a], LX[a]); put(D[b], 5); put(e - DB[b], DX[b]); }
                for (int end = i + go; i < end; i++) if (i + 4 <= n) { int h = (int)((uint)(d[i] | d[i + 1] << 8 | d[i + 2] << 16 | d[i + 3] << 24) * 2654435761u >> 17); prev[i & 32767] = head[h]; head[h] = i; }
            }
            put(C[256], N[256]); if (held > 0) put(0, 8 - held);
            uint v1 = gz ? Util.Crc(d) : Adler(d); for (int k = 0; k < 4; k++) o[p++] = (byte)(v1 >> (gz ? k * 8 : 24 - k * 8)); if (gz) for (int k = 0; k < 4; k++) o[p++] = (byte)(n >> k * 8);
            Array.Resize(ref o, p); return o;
        }
        static uint Adler(byte[] d) { uint a = 1, b = 0; for (int i = 0; i < d.Length; ) { for (int e = Math.Min(i + 5552, d.Length); i < e; i++) { a += d[i]; b += a; } a %= 65521; b %= 65521; } return b << 16 | a; }
    }

    static class Util
    {
        public static string Hex(byte[] b) { return BitConverter.ToString(b).Replace("-", ""); }
        public static string Join(string a, string b) { return Path.Combine(a, b.Replace('/', '\\')); }
        public static string Sha(string p) { using (var h = SHA256.Create()) using (var f = new FileStream(p, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1 << 16)) return Hex(h.ComputeHash(f)); }
        static uint[] T;
        public static uint Crc(byte[] d)
        {
            if (T == null) { var t = new uint[256]; for (uint i = 0; i < 256; i++) { uint c = i; for (int k = 0; k < 8; k++) c = (c & 1) != 0 ? 0xEDB88320 ^ c >> 1 : c >> 1; t[i] = c; } T = t; }
            uint v = ~0u; foreach (byte x in d) v = T[(v ^ x) & 255] ^ v >> 8; return ~v;
        }
        // 백신이 처음 보는 파일을 잠시 붙잡는 일이 있어, 막히면 조금 기다렸다 다시 한다
        public static void Try(Action a) { for (int i = 0; ; i++) try { a(); return; } catch (Exception e) { if (!(e is IOException || e is UnauthorizedAccessException) || i >= 20) throw; Thread.Sleep(250); } }
        public static void Delete(string p) { if (File.Exists(p)) Try(delegate { File.SetAttributes(p, FileAttributes.Normal); File.Delete(p); }); }
    }

    // ---- 게임 폴더 ----
    class Game
    {
        public const string Exe = "HOMM3 2.0.exe", List = @"data\LOC\KO\installed.txt"; public readonly string Dir;
        public Game(string d) { Dir = d; }
        public static bool Is(string d) { try { return !string.IsNullOrEmpty(d) && File.Exists(Path.Combine(d, Exe)); } catch { return false; } }
        public static string Find()
        {
            var roots = new List<string>();
            foreach (var k in new[] { @"HKEY_CURRENT_USER\Software\Valve\Steam|SteamPath", @"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam|InstallPath", @"HKEY_LOCAL_MACHINE\SOFTWARE\Valve\Steam|InstallPath" }) { var p = k.Split('|'); var v = Registry.GetValue(p[0], p[1], null) as string; if (!string.IsNullOrEmpty(v)) roots.Add(v.Replace('/', '\\')); }
            roots.Add(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), "Steam"));
            foreach (var s in roots.ToArray())
                try { var f = Path.Combine(s, @"steamapps\libraryfolders.vdf"); if (File.Exists(f)) foreach (Match m in Regex.Matches(File.ReadAllText(f), "\"(?:path|\\d+)\"\\s+\"([^\"]*[\\\\/][^\"]*)\"")) roots.Add(m.Groups[1].Value.Replace(@"\\", @"\")); } catch { }
            foreach (var s in roots) { var d = Path.Combine(s, @"steamapps\common\Heroes of Might & Magic III - HD Edition"); if (Is(d)) return d; }
            return null;
        }
        // 설치 목록: 첫 줄 "H3KO 1", 둘째 줄 버전, 그다음 파일 경로. 이 꼴은 모든 버전이 함께 쓰므로 바꾸지 않는다
        string[] Lines() { var p = Path.Combine(Dir, List); if (!File.Exists(p)) return new string[0]; var l = File.ReadAllLines(p, Encoding.UTF8); return l.Length > 1 && l[0].StartsWith("H3KO ") ? l : new string[0]; }
        public string Installed { get { var l = Lines(); return l.Length > 1 ? l[1] : null; } }
        IEnumerable<string> Owned() { return Lines().Skip(2).Where(Ours); }
        static bool Ours(string p) { return !p.Contains("..") && (p == "version.dll" || p.StartsWith("data/LOC/KO/", StringComparison.OrdinalIgnoreCase) || p.StartsWith("data/maps/KO/", StringComparison.OrdinalIgnoreCase)); }
        void Save(string ver, IEnumerable<string> files) { var p = Path.Combine(Dir, List); Directory.CreateDirectory(Path.GetDirectoryName(p)); Util.Try(delegate { File.WriteAllLines(p, new[] { "H3KO 1", ver }.Concat(files), new UTF8Encoding(false)); }); }
        public bool Running()
        {
            foreach (var n in new[] { "HOMM3 2.0", "HOMM3Launcher" }) foreach (var p in Process.GetProcessesByName(n)) using (p) { string at = null; try { at = p.MainModule.FileName; } catch { } if (at == null || at.StartsWith(Dir.TrimEnd('\\') + "\\", StringComparison.OrdinalIgnoreCase)) return true; }
            return false;
        }
        public bool Writable() { try { var p = Path.Combine(Dir, "h3ko" + Guid.NewGuid().ToString("N") + ".tmp"); File.WriteAllText(p, ""); File.Delete(p); return true; } catch { return false; } }
        void Ready() { if (!Is(Dir)) throw new Oops("게임 폴더가 아닙니다: " + Dir); if (Running()) throw new Oops("게임이나 런처가 켜져 있습니다. 끄고 다시 눌러 주십시오."); }

        public void Install(Pack k, Action<string, double> say)
        {
            Ready(); say("게임 파일을 확인하고 있습니다", 0); int i = 0;
            foreach (var s in k.Src)
            {
                var p = Util.Join(Dir, s.Path);
                if (!File.Exists(p)) throw new Oops("게임의 영어 파일이 없습니다: " + s.Path + "\n\nSteam에서 게임 속성의 언어를 영어로 바꾸고 다시 설치해 주십시오.");
                if (new FileInfo(p).Length != s.Size || Util.Sha(p) != s.Hash) throw new Oops("게임 파일이 원본과 다릅니다: " + s.Path + "\n\nSteam의 게임 속성 > 설치된 파일 > 게임 파일 무결성 검사를 한 뒤 다시 설치해 주십시오.");
                say("게임 파일을 확인하고 있습니다", .2 * ++i / k.Src.Count);
            }
            long need = k.Files.Sum(f => f.Size) + (50 << 20); var root = Path.GetPathRoot(Path.GetFullPath(Dir)); if (!root.StartsWith(@"\\") && new DriveInfo(root).AvailableFreeSpace < need) throw new Oops("디스크 공간이 모자랍니다. " + (need >> 20) + "MB가 필요합니다.");
            // 1) 옆 폴더에 모두 만들고 해시를 확인한다. 여기서 멈추면 게임에는 아무 일도 없다
            var tmp = Path.Combine(Dir, "h3ko.new");
            try
            {
                Wipe(tmp); k.Build(Dir, tmp, x => say("한글 파일을 만들고 있습니다", .2 + .7 * x));
                // 2) 목록을 먼저 적는다(옛것과 새것 모두). 도중에 전원이 나가도 다음 설치나 제거가 남은 것을 안다
                var old = Owned().ToList(); var now = k.Files.Select(f => f.Path).ToList(); Ready(); Save(k.Version + "?", old.Union(now, StringComparer.OrdinalIgnoreCase));
                KeepOther(old); say("게임에 넣고 있습니다", .92);
                // 3) 다른 버전에만 있던 파일을 지우고, 새 파일을 옮긴다. 엔진(version.dll)은 마지막이다
                foreach (var p in old.Except(now, StringComparer.OrdinalIgnoreCase)) Util.Delete(Util.Join(Dir, p));
                foreach (var f in k.Files.OrderBy(f => f.Path == "version.dll")) { var to = Util.Join(Dir, f.Path); Directory.CreateDirectory(Path.GetDirectoryName(to)); Util.Delete(to); Util.Try(delegate { File.Move(Util.Join(tmp, f.Path), to); }); }
                var dll = k.Files.First(f => f.Path == "version.dll"); Util.Try(delegate { if (Util.Sha(Path.Combine(Dir, "version.dll")) != dll.Hash) throw new Oops("version.dll이 바뀌었습니다."); });
                Save(k.Version, now); say("마쳤습니다", 1);
            }
            catch (FileNotFoundException e) { if ((e.FileName ?? "").EndsWith("version.dll", StringComparison.OrdinalIgnoreCase)) throw new Oops("백신이 version.dll을 격리했습니다. 백신의 보호 기록에서 이 파일을 허용한 뒤 다시 설치해 주십시오."); throw; }
            finally { try { Wipe(tmp); } catch { } }
        }
        public void Remove(Action<string, double> say)
        {
            Ready(); say("한글패치를 지우고 있습니다", .2); var l = Owned().ToList(); foreach (var p in l) Util.Delete(Util.Join(Dir, p)); Util.Delete(Path.Combine(Dir, List));
            foreach (var d in new[] { @"data\LOC\KO", @"data\maps\KO" }) Prune(Path.Combine(Dir, d));
            var bak = Path.Combine(Dir, "version.dll.before-korean"); if (l.Count > 0 && File.Exists(bak) && !File.Exists(Path.Combine(Dir, "version.dll"))) Util.Try(delegate { File.Move(bak, Path.Combine(Dir, "version.dll")); });
            say("마쳤습니다", 1);
        }
        void KeepOther(List<string> old) // 다른 모드의 version.dll이 있으면 치워 두었다가 제거할 때 되돌린다
        {
            var p = Path.Combine(Dir, "version.dll"); if (old.Contains("version.dll") || !File.Exists(p) || FileVersionInfo.GetVersionInfo(p).ProductName == "Heroes 3 HD Korean") return;
            var bak = p + ".before-korean"; Util.Delete(bak); Util.Try(delegate { File.Move(p, bak); });
        }
        static void Prune(string d) { if (!Directory.Exists(d)) return; foreach (var s in Directory.GetDirectories(d)) Prune(s); if (!Directory.EnumerateFileSystemEntries(d).Any()) try { Directory.Delete(d); } catch (IOException) { } }
        static void Wipe(string d) { if (Directory.Exists(d)) Util.Try(delegate { Directory.Delete(d, true); }); }
    }

    // ---- 창 ----
    class Window : Form
    {
        readonly string home, ver; string game; bool busy; readonly Label where, state; readonly Button go, del, pick; readonly ProgressBar bar;
        static readonly Color Ink = Color.FromArgb(38, 30, 22), Paper = Color.FromArgb(247, 242, 232), Gold = Color.FromArgb(150, 108, 36);
        Font F(float s, FontStyle b = FontStyle.Regular) { return new Font("맑은 고딕", s, b); }
        public Window(string dir, string v)
        {
            home = dir; ver = v; Text = "히어로즈 3 HD 한글패치 " + v; Font = F(9.5f); AutoScaleDimensions = new SizeF(96, 96); AutoScaleMode = AutoScaleMode.Dpi; ClientSize = new Size(520, 300); BackColor = Paper; ForeColor = Ink; FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen;
            Controls.Add(new Label { Text = "히어로즈 오브 마이트 앤 매직 3 HD", Font = F(15, FontStyle.Bold), ForeColor = Gold, AutoSize = true, Location = new Point(22, 20) });
            Controls.Add(new Label { Text = "한글패치 " + v, Font = F(10.5f), AutoSize = true, Location = new Point(25, 54) });
            where = new Label { UseMnemonic = false, AutoEllipsis = true, Location = new Point(25, 92), Size = new Size(375, 40) }; pick = Btn("폴더 고르기", 405, 88, 92, 30); state = new Label { Location = new Point(25, 136), Size = new Size(472, 62) };
            bar = new ProgressBar { Location = new Point(28, 202), Size = new Size(466, 12), Maximum = 1000, Visible = false }; go = Btn("설치", 288, 236, 206, 42); go.Font = F(11, FontStyle.Bold); go.BackColor = Gold; go.ForeColor = Color.White; del = Btn("제거", 190, 236, 88, 42);
            Controls.AddRange(new Control[] { where, pick, state, bar, go, del }); AcceptButton = go; ActiveControl = go;
            pick.Click += delegate { using (var d = new FolderBrowserDialog { Description = "HOMM3 2.0.exe가 있는 게임 폴더를 고르십시오." }) if (d.ShowDialog(this) == DialogResult.OK) { if (Game.Is(d.SelectedPath)) { game = d.SelectedPath; Show2(); } else MessageBox.Show(this, "이 폴더에는 HOMM3 2.0.exe가 없습니다.", Text); } };
            go.Click += delegate { Work(false); }; del.Click += delegate { Work(true); }; FormClosing += delegate(object o, FormClosingEventArgs e) { if (busy) e.Cancel = true; };
            game = Game.Find(); Show2();
        }
        Button Btn(string t, int x, int y, int w, int h) { var b = new Button { Text = t, Location = new Point(x, y), Size = new Size(w, h), FlatStyle = FlatStyle.Flat, BackColor = Color.White }; b.FlatAppearance.BorderColor = Gold; return b; }
        static Version V(string s) { Version v; return Version.TryParse(s ?? "", out v) ? v : null; }
        void Show2()
        {
            pick.Enabled = !busy; if (game == null) { where.Text = "게임을 찾지 못했습니다. 게임 폴더를 골라 주십시오."; state.Text = ""; go.Enabled = del.Enabled = false; return; }
            where.Text = game; var was = new Game(game).Installed; go.Enabled = !busy; del.Enabled = !busy && was != null; Version a = V(was), b = V(ver);
            if (was == null) { go.Text = "설치"; state.Text = "게임의 원본 파일은 고치지 않습니다.\n언제든 제거하면 처음 상태로 돌아갑니다."; }
            else if (was == ver) { go.Text = "다시 설치"; state.Text = was + " 버전이 설치되어 있습니다."; }
            else if (a == null || b == null) { go.Text = ver + " 설치"; state.Text = "설치가 도중에 멈춘 흔적이 있습니다. 다시 설치하면 바로잡힙니다."; }
            else { go.Text = ver + (b > a ? "(으)로 올리기" : "(으)로 되돌리기").Replace("(으)", Ro(ver)); state.Text = was + " 버전이 설치되어 있습니다. 제거하지 않고 바로 바꿀 수 있습니다."; }
        }
        static string Ro(string v) { char c = v[v.Length - 1]; return c == '0' || c == '3' || c == '6' ? "으" : ""; }
        void Work(bool remove)
        {
            var g = new Game(game);
            if (!g.Writable()) { Setup.Admin(home, this); return; }
            busy = true; Show2(); bar.Value = 0; bar.Visible = true; Exception bad = null;
            Action<string, double> say = (s, x) => BeginInvoke((Action)delegate { state.Text = s + "..."; bar.Value = (int)(x * 1000); });
            new Thread(delegate()
            {
                try { if (remove) g.Remove(say); else using (var k = new Pack(Path.Combine(home, "data.bin"))) g.Install(k, say); } catch (Exception e) { bad = e; }
                BeginInvoke((Action)delegate
                {
                    busy = false; bar.Visible = false; Show2();
                    if (bad != null) { state.Text = "마치지 못했습니다."; MessageBox.Show(this, bad is Oops ? bad.Message : "문제가 생겼습니다.\n\n" + bad.Message, Text, MessageBoxButtons.OK, MessageBoxIcon.Warning); Show2(); }
                    else state.Text = remove ? "제거했습니다. 게임이 처음 상태로 돌아갔습니다." : "설치했습니다. 평소처럼 Steam에서 게임을 켜면 한국어로 나옵니다.";
                });
            }) { IsBackground = true }.Start();
        }
    }

    public static class Setup
    {
        // 인자가 없으면 창을 연다. -install 폴더, -remove 폴더는 창 없이 일한다(성공 0, 실패 1)
        public static int Run(string home, string[] a)
        {
            a = (a ?? new string[0]).Select((x, i) => i == 0 ? "/" + x.TrimStart((char)45, (char)47) : x).ToArray(); Action<string, double> say = (s, x) => { };
            if (a.Length > 0)
                try { var g = new Game(a.Length > 1 ? a[1] : Game.Find() ?? ""); if (a[0] == "/remove") g.Remove(say); else if (a[0] == "/install") using (var k = new Pack(Path.Combine(home, "data.bin"))) g.Install(k, say); else throw new Oops("모르는 명령: " + a[0]); Console.WriteLine("OK " + (g.Installed ?? "-")); return 0; }
                catch (Exception e) { Console.WriteLine(e is Oops ? e.Message : e.ToString()); return 1; }
            try { Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false); } catch (InvalidOperationException) { } // ISE처럼 이미 창이 있는 곳
            string v; using (var k = new Pack(Path.Combine(home, "data.bin"))) v = k.Version; using (var w = new Window(home, v)) w.ShowDialog(); return 0;
        }
        internal static void Admin(string home, Form w)
        {
            try { Process.Start(new ProcessStartInfo("powershell.exe", "-NoProfile -ExecutionPolicy Bypass -File \"" + Path.Combine(home, "install.ps1") + "\"") { Verb = "runas", UseShellExecute = true }); w.Close(); }
            catch (System.ComponentModel.Win32Exception) { MessageBox.Show(w, "이 폴더에 쓰려면 관리자 권한이 필요합니다.", w.Text); }
        }
    }
}
