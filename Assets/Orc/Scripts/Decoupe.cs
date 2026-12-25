using System.Collections.Generic;
using UnityEngine;

/// Cuts a mesh with a plane and closes both sides. Sub-mesh 0: the skin, sub-mesh 1: the cut faces.
/// A husk has 51 000 points: a cut takes about 10 ms, and new lists each time woke the garbage collector. So the lists are used again, and the work is in three steps: read (main thread), work out (any thread), build the meshes (main thread).
public static class Decoupe
{
    /// Milliseconds of the main thread spent here since the start, for the test bench.
    public static double duree; static readonly System.Diagnostics.Stopwatch chrono = new(); static readonly Stack<Coupe> reserve = new();
    static readonly Unity.Profiling.ProfilerMarker LIRE = new("Decoupe.Lire"), CALCULER = new("Decoupe.Calculer"), FAIRE = new("Decoupe.Faire");      // names in the Profiler: they stay in the game, they cost nothing when it is closed
    public static Coupe Prendre() => reserve.Count > 0 ? reserve.Pop() : new();
    /// Fills the reserve at the start: lists that grow from nothing cost 50 ms in the middle of a fight.
    public static void Chauffer(Mesh source, int n)
    {
        var L = new Coupe[n]; for (int i = 0; i < n; i++) { L[i] = Prendre(); L[i].Lire(source); L[i].Calculer(source.bounds.center, Vector3.up, null, null); } foreach (var c in L) foreach (var m in c.Faire()) Object.Destroy(m);
    }
    /// Returns the part above the plane, the part below, then what is below of every limb severed above: it no longer hangs on anything. membre: limb of each vertex, 0 for the body.
    public static Mesh[] Couper(Mesh source, Vector3 point, Vector3 normale, int[] membre = null, bool[] tranche = null, int detail = 0)
    {
        var c = Prendre(); c.Lire(source, detail); chrono.Restart(); c.Calculer(point, normale, membre, tranche); duree += chrono.Elapsed.TotalMilliseconds; return c.Faire();
    }

    public class Coupe
    {
        readonly List<Vector3> V = new(), N = new(), L = new(); readonly List<Vector4> G = new(); readonly List<Vector2> U = new(); readonly List<int>[] T = { new(), new() }; float[] D = new float[0]; readonly List<Part> parts = new(); int sous, nb;
        /// detail: level of detail to cut, 0 the finest. A piece needs no more triangles than the body had on the screen.
        public void Lire(Mesh source, int detail = 0)
        {
            using var _ = LIRE.Auto(); chrono.Restart(); source.GetVertices(V); source.GetNormals(N); source.GetTangents(G); source.GetUVs(0, U); sous = source.subMeshCount; detail = Mathf.Clamp(detail, 0, source.lodCount - 1); for (int m = 0; m < sous; m++) source.GetTriangles(T[m], m, detail, true); duree += chrono.Elapsed.TotalMilliseconds;
        }
        public void Calculer(Vector3 point, Vector3 normale, int[] membre, bool[] tranche)
        {
            using var _ = CALCULER.Auto(); normale.Normalize(); nb = tranche == null ? 2 : 1 + tranche.Length; while (parts.Count < nb) parts.Add(new Part(this)); for (int i = 0; i < nb; i++) parts[i].Vider();
            if (D.Length < V.Count) D = new float[V.Count]; for (int i = 0; i < V.Count; i++) { D[i] = Vector3.Dot(V[i] - point, normale); if (Mathf.Abs(D[i]) < 1e-5f) D[i] = 1e-5f; }
            var A = parts[0]; for (int m = 0; m < sous; m++)
            {
                var t = T[m]; for (int i = 0; i < t.Count; i += 3)
                {
                    int a = t[i], b = t[i + 1], c = t[i + 2], pos = (D[a] > 0 ? 1 : 0) + (D[b] > 0 ? 1 : 0) + (D[c] > 0 ? 1 : 0); if (pos == 3) { A.Tri(m, A.Garder(a), A.Garder(b), A.Garder(c)); continue; }
                    var B = parts[tranche != null && tranche[membre[a]] ? 1 + membre[a] : 1]; if (pos == 0) { B.Tri(m, B.Garder(a), B.Garder(b), B.Garder(c)); continue; }
                    while (D[a] > 0 != (pos == 1)) (a, b, c) = (b, c, a);                            // the corner alone on its side
                    float x = D[a] / (D[a] - D[b]), y = D[a] / (D[a] - D[c]); Part seul = pos == 1 ? A : B, duo = pos == 1 ? B : A;
                    seul.Tri(m, seul.Garder(a), seul.Entre(a, b, x), seul.Entre(a, c, y)); int ab = duo.Entre(a, b, x), ac = duo.Entre(a, c, y); duo.Tri(m, ab, duo.Garder(b), duo.Garder(c)); duo.Tri(m, ab, duo.Garder(c), ac);
                    Vector3 p = Vector3.Lerp(V[a], V[b], x), q = Vector3.Lerp(V[a], V[c], y); if (pos != 1) (p, q) = (q, p); B.bords[Cle(p)] = (p, q);
                }
            }
            for (int j = 0; j < nb; j++) for (var B = parts[j]; B.bords.Count > 0;)                 // closed outlines, one fan each: every fibre, bone and slab of bark is a tube of its own
            {
                L.Clear(); var e = B.bords.GetEnumerator(); e.MoveNext(); var k = e.Current.Key; e.Dispose(); while (B.bords.Remove(k, out var x)) { L.Add(x.p); k = Cle(x.q); }
                if (L.Count < 3) continue; var c = Vector3.zero; foreach (var x in L) c += x; c /= L.Count; for (int i = 0; i < L.Count; i++) { Vector3 p = L[i], q = L[(i + 1) % L.Count]; A.Fermer(c, p, q, -normale); B.Fermer(c, q, p, normale); }
            }
        }
        /// The lists go back to the reserve.
        public Mesh[] Faire() { using var _ = FAIRE.Auto(); chrono.Restart(); var r = new Mesh[nb]; for (int i = 0; i < nb; i++) r[i] = parts[i].Mesh(); reserve.Push(this); duree += chrono.Elapsed.TotalMilliseconds; return r; }

