using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

/// Moon of the beam: a real globe of rock, radius 1, +z towards the beam. Its shell is cut into thick plates that fit together, around a core of light, with chips in orbit. Everything moves in LunePierre.shader.
/// uv0: centre of the piece, its number (0 to 1). uv1: place on the whole globe, distance to the crack. uv2: -1 skin, 0 to 1 depth in the crack; 0 plate, 1 core, 2 chip.
public static partial class Construire
{
    static Mesh Globe()
    {
        const int N = 40; Random.InitState(11); const string c = R + "Effets/Rayon_Globe.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(c); if (!m) AssetDatabase.CreateAsset(m = new Mesh(), c); m.Clear(); m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
        List<Vector3> P = new(), O = new(); List<Vector4> A = new(), B = new(), C = new(); var T = new List<int>();
        int Point(Vector3 p, Vector3 n, Vector4 a, Vector4 b, Vector4 d) { P.Add(p); O.Add(n); A.Add(a); B.Add(b); C.Add(d); return P.Count - 1; }
        static float N1(Vector3 p) => (Mathf.PerlinNoise(p.x + 50, p.y + 50) + Mathf.PerlinNoise(p.y + 83, p.z + 61) + Mathf.PerlinNoise(p.z + 37, p.x + 94)) / 1.5f - 1; static Vector3 N3(Vector3 p) => new(N1(p), N1(p + Vector3.one * 7.3f), N1(p - Vector3.one * 9.1f));
        static Vector3 Tordre(Vector3 p) => (p + N3(p * 2.3f) * .16f + N3(p * 7) * .06f + N3(p * 19) * .024f).normalized;              // the same for both sides of a crack: they still fit
        // scattered seeds, some greedy and some small
        var G = new Vector3[N]; var W = new float[N]; for (int i = 0; i < N; i++) { float y = 1 - 2 * (i + .5f) / N, r = Mathf.Sqrt(1 - y * y), a = i * 2.39996f; G[i] = (new Vector3(r * Mathf.Cos(a), y, r * Mathf.Sin(a)) + Random.insideUnitSphere * .42f).normalized; W[i] = Mathf.Lerp(0, .20f, Mathf.Pow(Random.value, 1.5f)); }
        var (V0, F0) = Boule(5);
        for (int i = 0; i < N; i++)
        {
            var L = Enumerable.Range(0, N).Where(j => j != i).OrderBy(j => -Vector3.Dot(G[i], G[j])).Take(16).Select(j => { var d = G[i] - G[j]; float l = d.magnitude; return (n: d / l, k: (W[j] - W[i]) / l); }).ToArray(); var num = Random.value;
            Dictionary<Vector3Int, int> deja = new(); List<(Vector3 p, float d)> S = new(); var F = new List<(int, int, int)>(); int Coin(Vector3 p) { var k = Vector3Int.RoundToInt(p * 20000); if (!deja.TryGetValue(k, out var x)) { deja[k] = x = S.Count; S.Add((p, Mathf.Max(0, L.Min(h => Vector3.Dot(p, h.n) - h.k)))); } return x; }
            for (int f = 0; f < F0.Count; f += 3)
            {
                var poly = new List<Vector3> { V0[F0[f]], V0[F0[f + 1]], V0[F0[f + 2]] }; if (Vector3.Dot(poly[0], G[i]) < .1f) continue;
                foreach (var h in L)
                {
                    var q = new List<Vector3>(); for (int s = 0; s < poly.Count; s++) { Vector3 a = poly[s], b = poly[(s + 1) % poly.Count]; float da = Vector3.Dot(a, h.n) - h.k, db = Vector3.Dot(b, h.n) - h.k; if (da >= 0) q.Add(a); if (da >= 0 != db >= 0) { bool sens = (a.x, a.y, a.z).CompareTo((b.x, b.y, b.z)) < 0; q.Add(sens ? Vector3.Lerp(a, b, da / (da - db)) : Vector3.Lerp(b, a, db / (db - da))); } }      // cut always from the same end: neighbours get the same point
                    poly = q; if (poly.Count < 3) break;
                }
                for (int s = 2; s < poly.Count; s++) { int a = Coin(poly[0]), b = Coin(poly[s - 1]), d = Coin(poly[s]); if (a != b && b != d && a != d) F.Add((a, b, d)); }
            }
            var X = S.Select(s => Tordre(s.p.normalized)).ToArray(); var axe = X.Aggregate(Vector3.zero, (a, b) => a + b).normalized; float fond = Random.Range(.24f, .40f); var id = new Vector4(axe.x * .88f, axe.y * .88f, axe.z * .88f, num);
            int b0 = P.Count; for (int s = 0; s < S.Count; s++) Point(X[s], X[s], id, new(X[s].x, X[s].y, X[s].z, S[s].d), new(-1, 0)); foreach (var (a, b, d) in F) { T.Add(b0 + a); T.Add(b0 + b); T.Add(b0 + d); }
            // broken sides: three steps down, each a little further in and crooked, in flat facets
            var bords = new HashSet<(int, int)>(); foreach (var (a, b, d) in F) foreach (var e in new[] { (a, b), (b, d), (d, a) }) if (!bords.Remove((e.Item2, e.Item1))) bords.Add(e);
            Vector3 Etage(int s, int k) { if (k == 0) return X[s]; float x = k / 3f; return Vector3.Lerp(X[s], axe, .05f + .24f * x * x).normalized * (1 - fond * x) + N3(X[s] * 6 + Vector3.one * k * 3) * (.055f * (k == 3 ? 1.5f : 1)); }
            void Facette(Vector3 p, Vector3 q, Vector3 r, float dp, float dq, float dr) { var n = Vector3.Cross(q - p, r - p).normalized; int z = P.Count; Point(p, n, id, p, new(dp, 0)); Point(q, n, id, q, new(dq, 0)); Point(r, n, id, r, new(dr, 0)); T.Add(z); T.Add(z + 1); T.Add(z + 2); }
            foreach (var (a, b) in bords) { for (int k = 0; k < 3; k++) { Vector3 p = Etage(a, k), q = Etage(b, k), r = Etage(a, k + 1), s = Etage(b, k + 1); float x = k / 3f, y = (k + 1) / 3f; Facette(q, p, r, x, x, y); Facette(q, r, s, x, y, y); } Facette(Etage(b, 3), Etage(a, 3), axe * (1 - fond * 1.12f), 1, 1, 1); }
        }
        var (V1, F1) = Boule(3); { int z = P.Count; foreach (var p in V1) Point(p, p, new(0, 0, 0, .5f), p, new(1, 1)); T.AddRange(F1.Select(x => x + z)); }
        var (V2, F2) = Boule(0); for (int i = 0; i < 80; i++)
        {
            float e = Mathf.Lerp(.022f, .095f, Mathf.Pow(Random.value, 2.2f)); var k = new Vector3(Random.Range(.5f, 1), Random.Range(.5f, 1), Random.Range(.6f, 1.3f)) * e; var q = Random.rotation; var V = V2.Select(p => q * Vector3.Scale(p * Random.Range(.7f, 1.2f), k)).ToArray(); var o = Random.onUnitSphere * Random.Range(1.14f, 1.62f); var id = new Vector4(o.x, o.y, o.z, Random.value);
            for (int f = 0; f < F2.Count; f += 3) { Vector3 a = V[F2[f]], b = V[F2[f + 1]], d = V[F2[f + 2]], n = Vector3.Cross(b - a, d - a).normalized, u = o.normalized; int z = P.Count; foreach (var p in new[] { a, b, d }) Point(o + p, n, id, new(u.x, u.y, u.z, 1), new(0, 2)); T.Add(z); T.Add(z + 1); T.Add(z + 2); }
        }
        m.SetVertices(P); m.SetNormals(O); m.SetUVs(0, A); m.SetUVs(1, B); m.SetUVs(2, C.Select(x => new Vector2(x.x, x.y)).ToList()); m.SetTriangles(T, 0); m.bounds = new Bounds(Vector3.zero, Vector3.one * 9); EditorUtility.SetDirty(m); Debug.Log($"Globe : {P.Count} points, {T.Count / 3} triangles"); return m;
    }
    /// Regular ball of radius 1, cut n times.
    static (List<Vector3>, List<int>) Boule(int n)
    {
        float t = (1 + Mathf.Sqrt(5)) / 2; var V = new List<Vector3> { new(-1, t, 0), new(1, t, 0), new(-1, -t, 0), new(1, -t, 0), new(0, -1, t), new(0, 1, t), new(0, -1, -t), new(0, 1, -t), new(t, 0, -1), new(t, 0, 1), new(-t, 0, -1), new(-t, 0, 1) }.Select(v => v.normalized).ToList();
        var F = new List<int> { 0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1 };
        for (int k = 0; k < n; k++) { var M = new Dictionary<(int, int), int>(); int Milieu(int a, int b) { var e = a < b ? (a, b) : (b, a); if (!M.TryGetValue(e, out var x)) { M[e] = x = V.Count; V.Add((V[a] + V[b]).normalized); } return x; } var G = new List<int>(); for (int f = 0; f < F.Count; f += 3) { int a = F[f], b = F[f + 1], c = F[f + 2], d = Milieu(a, b), e = Milieu(b, c), g = Milieu(c, a); G.AddRange(new[] { a, d, g, b, e, d, c, g, e, d, e, g }); } F = G; }
        return (V, F);
    }
}
