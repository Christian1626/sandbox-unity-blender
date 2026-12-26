using System.Collections.Generic;
using UnityEngine;

/// Crows on the dead trees. They leave when the orc comes close or when the slam falls, wind round him in the sky, then come down on other trees. Black on the mist: only the outline counts. The wings are moved by Nature.shader (_N_OISEAU).
public class Corbeaux : MonoBehaviour
{
    const int NB = 16; const float PEUR = 6.5f, FRACAS = 26, LOIN = 58; static readonly int VOL = Shader.PropertyToID("_Vol");
    class Oiseau { public Transform t; public MeshRenderer r; public int arbre; public Vector3 pose, vit; public float reste, phase, amp, pli = 1, sens, rayon, haut, alerte = -1, cap, coup, humeur; public bool vole; }
    readonly List<Oiseau> tous = new(); readonly System.Random h = new(77); Transform[] arbres; Vector3[][] perches; MaterialPropertyBlock bloc; float Al(float a, float b) => a + (b - a) * (float)h.NextDouble();      // its own dice: the horde keeps its draws
    static float Plat(Vector3 a, Vector3 b) => new Vector2(a.x - b.x, a.z - b.z).magnitude;

    /// The trees they may choose from: the ones that are awake.
    public int[] Proches; int[] forme;
    /// f: the shape of each tree. Only the first five hold a crow.
    public void Nicher(Transform[] a, Mesh[] formes, Material plume, int[] f)
    {
        arbres = a; forme = f; bloc = new(); var corps = Corps(); perches = new Vector3[5][];
        // a crow sits on top of a branch that is thick enough and hardly moves in the wind
        for (int i = 0; i < 5; i++) { var P = formes[i].vertices; var N = formes[i].normals; var U = new List<Vector4>(); formes[i].GetUVs(0, U); var l = new List<Vector3>(); for (int k = 0; k < P.Length; k++) if (N[k].y > .93f && U[k].z is > .018f and < .10f && U[k].w < .55f && P[k].y > 2.3f) l.Add(P[k]); if (l.Count == 0) l.Add(new(0, 4, 0)); perches[i] = l.ToArray(); }
        for (int i = 0; i < NB; i++) { var g = new GameObject("Corbeau"); g.transform.SetParent(transform); g.transform.localScale = Vector3.one * Al(.95f, 1.2f); g.AddComponent<MeshFilter>().sharedMesh = corps; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = plume; var c = new Oiseau { t = g.transform, r = r, phase = Al(0, 6), humeur = Al(0, 90), cap = Al(0, 360) }; tous.Add(c); if (i % 2 == 1) Choisir(c, tous[i - 1].arbre); else Percher(c, Vector3.zero, 11, 34); c.t.position = Nid(c); }      // by twos
    }
    void Choisir(Oiseau c, int arbre) { c.arbre = arbre; var p = perches[Mathf.Min(forme[arbre], 4)]; for (int k = 0; k < 25; k++) { c.pose = p[h.Next(p.Length)]; if (!tous.Exists(o => o != c && o.arbre == arbre && (o.pose - c.pose).magnitude < 1)) break; } }      // not on the back of another
    /// Another tree, between these two distances from the orc, where nobody sits yet.
    bool Percher(Oiseau c, Vector3 orc, float min, float max, float[] vus = null) { for (int k = 0; k < 40 && Proches.Length > 0; k++) { int z = Proches[h.Next(Proches.Length)]; if (forme[z] > 4) continue; float d = Plat(arbres[z].position, orc); if (d < min || d > max || vus != null && vus[z] < 1 || tous.Exists(o => o != c && o.arbre == z && !o.vole)) continue; Choisir(c, z); return true; } return false; }
    Vector3 Nid(Oiseau c) => arbres[c.arbre].TransformPoint(c.pose) + Vector3.up * .085f;
    public void Montrer(bool b) { foreach (var c in tous) c.r.enabled = b; }

