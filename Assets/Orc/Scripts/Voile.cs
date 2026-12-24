using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// Quick heal: a band of ghostly lace winds loosely around a body from the ankles to above the head, pulls tight in a flash while the wounds close, then comes apart into threads and dust. Made to be cast again and again: never more than two bands on one body, a new heal hurries the old one away.
/// Every point is a function of the age of the heal, of the bones and of where the body was a moment ago (the ends trail and whip): nothing is simulated. Any body with the bone names of the orc can be healed.
[DefaultExecutionOrder(90)] public class Voile : MonoBehaviour
{
    public Material dentelle, peau; public ParticleSystem poudre; public Light lampe;
    const int N = 140, C = 7; public const float LARGE = .165f; const float TOURS = 1.75f, MONTE = .42f, SERRE = .47f, LACHE = .50f, DEFAIT = .84f, FIN = 1.62f, EFFILE = .60f;      // points along and across; half width; turns; seconds to climb, before it pulls tight, before it lets go, to come apart; share of the band that is fraying
    static readonly int TETE = Shader.PropertyToID("_Tete"), ONDE = Shader.PropertyToID("_Onde"), FORCE = Shader.PropertyToID("_Force"), QUEUE = Shader.PropertyToID("_Queue"), AXE0 = Shader.PropertyToID("_Axe0"), AXE1 = Shader.PropertyToID("_Axe1"), HELICE = Shader.PropertyToID("_Helice"), AGE = Shader.PropertyToID("_Age");
    static readonly List<Voile> tous = new(); static Voile modele;
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Vider() { tous.Clear(); modele = null; }

    /// Heals this body, for the eyes: there is no life bar yet.
    public static void Soigner(Transform corps)
    {
        if (!modele) modele = Resources.Load<Voile>("Voile"); Voile v = null, vieux = null, dernier = null; float phi = Random.value * 2 * Mathf.PI; int n = 0;
        foreach (var x in tous) if (x.corps == corps) { if (!dernier || x.ne > dernier.ne) dernier = x; if (!x.gameObject.activeSelf) { v = x; continue; } n++; x.presse = true; if (!vieux || x.t > vieux.t) vieux = x; phi = x.phi + Mathf.PI; }
        float sens = dernier ? -dernier.sens : 1; if (!v) { if (n >= 2) v = vieux; else { v = Instantiate(modele); v.Habiller(corps); tous.Add(v); } }
        v.t = v.queue = v.reste = 0; v.presse = false; v.phi = phi; v.sens = sens; v.ne = Time.time; v.avant = corps.position; v.elan = Vector3.zero; v.hn = 0; v.Noter(); v.gameObject.SetActive(true);
    }
    /// Draws one heal in a tiny picture at the start: the graphics card builds its programs now, not in the middle of a fight.
    public static void Preparer(Transform corps, Camera cam) { Soigner(corps); Soigner(corps); foreach (var x in tous) { x.t = .45f; x.Tracer(); x.poudre.Emit(1); } cam.Render(); foreach (var x in tous) { x.poudre.Clear(); x.Cacher(); } }

    // ------------------------------------------------------------------ the body
    Transform corps; readonly List<SkinnedMeshRenderer> coque = new(); (Transform a, Transform b, float r, float max)[] membres; Transform bassin, dos, tete, piedG, piedD, hancheG, hancheD; float taille;
    Mesh m; MeshRenderer bande; MaterialPropertyBlock bb, bp; readonly Vector3[] p = new Vector3[C * N], n = new Vector3[C * N]; readonly Vector4[] u = new Vector4[C * N]; readonly Vector3[] fil = new Vector3[N], dehors = new Vector3[N]; readonly float[] ray = new float[N], tmp = new float[N];
    void Habiller(Transform corps)
    {
        this.corps = corps; var os = corps.GetComponentsInChildren<Transform>(); Transform O(string x) => System.Array.Find(os, y => y.name == x);
        bassin = O("pelvis"); dos = O("spine_03"); tete = O("head"); piedG = O("L_foot"); piedD = O("R_foot"); hancheG = O("L_leg_upper"); hancheD = O("R_leg_upper"); taille = (tete.position.y - corps.position.y) / 1.80f;             // 1 for the orc
        membres = new[] { (piedG, O("L_leg_lower"), .15f, .36f), (piedD, O("R_leg_lower"), .15f, .36f), (O("L_leg_lower"), hancheG, .19f, .33f), (O("R_leg_lower"), hancheD, .19f, .33f), (bassin, O("spine_01"), .34f, 9), (O("spine_01"), dos, .31f, 9), (dos, O("L_arm_upper"), .24f, .62f), (dos, O("R_arm_upper"), .26f, .62f), (O("L_arm_upper"), O("L_arm_lower"), .15f, .46f), (O("R_arm_upper"), O("R_arm_lower"), .17f, .46f), (O("neck"), tete, .20f, 9), (tete, tete, .22f, 9) };
        m = new Mesh { name = "Voile" }; m.MarkDynamic(); var tri = new int[6 * (N - 1) * (C - 1)]; for (int i = 0, k = 0; i < N - 1; i++) for (int j = 0; j < C - 1; j++, k += 6) { int a = C * i + j; tri[k] = a; tri[k + 1] = tri[k + 4] = a + C; tri[k + 2] = tri[k + 3] = a + 1; tri[k + 5] = a + C + 1; } m.vertices = p; m.triangles = tri;
        gameObject.AddComponent<MeshFilter>().sharedMesh = m; bande = gameObject.AddComponent<MeshRenderer>(); bande.sharedMaterial = dentelle; bande.shadowCastingMode = ShadowCastingMode.Off; bande.reflectionProbeUsage = ReflectionProbeUsage.Off; bande.sortingOrder = 2; bb = new(); bp = new();
        // a second skin for the light of the veil and the seams of gold: same mesh, same bones. Hair and blade glow are left out
        foreach (var r in corps.GetComponentsInChildren<SkinnedMeshRenderer>()) if (r.sharedMaterial && r.sharedMaterial.shader.name == "Orc/Solide")
        {
            var c = new GameObject("Soin " + r.name).AddComponent<SkinnedMeshRenderer>(); c.transform.SetParent(r.transform.parent, false); c.transform.SetLocalPositionAndRotation(r.transform.localPosition, r.transform.localRotation); c.transform.localScale = r.transform.localScale;
            c.sharedMesh = r.sharedMesh; c.bones = r.bones; c.rootBone = r.rootBone; c.localBounds = r.localBounds; c.updateWhenOffscreen = true; c.sharedMaterials = System.Array.ConvertAll(r.sharedMaterials, _ => peau); c.shadowCastingMode = ShadowCastingMode.Off; c.receiveShadows = false; c.reflectionProbeUsage = ReflectionProbeUsage.Off; c.sortingOrder = 1; coque.Add(c);
        }
    }
    void OnDestroy() { if (m) Destroy(m); foreach (var c in coque) if (c) Destroy(c.gameObject); }
    void Cacher() { foreach (var c in coque) c.enabled = false; lampe.enabled = false; gameObject.SetActive(false); }

    /// Middle of the body at this height. Around the hips it is the hips, even when the feet are far behind in a lunge.
    Vector3 Axe(float y)
    {
        Vector3 a = (piedG.position + piedD.position) / 2, b = bassin.position, c = dos.position, d = tete.position; Vector3 E(Vector3 q, Vector3 r) => Vector3.LerpUnclamped(q, r, (y - q.y) / Mathf.Max(r.y - q.y, .05f)); var o = y < b.y ? E(a, b) : y < c.y ? E(b, c) : E(c, d); if (y > d.y) o = Vector3.Lerp(o, d, .7f); if (y < b.y) o = Vector3.Lerp(o, b, Pas(b.y - .45f * taille, b.y - .10f * taille, y)); o.y = y; return o;
    }
    /// How far the body reaches from that middle, in that direction: limbs are chains of balls. A limb held far out goes through the band instead of blowing it up into a hoop.
    float Portee(Vector3 o, Vector3 d)
    {
        float best = .16f * taille; foreach (var (a, b, r0, max) in membres) for (int k = 0; k < 5; k++) { var q = Vector3.Lerp(a.position, b.position, k / 4f) - o; float r = r0 * taille, h2 = r * r - q.y * q.y; if (h2 <= 0) continue; float s = q.x * d.x + q.z * d.z, e2 = q.x * q.x + q.z * q.z - s * s; if (e2 < h2) best = Mathf.Max(best, Mathf.Min(s + Mathf.Sqrt(h2 - e2), max * taille)); }
        return best;
    }

    // ------------------------------------------------------------------ the band
    float t, queue, reste, phi, sens = 1, ne, lacet; bool presse; Vector3 avant, elan;
    const int H = 64; readonly Vector4[] passe = new Vector4[H]; readonly float[] quand = new float[H]; int hn;                                                          // hips over the last moments: place, and how far they have turned
    void Noter() { var d = hancheD.position - hancheG.position; float a = Mathf.Atan2(d.z, d.x); lacet = hn == 0 ? a : lacet + Mathf.DeltaAngle(lacet * Mathf.Rad2Deg, a * Mathf.Rad2Deg) * Mathf.Deg2Rad; var b = bassin.position; passe[hn % H] = new Vector4(b.x, b.y, b.z, lacet); quand[hn++ % H] = Time.time; }
    Vector4 Passe(float retard)
    {
        float q = Time.time - retard; int i = hn - 1; for (int k = Mathf.Min(hn, H) - 1; k > 0 && quand[i % H] > q; k--) i--; if (i == hn - 1 || quand[i % H] > q) return passe[i % H]; return Vector4.Lerp(passe[i % H], passe[(i + 1) % H], Mathf.InverseLerp(quand[i % H], quand[(i + 1) % H], q));
    }
    static float Monter(float x) { x = 1 - Mathf.Clamp01(x); return 1 - x * x * x; }                                                    // same curve in VoilePeau.shader
    static float Retard(float s) => .015f + .19f * Pas(.80f, 1, s) + .10f * Pas(.18f, 0, s);                                          // seconds the cloth is late: hardly in the middle, a lot at the ends
    static float Pas(float a, float b, float x) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, x));
    void LateUpdate()
    {
        float dt = Time.deltaTime; if (dt <= 0) return; t += dt; if (t > LACHE || presse) queue += dt * FIN / DEFAIT * (presse ? 2.4f : Mathf.Lerp(.50f, 1.05f, queue)); if (queue >= FIN || !corps) { Cacher(); return; }
        var v = (corps.position - avant) / dt; avant = corps.position; elan = Vector3.Lerp(elan, Vector3.ClampMagnitude(v, 9), 1 - Mathf.Exp(-14 * dt)); if (t >= SERRE && t - dt < SERRE) reste += 60; Noter(); Tracer(); Semer(dt);
    }
    void Tracer()
    {
        float av = Monter(t / MONTE), sol = corps.position.y, y0 = sol + .16f * taille, y1 = tete.position.y + .72f * taille, serre = Pas(SERRE - .08f, SERRE, t), detend = Pas(SERRE, SERRE + .30f, t), om = phi - sens * (2.6f * (1 - Mathf.Exp(-1.6f * t)) + .7f * serre), tour = sens * TOURS * 2 * Mathf.PI, debout = Pas(.70f, .98f, (tete.position.y - sol) / (1.80f * taille)), jeu = (1 - serre) * debout;      // the whole band keeps turning, slower and slower, with a twist when it pulls tight
        float vite = Mathf.Min(elan.magnitude, 8), gire = Mathf.Min(Mathf.Abs(lacet - Passe(.06f).w) / .06f, 14); var ici = (Vector3)passe[(hn - 1) % H]; var cote = Vector3.Cross(Vector3.up, elan).normalized;
        for (int i = 0; i < N; i++) { float s = i / (N - 1f), dw = Passe(Retard(s)).w - lacet, a = om + lacet + 1.5f * (float)System.Math.Tanh(dw / 1.5f) - tour * s; dehors[i] = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); fil[i] = Axe(Mathf.Lerp(y0, y1, s)); ray[i] = Portee(fil[i], dehors[i]); }
        for (int k = 0; k < 14; k++) { for (int i = 0; i < N; i++) tmp[i] = Mathf.Max((ray[Mathf.Max(i - 2, 0)] + ray[Mathf.Max(i - 1, 0)] + ray[i] + ray[Mathf.Min(i + 1, N - 1)] + ray[Mathf.Min(i + 2, N - 1)]) / 5, ray[i] * (k < 10 ? .985f : 0)); System.Array.Copy(tmp, ray, N); }      // the cloth spans the hollows and rests on what sticks out
        for (int i = 0; i < N; i++)
        {
            float s = i / (N - 1f), age = Mathf.Max(t - MONTE * (1 - Mathf.Pow(1 - s, 1 / 3f)), 0), part = Mathf.Clamp01((queue - s) / EFFILE), bout = Pas(.84f, 1, s); float r = (ray[i] + Mathf.Lerp(.045f, .085f, jeu) * taille) * (1 + Mathf.Lerp(.06f, .26f, debout) * Mathf.Exp(-age * 9) + .20f * part * part + .17f * jeu - .06f * serre + .05f * detend) + ((.20f + .08f * Mathf.Sin(t * 7 + s * 9)) * bout + .020f * gire * bout) * taille;
            // the ends are where the body was a moment ago; on the side that faces the wind the cloth stays pressed on the body
            var h = Passe(Retard(s)); var dp = Vector3.ClampMagnitude((Vector3)h - ici, .75f * taille); dp.y *= .5f; float libre = Mathf.Max(Mathf.Clamp01(.4f + .9f * Vector3.Dot(dehors[i], dp.normalized)), Pas(tete.position.y - .05f, tete.position.y + .25f, fil[i].y));
            fil[i] += dehors[i] * r + dp * libre + cote * (.016f * vite * bout * Mathf.Sin(t * 17 - s * 34)) + Vector3.up * (.035f * Mathf.Sin(s * 17 - t * 5) * (1 - .6f * serre) + .22f * part * part + (.05f + .008f * vite) * bout * Mathf.Sin(t * 9 - s * 11));
        }
        float l = 0, mi = 0; for (int i = 1; i < N; i++) { l += Vector3.Distance(fil[i], fil[i - 1]); if (i == N / 2) mi = l; } l = 0;
        for (int i = 0; i < N; i++)
        {
            float s = i / (N - 1f), bout = Pas(.84f, 1, s), part = Mathf.Clamp01((queue - s) / EFFILE); if (i > 0) l += Vector3.Distance(fil[i], fil[i - 1]); var tg = (fil[Mathf.Min(i + 1, N - 1)] - fil[Mathf.Max(i - 1, 0)]).normalized; var g = Vector3.ProjectOnPlane(Vector3.up, tg).normalized;
            g = Quaternion.AngleAxis(9 * Mathf.Sin(s * 14 - t * 4) + 95 * bout * bout * Mathf.Sin(s * 6 + t * 3) + 60 * part * Mathf.Sin(s * 21), tg) * g; var no = Vector3.Cross(g, tg); if (Vector3.Dot(no, dehors[i]) < 0) no = -no;
            float h = LARGE * taille * Mathf.Sqrt(Mathf.Clamp01((av - s) / .10f)) * (1 - .72f * bout) * Mathf.Lerp(.45f, 1, Mathf.Clamp01(s / .08f));                 // pointed at both ends
            for (int j = 0; j < C; j++) { float c = j * 2f / (C - 1) - 1; int a = C * i + j; float pli = .026f * Mathf.Sin(l * 10 + c * 1.6f - t * 6) + .013f * Mathf.Sin(l * 27 - c * 2.4f + t * 3); p[a] = fil[i] + g * (h * c) + no * ((pli + .024f * (1 - c * c) + (c < 0 ? .035f * c * c : 0)) * taille); u[a] = new Vector4((l - mi) / taille, c, s, part); }
        }
        for (int i = 0; i < N; i++) for (int j = 0; j < C; j++) { var x = p[C * Mathf.Min(i + 1, N - 1) + j] - p[C * Mathf.Max(i - 1, 0) + j]; var y = p[C * i + Mathf.Min(j + 1, C - 1)] - p[C * i + Mathf.Max(j - 1, 0)]; n[C * i + j] = Vector3.Cross(x, y).normalized; }
        transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); m.SetVertices(p); m.SetNormals(n); m.SetUVs(0, u); m.bounds = new Bounds(corps.position + Vector3.up, Vector3.one * 8);
        float force = Pas(0, .08f, t) * (1 + 1.1f * Mathf.Exp(-Mathf.Pow((t - SERRE) / .07f, 2))), onde = Mathf.InverseLerp(SERRE - .06f, SERRE + .12f, t) * 1.6f - .3f; bb.SetFloat(TETE, av); bb.SetFloat(ONDE, onde); bb.SetFloat(FORCE, force); bande.SetPropertyBlock(bb);
        bp.SetVector(AXE0, Axe(y0)); bp.SetVector(AXE1, Axe(y1)); bp.SetVector(HELICE, new Vector4(om + lacet, -tour, LARGE * taille, MONTE)); bp.SetFloat(TETE, av); bp.SetFloat(QUEUE, queue); bp.SetFloat(AGE, t); bp.SetFloat(FORCE, force * (1 - Pas(FIN * .55f, FIN, queue))); foreach (var c in coque) { c.enabled = true; c.SetPropertyBlock(bp); }
        int iTete = Mathf.Min((int)(av * (N - 1)), N - 1); lampe.enabled = true; lampe.transform.position = fil[iTete] + dehors[iTete] * .25f; lampe.intensity = .8f * force * Pas(.45f, .85f, av) * (1 - Pas(.45f, .95f, t)) * (presse ? 1 - Mathf.Clamp01(queue) : 1);
    }
    static readonly Color PERLE = new(.56f, .55f, 1), OR = new(1, .60f, .20f);
    void Semer(float dt)
    {
        float av = Monter(t / MONTE); reste += dt * (av < .995f ? 480 : queue > 0 && queue < 1.35f ? 420 : 40); var e = new ParticleSystem.EmitParams();
        for (; reste >= 1; reste--)
        {
            bool tisse = av < .995f; float s = tisse ? av - Random.value * .05f : queue > 0 ? queue - .15f - Random.value * .35f : Random.value; int i = Mathf.Clamp((int)(s * (N - 1)), 1, N - 1); if (s < 0 && !tisse) continue; bool or = Random.value < .22f && s is > .3f and < .85f; var tg = (fil[i] - fil[i - 1]).normalized;
            e.position = fil[i] + Vector3.up * Random.Range(-LARGE, LARGE) * taille - (or ? dehors[i] * .06f : Vector3.zero); e.velocity = elan * .35f + (tisse ? tg * Random.Range(.1f, .9f) - Vector3.up * .25f : Vector3.up * Random.Range(.15f, .9f)) + dehors[i] * (!tisse && queue <= .02f ? Random.Range(.4f, 1.5f) : Random.Range(-.05f, .35f)) + Random.insideUnitSphere * .18f;
            e.startLifetime = Random.Range(.35f, 1.05f); e.startSize = Random.Range(.007f, .017f) * (Random.value < .06f ? 1.9f : 1); e.startColor = or ? OR : PERLE; poudre.Emit(e, 1);
        }
    }
}