        class Part
        {
            readonly Coupe s; readonly List<Vector3> v = new(), n = new(); readonly List<Vector4> g = new(); readonly List<Vector2> u = new(); readonly List<int>[] t = { new(), new() }; int[] de = new int[0];
            public readonly Dictionary<Vector3Int, (Vector3 p, Vector3 q)> bords = new();
            public Part(Coupe c) => s = c;
            public void Vider() { v.Clear(); n.Clear(); g.Clear(); u.Clear(); t[0].Clear(); t[1].Clear(); bords.Clear(); if (de.Length < s.V.Count) de = new int[s.V.Count]; else System.Array.Clear(de, 0, de.Length); }
            int Poser(Vector3 a, Vector3 b, Vector4 c, Vector2 d) { v.Add(a); n.Add(b); g.Add(c); u.Add(d); return v.Count - 1; }
            public int Garder(int i) { if (de[i] == 0) de[i] = Poser(s.V[i], s.N[i], s.G[i], s.U[i]) + 1; return de[i] - 1; }
            public int Entre(int i, int j, float x) { Vector4 c = Vector4.Lerp(s.G[i], s.G[j], x); c.w = s.G[i].w; return Poser(Vector3.Lerp(s.V[i], s.V[j], x), Vector3.Lerp(s.N[i], s.N[j], x).normalized, c, Vector2.Lerp(s.U[i], s.U[j], x)); }
            public void Tri(int m, int a, int b, int c) { var l = t[m]; l.Add(a); l.Add(b); l.Add(c); }
            public void Fermer(Vector3 c, Vector3 p, Vector3 q, Vector3 nn) { var x = new Vector4(1, 0, 0, 1); int a = Poser(c, nn, x, default); Poser(p, nn, x, default); Poser(q, nn, x, default); Tri(1, a, a + 1, a + 2); }
            public Mesh Mesh() { if (v.Count == 0) return null; var m = new Mesh { indexFormat = v.Count > 65535 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16 }; m.SetVertices(v); m.SetNormals(n); m.SetTangents(g); m.SetUVs(0, u); m.subMeshCount = 2; for (int i = 0; i < 2; i++) m.SetTriangles(t[i], i); m.RecalculateBounds(); return m; }
        }
    }
    static Vector3Int Cle(Vector3 p) => Vector3Int.RoundToInt(p * 5000);
}