    /// foyer: foot of the last slam, seconds since. vus: how much of each tree is seen.
    public void Vivre(Vector3 orc, Vector4 foyer, float[] vus)
    {
        float dt = Time.deltaTime; if (dt <= 0) return; foreach (var c in tous)
        {
            Vector3 p = c.t.position, nid = Nid(c); bool chasse = Plat(nid, orc) < PEUR || vus[c.arbre] < 1 || foyer.w < .2f && Plat(nid, foyer) < FRACAS; Quaternion q; c.humeur += dt;
            if (!c.vole)
            {
                if (Plat(nid, orc) > 43 && Percher(c, orc, 33, 42)) nid = Nid(c);                       // left behind: it takes another tree while the mist hides it
                if (chasse && c.alerte < 0) c.alerte = Al(.02f, .55f);                               // startled, but not all in the same picture
                if (c.alerte >= 0 && (c.alerte -= dt) < 0) { Vector3 f = p - orc; f.y = 0; c.vole = true; c.vit = f.normalized * 2.5f + Vector3.up * 4; c.reste = Al(7, 15); c.sens = h.Next(2) * 2 - 1; c.rayon = Al(9, 19); c.haut = Al(5.5f, 11); }
                p = nid; if ((c.coup -= dt) < 0) { c.coup = Al(.5f, 4); c.cap += Al(-70, 70); } c.vit = Vector3.zero;       // looks elsewhere, with a hop
                q = Quaternion.Euler(-26 + 5 * Mathf.Sin(c.humeur * 1.3f), c.cap, 0); c.pli = Mathf.MoveTowards(c.pli, 1, dt * 4); c.amp = Mathf.MoveTowards(c.amp, 0, dt * 4);
            }
            else
            {
                c.reste -= dt; Vector3 x = p - orc; x.y = 0; float r = Mathf.Max(x.magnitude, .1f), pose = 0; x /= r; Vector3 veut;
                if (c.reste > 0) veut = (Vector3.Cross(Vector3.up, x) * c.sens + x * Mathf.Clamp((c.rayon - r) / 6, -1, 1) + Vector3.up * (Mathf.Clamp((c.haut - p.y) / 4, -.6f, .9f) + .16f * Mathf.Sin(c.humeur * .9f))).normalized * 8;
                else
                {
                    if (c.reste + dt > 0 || chasse) { if (!Percher(c, orc, 12, 30, vus)) { c.reste = 3; continue; } nid = Nid(c); }
                    Vector3 v = nid - p; float l = v.magnitude; pose = 1 - Mathf.Clamp01(l / 5); veut = v / Mathf.Max(l, .01f) * Mathf.Min(8, 1 + l * 1.5f) + Vector3.up * (1.2f * Mathf.Clamp01(l / 8)); if (l < .30f) { c.vole = false; c.alerte = -1; c.cap = c.t.eulerAngles.y; }
                }
                Vector3 av = c.vit; c.vit = Vector3.MoveTowards(c.vit, veut, (13 + 12 * pose) * dt); p += c.vit * dt; float effort = Mathf.Clamp01(.28f + c.vit.y * .28f + pose + .55f * Mathf.Sin(c.humeur * .8f + c.phase * .02f)); c.amp = Mathf.MoveTowards(c.amp, Mathf.Lerp(.08f, .95f, effort), dt * 3); c.phase += dt * Mathf.PI * 2 * Mathf.Lerp(2.4f, 5, effort); c.pli = Mathf.MoveTowards(c.pli, 0, dt * 6);
                var cap = Quaternion.LookRotation(c.vit.sqrMagnitude > .01f ? c.vit : c.t.forward); float vire = Vector3.Dot((c.vit - av) / dt, cap * Vector3.right); q = Quaternion.Slerp(c.t.rotation, cap * Quaternion.Euler(-30 * pose, 0, Mathf.Clamp(-vire * 6, -55, 55)), 1 - Mathf.Exp(-dt * 7));
                if (r > LOIN) c.reste = Mathf.Min(c.reste, 0);
            }
            c.t.SetPositionAndRotation(p, q); bloc.SetVector(VOL, new(c.phase, c.amp, c.pli, 0)); c.r.SetPropertyBlock(bloc);
        }
    }
    /// Half a metre of crow, nearly a metre of wings: a body turned on a lathe, a fan for the tail, wings that end in fingers. uv.x: place along the wing, its sign tells the side, 0 on the body.
    static Mesh Corps()
    {
        var P = new List<Vector3>(); var N = new List<Vector3>(); var U = new List<Vector4>(); var T = new List<int>();
        (float z, float y, float r)[] tour = { (.300f, .028f, .001f), (.262f, .036f, .011f), (.222f, .042f, .020f), (.205f, .046f, .036f), (.165f, .050f, .046f), (.120f, .036f, .043f), (.050f, .008f, .066f), (-.040f, 0, .070f), (-.120f, .006f, .050f), (-.190f, .016f, .022f), (-.200f, .018f, .001f) }; const int C = 8;
        for (int i = 0; i < tour.Length; i++) for (int c = 0; c <= C; c++) { float a = c * Mathf.PI * 2 / C; var n = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); P.Add(new Vector3(0, tour[i].y, tour[i].z) + n * tour[i].r); N.Add(n); U.Add(Vector4.zero); if (i < tour.Length - 1 && c < C) { int b = i * (C + 1) + c; T.AddRange(new[] { b, b + 1, b + C + 1, b + 1, b + C + 2, b + C + 1 }); } }
        void Face(Vector3 a, Vector3 b, Vector3 c, float ua, float ub, float uc) { for (int f = 0; f < 2; f++) { int k = P.Count; P.Add(a); P.Add(b); P.Add(c); U.Add(new(ua, 0)); U.Add(new(ub, 0)); U.Add(new(uc, 0)); bool haut = Vector3.Cross(b - a, c - a).y > 0 == (f == 0); for (int j = 0; j < 3; j++) N.Add(haut ? Vector3.up : Vector3.down); T.AddRange(f == 0 ? new[] { k, k + 1, k + 2 } : new[] { k, k + 2, k + 1 }); } }
        for (int i = 0; i < 5; i++) { float a = (i - 2.5f) * .16f, b = a + .16f, m = (a + b) / 2, l = .20f - .012f * Mathf.Abs(i - 2); var o = new Vector3(0, .016f, -.165f); Face(o, o + new Vector3(Mathf.Sin(a), 0, -Mathf.Cos(a)) * l, o + new Vector3(Mathf.Sin(m), 0, -Mathf.Cos(m)) * (l + .022f), 0, 0, 0); Face(o, o + new Vector3(Mathf.Sin(m), 0, -Mathf.Cos(m)) * (l + .022f), o + new Vector3(Mathf.Sin(b), 0, -Mathf.Cos(b)) * l, 0, 0, 0); }
        // wing seen from above: x, leading edge, trailing edge
        (float x, float av, float ar)[] aile = { (.035f, .085f, -.095f), (.120f, .110f, -.110f), (.210f, .125f, -.095f), (.290f, .105f, -.085f), (.345f, .080f, -.060f) }; const float BOUT = .50f;
        foreach (int s in new[] { -1, 1 })
        {
            Vector3 V(float x, float z) => new(s * x, .035f, z); float W(float x) => s * Mathf.Max(.001f, (x - .035f) / (BOUT - .035f));
            for (int i = 0; i < aile.Length - 1; i++) { var a = aile[i]; var b = aile[i + 1]; float m = (a.x + b.x) / 2, zm = (a.ar + b.ar) / 2 - .022f; Face(V(a.x, a.av), V(b.x, b.av), V(b.x, b.ar), W(a.x), W(b.x), W(b.x)); Face(V(a.x, a.av), V(b.x, b.ar), V(a.x, a.ar), W(a.x), W(b.x), W(a.x)); Face(V(a.x, a.ar), V(b.x, b.ar), V(m, zm), W(a.x), W(b.x), W(m)); }
            var f = aile[^1]; for (int i = 0; i < 5; i++) { float u0 = i / 5f, u1 = (i + 1) / 5f, a = Mathf.Lerp(.30f, -1.05f, i / 4f), l = .165f - .018f * Mathf.Abs(i - 1); Vector3 r0 = V(f.x, Mathf.Lerp(f.av, f.ar, u0)), r1 = V(f.x, Mathf.Lerp(f.av, f.ar, u1)), b = (r0 + r1) / 2 + new Vector3(s * Mathf.Cos(a), 0, Mathf.Sin(a)) * l; Face(r0, r1, b, W(f.x), W(f.x), W(Mathf.Abs(b.x))); }
        }
        var m2 = new Mesh { name = "Corbeau" }; m2.SetVertices(P); m2.SetNormals(N); m2.SetUVs(0, U); m2.SetTriangles(T, 0); m2.bounds = new Bounds(Vector3.zero, Vector3.one * 1.1f); return m2;
    }
}
