using UnityEngine;

/// Where the dragged blade scrapes the floor: glowing groove, sparks, chips of stone, dust and light. Everything follows the lowest point of the blade and its real speed, so it also answers to turns on the spot and to the end of the slam.
[DefaultExecutionOrder(50)] public class Traine : MonoBehaviour
{
    public Transform main; public Vector3[] bords; public MeshFilter sillon; public ParticleSystem coeur, etincelles, gravier, poudre; public Light lampe;      // bords: points of the blade in the frame of the hand
    Vector3 avant, sens = Vector3.forward; float T = 1; float[] poids; Vector3[] points; static readonly int FEU = Shader.PropertyToID("_BrumeTraine");
    /// 0 still, 1 full run. Lowest blade point, metres.
    public float Force { get; private set; } public float Bas { get; private set; }
    // groove: a ribbon in a ring buffer. Every point keeps its time of birth and its strength, the shader cools it down
    const int N = 700; const float PAS = .07f, LARGE = .17f; readonly Vector3[] v = new Vector3[2 * N]; readonly Vector4[] u = new Vector4[2 * N]; Mesh ruban; int tete; Vector3 dernier; bool trace;
    void Awake()
    {
        points = new Vector3[bords.Length]; for (int i = 0; i < 2 * N; i++) u[i] = new Vector4(-99, 0, 0, 0); var t = new int[6 * N]; for (int i = 0; i < N; i++) { int a = 2 * i, b = 2 * ((i + 1) % N), k = 6 * i; t[k] = a; t[k + 1] = t[k + 4] = b; t[k + 2] = t[k + 3] = a + 1; t[k + 5] = b + 1; }
        ruban = new Mesh { name = "Sillon", vertices = v, triangles = t, bounds = new Bounds(Vector3.zero, Vector3.one * 60) }; ruban.MarkDynamic(); sillon.sharedMesh = ruban;
    }
    void Poser(Vector3 p, float force, float ne)
    {
        var c = new Vector3(sens.z, 0, -sens.x) * (LARGE * T); v[2 * tete] = p - c; v[2 * tete + 1] = p + c; u[2 * tete] = new Vector4(ne, -1, force); u[2 * tete + 1] = new Vector4(ne, 1, force);
    }
    void Tracer(Vector3 p, bool actif)
    {
        float t = Time.timeSinceLevelLoad; void Suivant(float f, float ne) { tete = (tete + 1) % N; Poser(p, f, ne); }
        if (actif && !trace) { Suivant(0, t); Suivant(Force, t); dernier = p; } else if (actif && (p - dernier).sqrMagnitude > PAS * PAS * T * T) { Poser(p, Force, t); Suivant(Force, t); dernier = p; } else if (actif) Poser(p, Force, t); else if (trace) Poser(p, 0, t); else return;
        trace = actif; int garde = tete; Suivant(0, -99); tete = garde; ruban.SetVertices(v); ruban.bounds = new Bounds(p, Vector3.one * 60); ruban.SetUVs(0, u);                                              // the point after the head closes the ring, invisible
    }
    void OnDisable() => Shader.SetGlobalVector(FEU, Vector4.zero);
    void Lire() { Bas = 1e9f; for (int i = 0; i < bords.Length; i++) { points[i] = main.TransformPoint(bords[i]); Bas = Mathf.Min(Bas, points[i].y); } }
    /// Halfway between two poses the blend lifts the blade or pushes it through the floor: the wrist puts it back, as in the animations. The blows and the whirlwind are left alone: the slam must bite, the whirlwind holds the blade out.
    void Relever()
    {
        const float SOL = -.004f; float geste = Mathf.Max(Orc.I.Poids, Orc.I.sorts.tornade.Poids, Orc.I.sorts.salve.Poids, Orc.I.sorts.acier.Geste); if (geste >= 1) return; Vector3 w = main.position, axe = Vector3.Cross(points[points.Length / 2] - w, Vector3.up).normalized; float a = -50, b = 80;
        for (int k = 0; k < 14; k++) { float m = (a + b) / 2, c = Mathf.Cos(m * Mathf.Deg2Rad), s = Mathf.Sin(m * Mathf.Deg2Rad), y = 1e9f; foreach (var q in points) { var r = q - w; y = Mathf.Min(y, w.y + r.y * c + (axe.z * r.x - axe.x * r.z) * s); } if (y < SOL) a = m; else b = m; }
        if (b < 0) b *= Mathf.SmoothStep(1, 0, geste);                                     // after a blow, it comes down with the end of the gesture
        main.rotation = Quaternion.AngleAxis(b, axe) * main.rotation; Lire();
    }
    /// Sparks, chips, dust and light are for a blade of this size.
    void Grandir(float t)
    {
        var l = new[] { coeur, etincelles, gravier, poudre }; poids ??= System.Array.ConvertAll(l, p => p.main.gravityModifierMultiplier); T = t; for (int i = 0; i < l.Length; i++) { l[i].transform.localScale = Vector3.one * T; var m = l[i].main; m.gravityModifierMultiplier = poids[i] * T; } lampe.range = 4.5f * T;
    }
    void LateUpdate()
    {
        float dt = Time.deltaTime; if (dt <= 0) return; if (T != Orc.I.Taille) Grandir(Orc.I.Taille); Lire(); Relever();
        Vector3 p = Vector3.zero; float s = 0; foreach (var q in points) { float w = Mathf.Max(0, .025f * T - q.y + Bas); p += q * w; s += w; } p /= s;                 // mean of the points that touch: no jump from one vertex to the next
        var d = p - avant; d.y = 0; avant = p; float v = d.magnitude / dt; bool touche = Bas < .045f * T && Bas > -.06f * T && v < 30;
        Force = Mathf.MoveTowards(Force, touche ? Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.4f, 5, v / Orc.I.Allure)) : 0, dt * 9); if (v > .3f) sens = Vector3.Slerp(sens, d / (v * dt), 1 - Mathf.Exp(-dt * 14));
        Orc.I.sons.Frotter(touche && !Orc.I.Frappe ? Force : 0);
        p.y = .014f * Mathf.Min(T, 1); transform.SetPositionAndRotation(p, Quaternion.LookRotation(Vector3.up, sens)); Tracer(p, touche && Force > .05f);
        float f = Mathf.PerlinNoise(Time.time * 13, .3f), g = Mathf.PerlinNoise(Time.time * 31, 7.7f); etincelles.transform.rotation = Quaternion.LookRotation(Vector3.up * .75f - sens * .65f, sens);
        static void Debit(ParticleSystem ps, float x) { var e = ps.emission; e.rateOverTime = x; }
        Debit(coeur, Force > .05f ? 45 : 0); Debit(etincelles, 420 * Force * (.25f + 1.5f * f * f)); Debit(gravier, 55 * Force * f); Debit(poudre, Force > .02f ? 8 + 62 * Force : 0);
        float e = Force * (.55f + .9f * g); lampe.intensity = 3.2f * e * T * T; lampe.enabled = e > .02f; Shader.SetGlobalVector(FEU, new Vector4(p.x, .25f * T, p.z, .05f * e * T));
    }
}
