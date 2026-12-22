using System.Collections.Generic;
using UnityEngine;

/// Cuts a flat-shaded mesh (straw, wood, cut face) with a plane and closes both halves.
public static class Decoupe
{
    class Moitie
    {
        public readonly List<Vector3> v = new(), n = new(); public readonly List<int>[] t = { new(), new(), new() };
        public void Tri(int m, Vector3 a, Vector3 b, Vector3 c, Vector3 nn) { int i = v.Count; v.Add(a); v.Add(b); v.Add(c); n.Add(nn); n.Add(nn); n.Add(nn); t[m].Add(i); t[m].Add(i + 1); t[m].Add(i + 2); }
        public Mesh Mesh() { if (v.Count == 0) return null; var m = new Mesh(); m.SetVertices(v); m.SetNormals(n); m.subMeshCount = 3; for (int i = 0; i < 3; i++) m.SetTriangles(t[i], i); m.RecalculateBounds(); return m; }
    }
    public static void Couper(Mesh source, Vector3 point, Vector3 normale, out Mesh dessus, out Mesh dessous)
    {
        normale.Normalize(); var plan = new Plane(normale, point); Moitie A = new(), B = new(); var V = source.vertices; var N = source.normals; var bords = new Dictionary<Vector3Int, (Vector3 p, Vector3 q)>(); var P = new Vector3[3]; var D = new float[3];
        for (int m = 0; m < source.subMeshCount; m++)
        {
            var T = source.GetTriangles(m);
            for (int i = 0; i < T.Length; i += 3)
            {
                var nn = N[T[i]]; int pos = 0; for (int k = 0; k < 3; k++) { P[k] = V[T[i + k]]; D[k] = plan.GetDistanceToPoint(P[k]); if (Mathf.Abs(D[k]) < 1e-5f) D[k] = 1e-5f; if (D[k] > 0) pos++; }
                if (pos == 3) { A.Tri(m, P[0], P[1], P[2], nn); continue; }
                if (pos == 0) { B.Tri(m, P[0], P[1], P[2], nn); continue; }
                int s = 0; while (D[s] > 0 != (pos == 1)) s++;                                   // the corner alone on its side
                Vector3 a = P[s], b = P[(s + 1) % 3], c = P[(s + 2) % 3]; float da = D[s], db = D[(s + 1) % 3], dc = D[(s + 2) % 3]; Vector3 ab = Vector3.Lerp(a, b, da / (da - db)), ac = Vector3.Lerp(a, c, da / (da - dc));
                Moitie seul = pos == 1 ? A : B, duo = pos == 1 ? B : A; seul.Tri(m, a, ab, ac, nn); duo.Tri(m, ab, b, c, nn); duo.Tri(m, ab, c, ac, nn);
                var (p, q) = pos == 1 ? (ab, ac) : (ac, ab); bords[Cle(p)] = (p, q);
            }
        }
        while (bords.Count > 0)                                                                 // closed outlines, one fan each: every part of the dummy is convex in section
        {
            var L = new List<Vector3>(); var e = bords.GetEnumerator(); e.MoveNext(); var k = e.Current.Key; e.Dispose();
            while (bords.Remove(k, out var x)) { L.Add(x.p); k = Cle(x.q); }
            if (L.Count < 3) continue; var c = Vector3.zero; foreach (var x in L) c += x; c /= L.Count;
            for (int i = 0; i < L.Count; i++) { Vector3 p = L[i], q = L[(i + 1) % L.Count]; A.Tri(2, c, p, q, -normale); B.Tri(2, c, q, p, normale); }
        }
        dessus = A.Mesh(); dessous = B.Mesh();
    }
    static Vector3Int Cle(Vector3 p) => Vector3Int.RoundToInt(p * 5000);
}
