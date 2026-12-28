using System.Collections.Generic;
using UnityEngine;

/// Footprints and marks of the blade in the ash of act 1, read by Sol.shader. A picture of the 24 m around the orc, written again only when something new has touched the ground; the ash slowly fills it. Asleep everywhere else.
[DefaultExecutionOrder(130)] public class Traces : MonoBehaviour
{
    const int N = 1024, MAX = 16; const float COTE = 24; static readonly int IMAGE = Shader.PropertyToID("_Traces"), OU = Shader.PropertyToID("_TracesV"), AIR = Shader.PropertyToID("_ActeAir");
    RenderTexture a, b; Material m; Transform[] pieds; Traine lame; Vector3 avant; Vector2 centre; float vieux; int n; readonly Vector4[] ou = new Vector4[MAX], force = new Vector4[MAX]; readonly Vector3[] poses = new Vector3[2]; readonly Dictionary<Ecorce, Vector4> pas = new();
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Naitre() { if (Orc.I) new GameObject("Traces").AddComponent<Traces>(); }
    /// Made at launch and drawn once: the first step into the ash is no place to build them.
    void Start()
    {
        if (!Acte1.I) { enabled = false; return; } RenderTexture T() => new(N, N, 0, RenderTextureFormat.R8) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear }; a = T(); b = T(); Graphics.Blit(Texture2D.blackTexture, a); m = new Material(Resources.Load<Shader>("Traces")); lame = FindAnyObjectByType<Traine>(); pieds = System.Array.FindAll(Orc.I.animator.GetComponentsInChildren<Transform>(), t => t.name is "L_foot" or "R_foot"); avant = lame.transform.position; Graphics.Blit(a, b, m);
    }
    void OnDestroy() { Shader.SetGlobalVector(OU, Vector4.zero); if (a) { a.Release(); b.Release(); } }
    void Marquer(Vector3 p, Vector3 q, float large, float creux) { if (n < MAX) { ou[n] = new(p.x, p.z, q.x, q.z); force[n++] = new(large, creux, 0, 0); } }
    void LateUpdate()
    {
        float cendre = Shader.GetGlobalVector(AIR).y; if (cendre < .01f || Time.deltaTime <= 0) { if (cendre < .01f) Shader.SetGlobalVector(OU, Vector4.zero); return; }
        n = 0; var o = Orc.I.transform; float t = Orc.I.Taille; for (int i = 0; i < pieds.Length; i++) { var p = pieds[i].position; if (p.y > .19f * t || (p - poses[i]).sqrMagnitude < .0004f * t * t) continue; poses[i] = p; Vector3 v = pieds[i].up; v.y = 0; v = v.sqrMagnitude > .1f ? v.normalized : o.forward; Marquer(p - o.forward * (.04f * t), p + o.forward * (.20f * t), .105f * t, .46f); }
        var l = lame.transform.position; if (lame.Bas < .28f * t && (l - avant).sqrMagnitude < 9) { if ((l - avant).sqrMagnitude > .0009f * t * t) { Marquer(avant, l, .15f * t, Mathf.Lerp(1, .35f, lame.Bas / (.28f * t))); avant = l; } } else avant = l;      // it scrapes when dragged, and digs a long arc at the bottom of a blow
        foreach (var e in Ecorce.Tous) if (e.Vivant)
        {
            var p = e.transform.position; if ((p - o.position).sqrMagnitude > 120) continue; if (!pas.TryGetValue(e, out var d)) d = new(p.x, p.z, 1, 0); Vector3 v = p - new Vector3(d.x, 0, d.y); v.y = 0; if (v.sqrMagnitude < .30f * e.Ech * e.Ech) { pas[e] = d; continue; }
            if (v.sqrMagnitude < 4) { v.Normalize(); var c = p + new Vector3(v.z, 0, -v.x) * (.13f * d.z * e.Ech); Marquer(c, c + v * (.16f * e.Ech), .075f * e.Ech, .5f); } pas[e] = new(p.x, p.z, -d.z, 0);      // one foot after the other
        }
        bool vieillir = Time.time - vieux > .4f; if (n == 0 && !vieillir) return; if (vieillir) vieux = Time.time;
        Vector2 ici = new(o.position.x, o.position.z); m.SetVector("_Centres", new(ici.x, ici.y, centre.x, centre.y)); centre = ici; m.SetVectorArray("_Ou", ou); m.SetVectorArray("_Force", force); m.SetInt("_N", n); m.SetFloat("_Cote", COTE); m.SetFloat("_Oubli", vieillir ? 1 / 255f : 0); Graphics.Blit(a, b, m); (a, b) = (b, a);
        Shader.SetGlobalTexture(IMAGE, a); Shader.SetGlobalVector(OU, new(ici.x, ici.y, 1 / COTE, 1));
    }
}
