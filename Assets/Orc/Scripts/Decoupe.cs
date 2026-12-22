using System.Collections.Generic;
using UnityEngine;

/// Cuts a mesh with a plane and closes both sides. Sub-mesh 0: the skin, sub-mesh 1: the cut faces.
public static class Decoupe
{
    static readonly List<Vector3> V = new(), N = new(); static readonly List<Vector4> G = new(); static readonly List<Vector2> U = new(); static readonly List<int> T = new();
    class Part
    {
        readonly List<Vector3> v = new(), n = new(); readonly List<Vector4> g = new(); readonly List<Vector2> u = new(); readonly List<int>[] t = { new(), new() }; readonly int[] de = new int[V.Count];
        public readonly Dictionary<Vector3Int, (Vector3 p, Vector3 q)> bords = new();
        int Poser(Vector3 a, Vector3 b, Vector4 c, Vector2 d) { v.Add(a); n.Add(b); g.Add(c); u.Add(d); return v.Count - 1; }
        public int Garder(int i) { if (de[i] == 0) de[i] = Poser(V[i], N[i], G[i], U[i]) + 1; return de[i] - 1; }
        public int Entre(int i, int j, float x) { Vector4 c = Vector4.Lerp(G[i], G[j], x); c.w = G[i].w; return Poser(Vector3.Lerp(V[i], V[j], x), Vector3.Lerp(N[i], N[j], x).normalized, c, Vector2.Lerp(U[i], U[j], x)); }
        public void Tri(int m, int a, int b, int c) { var l = t[m]; l.Add(a); l.Add(b); l.Add(c); }
        public void Fermer(Vector3 c, Vector3 p, Vector3 q, Vector3 nn) { var x = new Vector4(1, 0, 0, 1); int a = Poser(c, nn, x, default); Poser(p, nn, x, default); Poser(q, nn, x, default); Tri(1, a, a + 1, a + 2); }
        public Mesh Mesh() { if (v.Count == 0) return null; var m = new Mesh { indexFormat = v.Count > 65535 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16 }; m.SetVertices(v); m.SetNormals(n); m.SetTangents(g); m.SetUVs(0, u); m.subMeshCount = 2; for (int i = 0; i < 2; i++) m.SetTriangles(t[i], i); m.RecalculateBounds(); return m; }
    }
    /// Returns the part above the plane, the part below, then what is below of every limb severed above: it no longer hangs on anything. membre: limb of each vertex, 0 for the body.
    public static Mesh[] Couper(Mesh source, Vector3 point, Vector3 normale, int[] membre = null, bool[] tranche = null)
    {
        normale.Normalize(); source.GetVertices(V); source.GetNormals(N); source.GetTangents(G); source.GetUVs(0, U); var parts = new Part[tranche == null ? 2 : 1 + tranche.Length]; for (int i = 0; i < parts.Length; i++) parts[i] = new Part();
        var D = new float[V.Count]; for (int i = 0; i < D.Length; i++) { D[i] = Vector3.Dot(V[i] - point, normale); if (Mathf.Abs(D[i]) < 1e-5f) D[i] = 1e-5f; }
        var A = parts[0]; for (int m = 0; m < source.subMeshCount; m++)
        {
            source.GetTriangles(T, m);
            for (int i = 0; i < T.Count; i += 3)
            {
                int a = T[i], b = T[i + 1], c = T[i + 2], pos = (D[a] > 0 ? 1 : 0) + (D[b] > 0 ? 1 : 0) + (D[c] > 0 ? 1 : 0); if (pos == 3) { A.Tri(m, A.Garder(a), A.Garder(b), A.Garder(c)); continue; }
                var B = parts[tranche != null && tranche[membre[a]] ? 1 + membre[a] : 1]; if (pos == 0) { B.Tri(m, B.Garder(a), B.Garder(b), B.Garder(c)); continue; }
                while (D[a] > 0 != (pos == 1)) (a, b, c) = (b, c, a);                            // the corner alone on its side
                float x = D[a] / (D[a] - D[b]), y = D[a] / (D[a] - D[c]); Part seul = pos == 1 ? A : B, duo = pos == 1 ? B : A;
                seul.Tri(m, seul.Garder(a), seul.Entre(a, b, x), seul.Entre(a, c, y)); int ab = duo.Entre(a, b, x), ac = duo.Entre(a, c, y); duo.Tri(m, ab, duo.Garder(b), duo.Garder(c)); duo.Tri(m, ab, duo.Garder(c), ac);
                Vector3 p = Vector3.Lerp(V[a], V[b], x), q = Vector3.Lerp(V[a], V[c], y); if (pos != 1) (p, q) = (q, p); B.bords[Cle(p)] = (p, q);
            }
        }
        foreach (var B in parts) while (B.bords.Count > 0)                                       // closed outlines, one fan each: every fibre, bone and slab of bark is a tube of its own
        {
            var L = new List<Vector3>(); var e = B.bords.GetEnumerator(); e.MoveNext(); var k = e.Current.Key; e.Dispose(); while (B.bords.Remove(k, out var x)) { L.Add(x.p); k = Cle(x.q); }
            if (L.Count < 3) continue; var c = Vector3.zero; foreach (var x in L) c += x; c /= L.Count; for (int i = 0; i < L.Count; i++) { Vector3 p = L[i], q = L[(i + 1) % L.Count]; A.Fermer(c, p, q, -normale); B.Fermer(c, q, p, normale); }
        }
        return System.Array.ConvertAll(parts, p => p.Mesh());
    }
    static Vector3Int Cle(Vector3 p) => Vector3Int.RoundToInt(p * 5000);
}
