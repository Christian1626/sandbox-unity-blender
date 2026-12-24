using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using UnityEditor;
using UnityEngine;

/// Height map of the rift. The floor breaks along the cells of a honeycomb: some are gone, their neighbours have sunk, the slabs around are lifted.
public static partial class Construire
{
    struct Trait { public Vector2 a, b; public float la, lb, fa, fb; }
    static readonly List<Trait> traits = new(); static JForme[] roches;
    const int CARTE_N = 2048; const float COTE = 19, OX = -9.5f, OZ = -1.5f;
    static void Tracer(List<Vector3> p, float l0, float l1, Func<Vector3, float> loin)
    {
        for (int i = 1; i < p.Count; i++) { float a = (i - 1f) / (p.Count - 1), b = i / (p.Count - 1f); traits.Add(new() { a = new(p[i - 1].x, p[i - 1].z), b = new(p[i].x, p[i].z), la = Mathf.Lerp(l0, l1, a), lb = Mathf.Lerp(l0, l1, b), fa = loin(p[i - 1]), fb = loin(p[i]) }); }
    }
    static float Has(int x, int y, int k) { uint h = (uint)(x * 374761393 + y * 668265263 + k * 974634777); h = (h ^ (h >> 13)) * 1274126177u; return ((h ^ (h >> 16)) & 0xffffff) / 16777216f; }
    static Vector2 Coeur(int x, int y, float c, int k) => new((x + .5f + (Has(x, y, k) - .5f) * .86f) * c, (y + .5f + (Has(x, y, k + 1) - .5f) * .86f) * c);
    static (Texture2D haut, Texture2D champs) Cuire(Vector3 I, string nom = "Crevasse", float cratere = 1.05f, float fond = 1.05f)
    {
        // smooth fields first: signed distance to the edge, and how far along
        const int G = 768; var S = new float[G * G]; var F = new float[G * G]; var T = traits.ToArray(); var c0 = new Vector2(I.x, I.z);
        Parallel.For(0, G, y =>
        {
            for (int x = 0; x < G; x++)
            {
                var p = new Vector2(OX + (x + .5f) / G * COTE, OZ + (y + .5f) / G * COTE); var d = p - c0; float an = Mathf.Atan2(d.x, d.y), s = d.magnitude - (cratere + .13f * Mathf.Sin(an * 3 + 1) + .09f * Mathf.Sin(an * 7 + 2)), f = 0;
                foreach (var t in T) { var ab = t.b - t.a; float k = Mathf.Clamp01(Vector2.Dot(p - t.a, ab) / Mathf.Max(ab.sqrMagnitude, 1e-6f)), e = (p - t.a - ab * k).magnitude - Mathf.Lerp(t.la, t.lb, k); if (e < s) { s = e; f = Mathf.Lerp(t.fa, t.fb, k); } }
                S[y * G + x] = s; F[y * G + x] = f;
            }
        });
        float Bi(float[] A, Vector2 p) { float x = Mathf.Clamp((p.x - OX) / COTE * G - .5f, 0, G - 1.001f), y = Mathf.Clamp((p.y - OZ) / COTE * G - .5f, 0, G - 1.001f); int i = (int)x, k = (int)y; float u = x - i, v = y - k; int a = k * G + i; return Mathf.Lerp(Mathf.Lerp(A[a], A[a + 1], u), Mathf.Lerp(A[a + G], A[a + G + 1], u), v); }
        const float PETIT = .19f, GRAND = .80f;
        float Haut(Vector2 p)
        {
            float s = Bi(S, p), h = 0; if (s >= 1.3f) return 0;
            var w = p + new Vector2(Mathf.PerlinNoise(p.x * 9 + 50, p.y * 9 + 50) - .5f, Mathf.PerlinNoise(p.x * 9 + 90, p.y * 9 + 20) - .5f) * .055f + new Vector2(Mathf.PerlinNoise(p.x * 31 + 50, p.y * 31 + 50) - .5f, Mathf.PerlinNoise(p.x * 31 + 90, p.y * 31 + 20) - .5f) * .010f;
            // slabs, lifted or sunk as a whole, with a joint between them
            (Vector2 c, float d, int i, int k) a = (default, 9, 0, 0), b = a; int gx = Mathf.FloorToInt(w.x / GRAND), gy = Mathf.FloorToInt(w.y / GRAND);
            for (int k = -2; k <= 2; k++) for (int i = -2; i <= 2; i++) { var c = Coeur(gx + i, gy + k, GRAND, 11); float d = (w - c).magnitude; if (d < a.d) { b = a; a = (c, d, gx + i, gy + k); } else if (d < b.d) b = (c, d, gx + i, gy + k); }
            float sc = Bi(S, a.c), pres = Mathf.Clamp01(1 - (sc - .20f) / .50f); pres = pres * pres * (3 - 2 * pres);
            float bord = Vector2.Dot((a.c + b.c) / 2 - w, (b.c - a.c).normalized), leve = Mathf.Lerp(-.085f, .050f, Has(a.i, a.k, 22)); h = pres * (leve * Mathf.Clamp01(1.05f - Mathf.Max(s, 0) / .85f) + (Has(a.i, a.k, 23) - .5f) * .10f * (w.x - a.c.x) + (Has(a.i, a.k, 24) - .5f) * .10f * (w.y - a.c.y)); h -= .075f * pres * Mathf.Pow(Mathf.Clamp01(1 - bord / .022f), 1.5f);
            // chips along the edge, and the hole
            (Vector2 c, float d, int i, int k) m = (default, 9, 0, 0); int hx = Mathf.FloorToInt(w.x / PETIT), hy = Mathf.FloorToInt(w.y / PETIT); for (int k = -2; k <= 2; k++) for (int i = -2; i <= 2; i++) { var c = Coeur(hx + i, hy + k, PETIT, 31); float d = (w - c).magnitude; if (d < m.d) m = (c, d, hx + i, hy + k); }
            float sm = Bi(S, m.c), hm = Has(m.i, m.k, 41);
            if (sm < 0) h = sm > -.13f && hm < .45f ? -Mathf.Lerp(.06f, .20f, Has(m.i, m.k, 42)) : fond < 1 ? -Mathf.Lerp(.34f, fond, -sm / .13f) : -fond;
            else
            {
                float vide = 9; for (int k = -2; k <= 2; k++) for (int i = -2; i <= 2; i++) { if (i == 0 && k == 0) continue; var c = Coeur(m.i + i, m.k + k, PETIT, 31); if (Bi(S, c) < 0) vide = Mathf.Min(vide, Vector2.Dot((m.c + c) / 2 - w, (c - m.c).normalized)); }
                if (hm < .42f * Mathf.Exp(-sm / .12f)) h -= Mathf.Lerp(.02f, .07f, Has(m.i, m.k, 43)); float r = .015f + .045f * Has(m.i, m.k, 44); h -= .055f * Mathf.Pow(Mathf.Clamp01(1 - vide / r), 1.6f);
            }
            return h;
        }
        // four samples per texel: the outline of the hole stays smooth
        var hauts = new Color[CARTE_N * CARTE_N]; Parallel.For(0, CARTE_N, y => { for (int x = 0; x < CARTE_N; x++) { float h = 0; for (int k = 0; k < 4; k++) h += Haut(new(OX + (x + .25f + .5f * (k & 1)) / CARTE_N * COTE, OZ + (y + .25f + .5f * (k >> 1)) / CARTE_N * COTE)); hauts[y * CARTE_N + x] = new Color(h / 4, 0, 0); } });
        const int C = 512; var champs = new Color[C * C]; for (int y = 0; y < C; y++) for (int x = 0; x < C; x++) { var p = new Vector2(OX + (x + .5f) / C * COTE, OZ + (y + .5f) / C * COTE); champs[y * C + x] = new Color(Bi(F, p), Mathf.Clamp(Bi(S, p), -2, 2), 0); }
        Texture2D Texture(string nom, int n, TextureFormat f, Color[] c) { var x = new Texture2D(n, n, f, true, true) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear }; x.SetPixels(c); x.Apply(true, false); return Sauver(x, R + $"Effets/{nom}.asset"); }
        return (Texture(nom + "_Haut", CARTE_N, TextureFormat.RHalf, hauts), Texture(nom + "_Champs", C, TextureFormat.RGHalf, champs));
    }
    /// A slab torn out of the floor. Its walked face looks away from the hole.
    static void Roche(string nom, int modele, float t, Vector3 o, Quaternion q, Vector3 ech, float monte)
    {
        var m = roches.First(x => x.nom == $"FX_Roche_{modele % 8}"); Ajouter(nom, "MAT_Roche", "maille", t, 9999, 0, new() { sommets = m.sommets, normales = m.normales, uv = m.uv, tris = m.tris }, Suite("pos", 3, v => new[] { o.x, o.y - monte * Mathf.Exp(-(v - t) * .9f), o.z }), Val("rot", q.x, q.y, q.z, q.w), Val("ech", ech.x, ech.y, ech.z));
    }
}
