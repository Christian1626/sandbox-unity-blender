using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// Ripples of the black lake and of the puddles: a small simulation on the graphics card, 32 m around the orc, that Sol.shader reads. Only what touches the water moves it: each foot that sinks, slides or comes out, the blade that scrapes, a blow on the ground, a body that falls, a rare drop. The waves then live on their own where they were born: they cross, bend over the uneven bed and bounce off the trunks.
/// Sixty steps a second whatever the frame rate. Asleep when nothing has touched the water for a while, and in the ash, where there is none.
[DefaultExecutionOrder(130)] public class Ondes : MonoBehaviour
{
    const int N = 768, MAX = 256; const float COTE = 32, MAILLE = COTE / N, PAS = 1 / 60f, CALME = 9; const int SILLON = 100, COUP = 200;
    static readonly int PENTE = Shader.PropertyToID("_Ondes"), OU = Shader.PropertyToID("_OndesV"), ETAT = Shader.PropertyToID("_OndesEtat"), COIN = Shader.PropertyToID("_OndesCoin"), GLISSE = Shader.PropertyToID("_OndesGlisse"), PART = Shader.PropertyToID("_OndesPart"), AIR = Shader.PropertyToID("_ActeAir"), SOUFFLE = Shader.PropertyToID("_BrumeSouffle");
    /// A foot, where it was at the last step and how deep.
    class Pied { public Transform talon, pointe; public Vector3 ou; public float fond; public bool connu; }
    RenderTexture a, b, pente; Material m; CommandBuffer ordres; Pied[] orc, veuve; Traine lame; Vector3 lameOu; readonly Dictionary<Ecorce, Pied[]> pieds = new(); readonly HashSet<Ecorce> debout = new(); readonly List<(float t, Vector3 p, float r, float h)> futurs = new();
    readonly Vector4[] ou = new Vector4[MAX], quoi = new Vector4[MAX], obstacles = new Vector4[MAX]; int n; Vector2Int coin; bool eveil; float reste, touche = -99, goutte, souffle;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Naitre() { if (Orc.I) new GameObject("Ondes").AddComponent<Ondes>(); }
    /// Something comes up through the water, or drops in it: a ring of radius r, h deep.
    public static void Percer(Vector3 p, float r, float h) { if (moi) moi.futurs.Add((0, p, r, h)); } static Ondes moi;
    /// Made at launch and run once: the first step into the lake is no place to build it.
    void Start()
    {
        moi = this;         RenderTexture T(RenderTextureFormat f, FilterMode q) => new(N, N, 0, f, RenderTextureReadWrite.Linear) { name = "Ondes", filterMode = q, wrapMode = TextureWrapMode.Clamp }; a = T(RenderTextureFormat.ARGBHalf, FilterMode.Point); b = T(RenderTextureFormat.ARGBHalf, FilterMode.Point); pente = T(RenderTextureFormat.RGHalf, FilterMode.Bilinear);
        m = new Material(Resources.Load<Shader>("Ondes")); m.SetTexture("_Bruit", Arene.I.decor[0].sharedMaterial.GetTexture("_Bruit")); ordres = new CommandBuffer { name = "Ondes" }; orc = Pieds(Orc.I.animator); lame = FindAnyObjectByType<Traine>(); Ajouter(Vector3.zero, Vector3.zero, .1f, 0, 0, 0); Avancer(1);
    }
    void OnDestroy() { Shader.SetGlobalVector(OU, Vector4.zero); if (!a) return; a.Release(); b.Release(); pente.Release(); ordres.Release(); }
    static Pied[] Pieds(Animator a) => Pieds(a.GetComponentsInChildren<Transform>(true), "L_foot", "L_toe", "R_foot", "R_toe");
    static Pied[] Pieds(Transform[] os, params string[] noms) { Transform Os(string x) => System.Array.Find(os, t => t.name == x); return new[] { new Pied { talon = Os(noms[0]), pointe = Os(noms[1]) }, new Pied { talon = Os(noms[2]), pointe = Os(noms[3]) } }; }

    // ------------------------------------------------------------------ what touches the water
    void Ajouter(Vector3 p, Vector3 q, float r, float avant, float maintenant, float sens) { if (n < MAX) { ou[n] = new(p.x, p.z, q.x, q.z); quoi[n++] = new(r, avant, maintenant, sens); } }
    void Fouler(Pied p, float r, float creux, float taille)
    {
        Vector3 t = p.talon.position, q = p.pointe.position, c = (t + q) / 2; float f = creux * (1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.05f, .14f, q.y / taille))); c.y = 0; float d = (c - p.ou).sqrMagnitude;
        if (p.connu && d < 4 && (f > 0 || p.fond > 0) && (d > 1e-6f || Mathf.Abs(f - p.fond) > 1e-4f)) Ajouter(p.ou, c, r, p.fond, f, Mathf.Atan2(q.x - t.x, q.z - t.z)); p.ou = c; p.fond = f; p.connu = true;
    }
    void Toucher(float dt, bool lac)
    {
        var o = Orc.I.transform.position; float taille = Orc.I.Taille, foule = .036f * Mathf.Lerp(1, .5f, debout.Count / 60f); foreach (var p in Orc.I.veuve ? veuve ??= Pieds(Orc.I.veuve.animator) : orc) Fouler(p, .12f * taille, .06f * taille, taille);
        foreach (var e in Ecorce.Tous)              // a crowd treads more softly, or the lake turns into a sea
        {
            var p = e.transform.position; bool la = e.Vivant && (p - o).sqrMagnitude < 240; if (la && debout.Add(e)) { if (!pieds.ContainsKey(e)) pieds[e] = e.rodeur ? Pieds(e.peau.bones, "main_L", "doigt1_L", "main_R", "doigt1_R") : Pieds(e.peau.bones, "pied_L", "orteils_L", "pied_R", "orteils_R"); foreach (var x in pieds[e]) x.connu = false; }
            if (la) foreach (var x in pieds[e]) Fouler(x, .09f * Mathf.Max(e.Ech, .7f), foule * e.Ech, e.Ech); else if (debout.Remove(e) && !e.Vivant) for (int i = 0; i < 4; i++) futurs.Add((Time.time + .25f + .13f * i, p + new Vector3(Random.Range(-.6f, .6f), 0, Random.Range(-.6f, .6f)) * e.Ech, Random.Range(.12f, .26f) * Mathf.Max(e.Ech, .6f), .035f * e.Ech));      // its pieces, as they come down
        }
        var l = lame.transform.position; float v = (l - lameOu).magnitude / dt; if (lame.isActiveAndEnabled && lame.Bas < .10f && v > .3f && v < 60) Ajouter(lameOu, l, .075f, 0, .02f * Mathf.Clamp01(v / 2) * (1 - Mathf.Clamp01(lame.Bas / .10f)), SILLON); lameOu = l;
        var s = Shader.GetGlobalVector(SOUFFLE); if (s.w > souffle + .3f) Ajouter(default, new(s.x, 0, s.y), .75f, 0, .10f, COUP); souffle = s.w;                      // slam or shout
        if (lac && Time.time > goutte) { goutte = Time.time + Random.Range(.5f, 2.2f); futurs.Add((0, o + new Vector3(Random.Range(-9f, 9f), 0, Random.Range(-9f, 9f)), .09f, .03f)); }
        for (int i = futurs.Count - 1; i >= 0; i--) if (Time.time >= futurs[i].t) { Ajouter(default, futurs[i].p, futurs[i].r, 0, futurs[i].h, COUP); futurs.RemoveAt(i); }
    }

    // ------------------------------------------------------------------ the water itself
    void LateUpdate()
    {
        float dt = Time.deltaTime; if (dt <= 0) return; var air = Shader.GetGlobalVector(AIR); if (air.y > .98f) { Dormir(); return; }
        reste += dt; int pas = (int)(reste / PAS); reste -= pas * PAS; pas = Mathf.Min(pas, 4); n = 0; if (pas > 0) Toucher(pas * PAS, air.x > .5f); if (n > 0) touche = Time.time; if (Time.time - touche > CALME) Dormir(); else Avancer(pas);
    }
    void Dormir() { if (eveil) Shader.SetGlobalVector(OU, Vector4.zero); eveil = false; }
    /// The picture follows him by whole texels, so the water stays where it is.
    void Avancer(int pas)
    {
        ordres.Clear(); if (pas > 0)
        {
            var o = Orc.I.transform.position; var ici = new Vector2Int(Mathf.RoundToInt(o.x / MAILLE) - N / 2, Mathf.RoundToInt(o.z / MAILLE) - N / 2); var d = ici - coin; coin = ici; int k = 0; if (Acte1.I && (!eveil || d != Vector2Int.zero)) { foreach (var x in Acte1.I.Obstacles) if (k < MAX && (x.x - o.x) * (x.x - o.x) + (x.y - o.z) * (x.y - o.z) < 600) obstacles[k++] = x; m.SetVectorArray("_Obstacles", obstacles); }
            m.SetVectorArray("_Ou", ou); m.SetVectorArray("_Quoi", quoi); ordres.SetGlobalVector(COIN, new(coin.x * MAILLE, coin.y * MAILLE, MAILLE)); for (int i = 0; i < pas; i++)
            {
                ordres.SetGlobalVector(GLISSE, i == 0 ? new(d.x, d.y, eveil ? 0 : 1, k) : Vector4.zero); ordres.SetGlobalVector(PART, new((float)i / pas, (i + 1f) / pas)); ordres.SetGlobalTexture(ETAT, a); ordres.SetRenderTarget(b, RenderBufferLoadAction.DontCare, RenderBufferStoreAction.Store); ordres.DrawProcedural(Matrix4x4.identity, m, 0, MeshTopology.Triangles, 3); if (n > 0) ordres.DrawProcedural(Matrix4x4.identity, m, 1, MeshTopology.Triangles, 6 * n); (a, b) = (b, a);
            }
            eveil = true;
        }
        ordres.SetGlobalVector(PART, new(0, 1, 1 - reste / PAS)); ordres.SetGlobalTexture(ETAT, a); ordres.SetRenderTarget(pente, RenderBufferLoadAction.DontCare, RenderBufferStoreAction.Store); ordres.DrawProcedural(Matrix4x4.identity, m, 2, MeshTopology.Triangles, 3); Graphics.ExecuteCommandBuffer(ordres);
        Shader.SetGlobalTexture(PENTE, pente); Shader.SetGlobalVector(OU, new(coin.x * MAILLE, coin.y * MAILLE, 1 / COTE, 1));
    }
}
