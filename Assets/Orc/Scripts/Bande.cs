using UnityEngine;

/// The strip of red cloth the orc throws at a monster: it flies in a wave, winds around the place its magic comes from, pulls the head, then stays there as a gag and burns away. Every point is a function of the time since the throw: nothing is simulated.
public class Bande : MonoBehaviour
{
    const int LIEN = 72, TOURS = 76, N = LIEN + TOURS, C = 5; const float LARGE = .15f, NB = 3.6f, ENROULE = .20f, TIRE = .16f;   // half width, turns, seconds to wind and to pull
    readonly Vector3[] p = new Vector3[N], w = new Vector3[N], v = new Vector3[C * N], n = new Vector3[C * N], u = new Vector3[C * N]; Mesh m; MeshRenderer r; MaterialPropertyBlock b;
    Transform main; Ecorce cible; float t, vol, duree, cote, brule, ech = 1; bool prise; Vector3 depart; System.Action<Ecorce> aLaPrise;
    static readonly int BR = Shader.PropertyToID("_Brulure"), TETE = Shader.PropertyToID("_Tete"), FORCE = Shader.PropertyToID("_Force");

    public static Bande Creer(Material x)
    {
        var g = new GameObject("Bande"); var b = g.AddComponent<Bande>(); g.AddComponent<MeshFilter>().sharedMesh = b.m = new Mesh { name = "Bande" }; b.m.MarkDynamic(); b.r = g.AddComponent<MeshRenderer>(); b.r.sharedMaterial = x; b.r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; b.r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; b.b = new();
        var t = new int[6 * (N - 1) * (C - 1)]; for (int i = 0, k = 0; i < N - 1; i++) for (int j = 0; j < C - 1; j++, k += 6) { int a = C * i + j; t[k] = a; t[k + 1] = t[k + 4] = a + C; t[k + 2] = t[k + 3] = a + 1; t[k + 5] = a + C + 1; } b.m.vertices = b.v; b.m.normals = b.n; b.m.SetUVs(0, b.u); b.m.triangles = t; g.SetActive(false); return b;
    }
    public bool Libre => !gameObject.activeSelf;
    /// duree: how long the gag holds. prise: called when the strip closes on its target.
    public void Lancer(Transform main, Ecorce cible, float duree, System.Action<Ecorce> prise)
    {
        this.main = main; this.cible = cible; this.duree = duree; ech = Orc.I.sorts.Ech; aLaPrise = prise; this.prise = false; t = brule = 0; cote = Random.value < .5f ? -1 : 1; vol = Mathf.Clamp(Vector3.Distance(main.position, cible.Source) / (42 * ech), .10f, .30f); gameObject.SetActive(true);
    }
    void LateUpdate()
    {
        t += Time.deltaTime; bool mort = !cible.Vivant || !cible.isActiveAndEnabled; if (!prise && !mort && t >= vol) { prise = true; aLaPrise(cible); }
        float e = Mathf.Clamp01((t - vol) / ENROULE), lache = Mathf.Clamp01((t - vol - ENROULE - TIRE) / .30f); if (mort || t > vol + duree) brule += Time.deltaTime / .55f; if (brule >= 1) { gameObject.SetActive(false); return; }
        if (!mort) { transform.position = cible.Source; transform.rotation = cible.SourceSens; }                // a dead target leaves the gag where it was, burning
        Tracer(main ? main.position : transform.position, transform.position, transform.rotation, cible.SourceRayon, e, lache);
        if (!mort && t < vol + ENROULE + TIRE && Time.deltaTime > 0) for (int i = 0; i < 3; i++) { int k = Random.Range(4, t < vol ? LIEN : N); Orc.I.sorts.Escarbiller(p[k], (Vector3.up * .4f + Random.insideUnitSphere * 1.2f) * ech, 1); }      // it sheds embers while it moves
        b.SetFloat(BR, brule); b.SetFloat(TETE, 1.01f); b.SetFloat(FORCE, 1 + 1.2f * (1 - Mathf.Clamp01((t - vol) / .5f))); r.SetPropertyBlock(b);
    }
    /// e: how much is wound, 0 to 1. lache: the hand has let go, the loose end falls back to the monster.
    void Tracer(Vector3 a, Vector3 c, Quaternion q, float rayon, float e, float lache)
    {
        float av = Mathf.Clamp01(t / vol), mou = 1 - Mathf.SmoothStep(0, 1, e * 1.6f); Vector3 d = c - a, f = d.normalized, x = Vector3.Cross(Vector3.up, f).normalized, y = Vector3.Cross(f, x); float L = d.magnitude;
        Vector3 Tour(float s) { float an = s * NB * 2 * Mathf.PI, g = rayon * (1.06f + .05f * Mathf.Sin(s * 41)); return c + q * new Vector3(Mathf.Cos(an) * g * .80f * cote, Mathf.Sin(an) * g, (.5f - s) * rayon * 1.7f + .03f * Mathf.Sin(an * 1.7f)); }
        // the loose end: hangs from the first turn and floats, once the hand has let go
        Vector3 t0 = Tour(0); float temps = Time.time; Vector3 Pendre(float s) => t0 + ech * (new Vector3(Mathf.Sin(temps * 5.3f + s * 5) * .20f * s, 0, Mathf.Cos(temps * 4.1f + s * 4) * .14f * s) + (Vector3.down * .62f + (transform.rotation * Vector3.left) * (.42f * cote) + (a - c).normalized * .30f) * s * 1.35f);
        for (int i = 0; i < LIEN; i++)
        {
            float s = i / (LIEN - 1f), o = s * av, bosse = Mathf.Sin(o * Mathf.PI); var ici = a + d * o + x * (cote * bosse * L * .16f * (1 - av * .6f) * (mou * .8f + .02f)) + Vector3.up * (bosse * L * .15f * (.25f + .75f * mou)) + (x * Mathf.Sin(o * 13 - t * 46) + y * Mathf.Cos(o * 11 - t * 39)) * ((.05f + .28f * bosse) * ech) * mou * Mathf.Lerp(.4f, 1, 1 - s * av);
            var fin = Vector3.Lerp(a, t0, s) + (x * (Mathf.Sin(s * 21 + t * 70) * .03f * ech) + y * (.02f * ech * Mathf.Sin(s * 16 - t * 90)) + Vector3.up * (L * .035f)) * Mathf.Sin(s * Mathf.PI); ici = Vector3.Lerp(ici, fin, 1 - mou);              // pulled tight, it hums
            p[i] = lache <= 0 ? ici : Vector3.Lerp(ici, Pendre(1 - s), Mathf.SmoothStep(0, 1, Mathf.Clamp01(lache * 1.8f - (.8f * s)))); float tw = 2.6f * Mathf.Sin(s * 5 - t * 17) * mou + (1 - mou) * s * 2.2f + lache * Mathf.Sin(s * 4 + temps * 3) * .5f; w[i] = Quaternion.AngleAxis(tw * Mathf.Rad2Deg, f) * y;
        }
        for (int i = 0; i < TOURS; i++) { float s = (i + 1) / (float)TOURS; p[LIEN + i] = e <= 0 ? p[LIEN - 1] : Tour(Mathf.Min(s, e)); w[LIEN + i] = Quaternion.AngleAxis(16 * Mathf.Sin(s * 23), q * Vector3.right) * (q * Vector3.forward); }
        float l = 0; for (int i = 0; i < N; i++)
        {
            var tg = (p[Mathf.Min(i + 1, N - 1)] - p[Mathf.Max(i - 1, 0)]); if (i > 0) l += Vector3.Distance(p[i], p[i - 1]); tg = tg.sqrMagnitude < 1e-8f ? f : tg.normalized; var g = Vector3.ProjectOnPlane(w[i], tg).normalized; float h = LARGE * ech * (i < LIEN ? 1 : .82f); var no = Vector3.Cross(tg, g);
            float k = 1 - i / (N - 1f), creux = ech * (i < LIEN ? .045f * Mathf.Sin(l / ech * 4.6f + t * 9) : -.022f);                       // the cloth is never flat across
            for (int c0 = 0; c0 < C; c0++) { float cy = c0 * 2f / (C - 1) - 1; int a0 = C * i + c0; v[a0] = p[i] + g * (h * cy) + no * (creux * (1 - cy * cy)); n[a0] = (no * h + g * (2 * creux * cy)).normalized; u[a0] = new(l / ech, cy, k); }                                    // torn end in the hand of the orc: it is the one that will hang
        }
        var m0 = transform.worldToLocalMatrix; for (int i = 0; i < C * N; i++) { v[i] = m0.MultiplyPoint3x4(v[i]); n[i] = m0.MultiplyVector(n[i]); } m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, u); m.bounds = new Bounds(Vector3.zero, Vector3.one * 60);
    }
}
