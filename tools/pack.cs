// 꾸러미를 만들 때 쓰는 압축 도우미. 설치기와 같은 Lz를 쓴다. 들어오는 것: {gz 1바이트, 길이 4바이트, 내용}..., 나가는 것: {길이, 압축}...
using System; using System.IO; using System.Linq; using System.Threading.Tasks; using System.Collections.Generic;
static class P { static void Main(string[] a) { var l = new List<KeyValuePair<bool, byte[]>>(); using (var r = new BinaryReader(File.OpenRead(a[0]))) while (r.BaseStream.Position < r.BaseStream.Length) { bool g = r.ReadByte() != 0; l.Add(new KeyValuePair<bool, byte[]>(g, r.ReadBytes(r.ReadInt32()))); }
  var o = new byte[l.Count][]; Parallel.For(0, l.Count, i => o[i] = H3Ko.Lz.Pack(l[i].Value, l[i].Key)); using (var w = new BinaryWriter(File.Create(a[1]))) foreach (var x in o) { w.Write(x.Length); w.Write(x); } } }
