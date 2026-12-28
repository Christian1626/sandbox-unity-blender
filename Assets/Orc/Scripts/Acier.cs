using System.Collections.Generic;
using UnityEngine;

/// The giant steel of the orc (key 6, held). His sword goes behind him and grows in three jolts, from 2 to 9 m: it falls to the floor and crushes the slabs under its weight. Let go, it passes over his head and comes down in front, edge first, sinks into the stone and leaves a gash of its own shape.
/// By level (Partie.Palier): one jolt, two, three; only the last one splits the floor in front. The blow is worth as much as the blade is long.
/// The gesture is a clip, Acier.fbx. The big blade is a mesh of its own, cut on the outline of the real one: at its smallest it covers it exactly. The wrist sets the slope, so that a blade of any length touches the floor. No flame anywhere: ember only on the edge and in the cracks.
/// Sorts calls Avancer before the orc takes his pose, Dessiner once it is taken.
public class Acier : MonoBehaviour
{
    /// Video frames of the clip: behind him, bottom of the stance, off the floor, overhead, impact, he pulls it out, he may walk away, end.
    public const float SORTIE = 84, FIN = 100; const float ARME = 8, FOND = 50, LEVE = 54, HAUT = 61, CHOC = 68, TIRE = 80;
    /// Seconds: full size, then he strikes on his own; the shortest hold still gets the first jolt.
    const float PLEIN = 1.45f, TROP = .7f, COURT = .34f; static readonly float[] SECOUSSE = { .10f, .66f, 1.25f }, PART = { .30f, .32f, .38f }; const int DALLES = 104, COLONNES = 72, RANGS = 7;
    Orc orc; Donnees d; Sorts sorts; Transform main; MeshRenderer lame, voile; Mesh toile; MaterialPropertyBlock bloc; Light lampe; float tc, g, onde = 9, reste; bool lache, plante; int pousses, niv = 3; float Bute => SECOUSSE[niv - 1] + .22f;
    static readonly int CHALEUR = Shader.PropertyToID("_Chaleur"), TETE = Shader.PropertyToID("_Tete");

    /// He holds or strikes: a claw shakes him but does not stop him (Orc.Encaisser).
    public bool Tient { get; private set; } public float Poids { get; private set; } public float V { get; private set; }
    /// The key is still down.
    [System.NonSerialized] public bool Tenu;
    float Ech => sorts.Ech;                 // every length here is that of an orc of full size: times this, metres of the world
    /// Metres walked during this picture; degrees per second he may turn: none while the blade is stuck in the floor.
    public float Pas { get; private set; } public float Vire => plante && V < LEVE || V > 64 ? 0 : 600;
    /// Room for the camera: how far back and up, metres aside, metres ahead.
    public Vector3 Cadre => !Tient || V > TIRE + 4 ? Vector3.zero : V < LEVE ? new(Mathf.Clamp01(.35f + g), 1.5f * g, -.4f * g) : new(1.1f, 0, 3.6f * g);
    /// Degrees the camera walks round to his right for the strike, to see the blade from the side.
    public float Lacet => Tient && V > LEVE && V < FIN - 2 ? 42 * Mathf.Clamp01(.45f + tour) : 0; float tour;
    /// Until then his sword is held by the clip alone; after, Traine lays it back on the floor.
    public float Geste => Poids * (1 - Mathf.InverseLerp(88, 92, V));
    /// Place and strength of the glow in the mist.
    public Vector4 Feu { get; private set; }
    /// Length of the blade, and for the test bench: lowest point of its edge, and the angle between the way it moves and the way the edge looks.
    public float Long => Mathf.Lerp(d.acierLong * d.acierEchelle.z, d.acierLong, g); public string Etat => $"V={V:0.0} lame {Long:0.0} m, bas {bas:0.00}, tranchant a {ecart:0} deg, poignet {poignet:0}"; float bas, ecart, poignet;

    public void Preparer(Orc o, Sorts s, Camera cam)
    {
        orc = o; sorts = s; d = o.donnees; bloc = new(); main = FindAnyObjectByType<Traine>().main; lame = Tornade.Objet("Lame geante", d.acierLame, d.acierMatiere, 0); lame.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
        toile = new Mesh { name = "Voile de la lame", bounds = new Bounds(Vector3.zero, Vector3.one * 60) }; toile.MarkDynamic(); for (int i = 0; i < u.Length; i++) u[i] = new(0, -99, 0, 0); var t = new List<int>(); for (int i = 0; i < COLONNES; i++) for (int k = 0; k < RANGS - 1; k++) { int a = i * RANGS + k, b = (i + 1) % COLONNES * RANGS + k; t.AddRange(new[] { a, b, a + 1, a + 1, b, b + 1 }); }
        toile.vertices = v; toile.SetUVs(0, u); toile.SetTriangles(t, 0); voile = Tornade.Objet("Voile de la lame", toile, d.acierTraine, 305);
        lampe = new GameObject("Lumiere de l'acier").AddComponent<Light>(); lampe.type = LightType.Point; lampe.color = new Color(1, .40f, .12f); lampe.range = 10; lampe.enabled = false;
        dalles = new Transform[DALLES]; dalleP = new Vector3[DALLES]; dalleR = new Quaternion[DALLES]; dalleT = new float[DALLES]; dalleD = new float[DALLES]; dalleE = new float[DALLES]; for (int i = 0; i < DALLES; i++) { var r = Tornade.Objet("Dalle broyee", d.dalles[i % d.dalles.Length], d.roche, 0); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On; r.enabled = true; dalles[i] = r.transform; r.gameObject.SetActive(false); }
        for (int i = 0; i < d.aciers.Length; i++) Effet.Preparer(d.aciers[i], i == 1 ? 14 : 1, cam);
        // drawn once now: the graphics card builds its programs
        lame.enabled = voile.enabled = true; lame.transform.position = o.transform.position; dalles[0].gameObject.SetActive(true); cam.Render(); lame.enabled = voile.enabled = false; dalles[0].gameObject.SetActive(false);
    }
    int passe; public void Commencer() { passe = Partie.Passe(); niv = Partie.Palier(7); V = tc = 0; pousses = 0; onde = 9; lache = plante = false; Tient = Tenu = true; }
    /// Cut short: the blade shrinks back at once, the floor stays broken.
    public void Rompre() { if (!Tient) return; Tient = false; Liberer(); }

    /// Size of the blade, 0 his own sword, 1 the giant: three jolts, each a little too far, then back.
    static float Taille(float t) { float s = 0; for (int i = 0; i < 3; i++) { float x = Mathf.Clamp01((t - SECOUSSE[i]) / .22f); s += PART[i] * (1 - Mathf.Pow(1 - x, 3) + .22f * Mathf.Sin(Mathf.PI * x) * x); } return s; }
    public void Avancer(float dt)
    {
        if (dt <= 0) return; float v0 = V; Pas = 0; tour = V < LEVE ? 0 : Mathf.Max(tour, g); bool Passe(float v) => v0 < v && V >= v; onde += dt / .34f;
        if (!Tient) { if (Poids > 0) V = Mathf.Min(V + dt * 12, FIN); g = Mathf.MoveTowards(g, 0, dt * 6); }
        else
        {
            if (V < ARME) V = Mathf.Min(V + dt * 30, ARME);
            else if (!lache)
            {
                tc += dt; V = Mathf.Lerp(ARME, FOND, Mathf.SmoothStep(0, 1, tc / PLEIN)); if (pousses < niv && tc >= SECOUSSE[pousses]) Pousser(pousses++); lache = tc > COURT && !Tenu || tc > (niv > 2 ? PLEIN : Bute) + TROP; if (lache) orc.sons.Effort();
            }
            else { tc = Mathf.Min(tc + dt, SECOUSSE[pousses - 1] + .22f); V = Mathf.Min(V + dt * 30 * (V < FOND ? 6 : 1), FIN); }
            Pas = d.acierAvance.Lire(V, 0, 1) - d.acierAvance.Lire(v0, 0, 1); g = Taille(Mathf.Min(tc, Bute)) * (1 - Mathf.SmoothStep(0, 1, (V - TIRE) / 8));
            if (Passe(FOND + 1)) Arracher(); if (Passe(59)) orc.sons.Balayer(2); if (Passe(HAUT)) Arene.I.Ralentir(.40f, .20f); if (Passe(CHOC)) Abattre(); if (Passe(TIRE)) orc.sons.Serrer(false); if (V >= FIN) Tient = false;
        }
        Poids = Mathf.MoveTowards(Poids, Tient ? 1 : 0, dt / (Tient ? .10f : .30f)); Faucher(dt);
    }

    // ------------------------------------------------------------------ the floor under the blade
    Crevasse entaille; Effet sillon; Vector3 origine, sens = Vector3.forward; float broye, mordu; Transform[] dalles; Vector3[] dalleP; Quaternion[] dalleR; float[] dalleT, dalleD, dalleE; int suivante;
    /// The floor point under the guard, and the way the blade runs along the floor.
    void Reperer() { origine = main.TransformPoint(d.acierPos); origine.y = 0; sens = Vector3.ProjectOnPlane(main.rotation * d.acierRot * Vector3.forward, Vector3.up).normalized; }
    /// One jolt: the steel swells, a wave of heat runs to the tip, the floor takes the weight.
    void Pousser(int i)
    {
        onde = 0; orc.sons.Plaquer((i + 1) / 3f); if (i == 2) orc.sons.Embraser(); Arene.I.Secouer(new[] { 9, 26, 56 }[i], new[] { 15, 34, 69 }[i]); Arene.I.Percuter(origine + (sens * (1 + 2.4f * i) + Vector3.up * .4f) * Ech, .016f + .012f * i); if (i > 0) return;
        plante = true; Reperer(); sillon = Effet.Lancer(d.aciers[0], 0, origine, Quaternion.LookRotation(sens), Ech); entaille = sillon.GetComponent<Crevasse>(); entaille.avance = 0; entaille.profond = .62f; broye = mordu = 1.2f;
    }
    /// The blade leaves the floor: what lay on it flies.
    void Arracher()
    {
        orc.sons.FrapperSol(); Arene.I.Secouer(26, 40); Effet.Lancer(d.aciers[3], 0, origine, Quaternion.LookRotation(sens), Mathf.Lerp(.4f, 1, g) * Ech); Liberer();
    }
    void Liberer() { plante = false; for (int k = 0; k < DALLES; k++) if (dalleD[k] > 90) dalleD[k] = dalleT[k] + Random.Range(1.2f, 2.3f); }
    /// A slab lifted on one side of the blade, leaning away from it. c: -1 left, 1 right.
    void Lever(Vector3 p, float c, float taille, float duree, float retard, float ecart)
    {
        int k = suivante++ % DALLES; var cote = Vector3.Cross(Vector3.up, sens); dalleE[k] = taille * Ech * Random.Range(.55f, 1.45f); dalleP[k] = p + (cote * (c * ecart) + Vector3.up * Random.Range(-.06f, .06f)) * Ech; dalleR[k] = Quaternion.AngleAxis(-Random.Range(24f, 62f) * c, sens) * Quaternion.Euler(Random.Range(-14f, 14f), Random.Range(0, 360f), 0); dalleT[k] = -retard; dalleD[k] = duree;
    }
    /// The edge meets the stone.
    void Abattre()
    {
        Reperer(); sens = orc.transform.forward; float L = Long, k = L / d.acierLong; var e = Effet.Lancer(d.aciers[2], 0, origine, Quaternion.LookRotation(sens), k * Ech); e.GetComponent<Crevasse>().avance = 1e9f; e.GetComponent<Crevasse>().profond = niv > 2 ? Mathf.Lerp(.75f, 1, g) : 0;
        orc.sons.FrapperSol(); orc.sons.Embraser(); Arene.I.Secouer(56, 74); Arene.I.Ralentir(.30f, .24f); Arene.I.Percuter(origine + (sens * (L * .5f) + Vector3.up * .5f) * Ech, .06f);
        for (float z = 1.1f * k + .2f; z < L * .98f; z += Random.Range(.16f, .36f)) { float loin = Random.value, c = Random.value < .5f ? -1 : 1; Lever(origine + sens * (z * Ech), c, Mathf.Lerp(.55f, .85f, g) * (.75f + .5f * loin) * (c > 0 ? .62f : 1), Random.Range(2.4f, 3.8f), z * .006f + .05f * loin, (Mathf.Lerp(.62f, 1.75f, loin * loin) + (c > 0 ? .22f : 0)) * Mathf.Lerp(.6f, 1, g)); }      // smaller on the side of the camera: the gash must be seen
        aFrapper.Clear(); float lui = Vector3.Dot(orc.transform.position - origine, sens) - .3f * Ech; foreach (var m in Ecorce.Tous) if (m.Debout) { var p = m.transform.position - origine; float z = Vector3.Dot(p, sens), x = Vector3.Dot(p, Vector3.Cross(Vector3.up, sens)); if (z < lui || z > (L + 1.4f) * Ech || Mathf.Abs(x) > (2.2f + 1.6f * g) * Ech) continue; aFrapper.Add(m); }
        foreach (var c in Coeur.Tous) { var p = c.transform.position - origine; float z = Vector3.Dot(p, sens), x = Vector3.Dot(p, Vector3.Cross(Vector3.up, sens)); if (z < lui || z > (L + 1.4f) * Ech + .8f || Mathf.Abs(x) > .5f * Ech + .9f) continue; c.Blesser(2 * pousses, Partie.Passe()); break; }
        aFrapper.Sort((a, b) => Vector3.Distance(a.transform.position, origine).CompareTo(Vector3.Distance(b.transform.position, origine))); front = 0;
    }
    readonly List<Ecorce> aFrapper = new(); float front;
    /// The blow runs from the guard to the tip in a quarter of a second. Those under the blade are cut in two, from head to foot, one per picture: a cut takes 15 ms. The others are thrown aside.
    void Faucher(float dt)
    {
        front += dt * 38 * Ech; bool Loin(Ecorce x) => Vector3.Dot(x.transform.position - origine, sens) > front; float Cote(Ecorce x) => Vector3.Dot(x.transform.position - origine, Vector3.Cross(Vector3.up, sens));
        for (int i = aFrapper.Count - 1; i >= 0; i--) { var x = aFrapper[i]; if (Loin(x) || Mathf.Abs(Cote(x)) < .45f * x.Ech + .25f * Ech && x.Debout) continue; aFrapper.RemoveAt(i); if (x.Debout) x.Souffler(x.transform.position - Vector3.Cross(Vector3.up, sens) * Cote(x) + Vector3.down * .3f, 4); }
        int k = aFrapper.FindIndex(x => !Loin(x)); if (k < 0) return; var m = aFrapper[k]; aFrapper.RemoveAt(k); orc.sons.Toucher(); var q = Quaternion.LookRotation(sens); Effet.Lancer(d.demesure[5], 3, m.Buste, q); m.Trancher(2, m.Buste, q * Vector3.right, q, 2 * pousses);
    }

    // ------------------------------------------------------------------ picture
    /// The wrist sets the slope of the blade so that its lowest point sits at a given depth.
    void Appuyer(float dt)
    {
        float w, but; if (V < CHOC - 2) { w = Mathf.SmoothStep(0, 1, (tc - SECOUSSE[0]) / .11f) * (1 - Mathf.SmoothStep(0, 1, (V - FOND) / (LEVE - FOND))); but = -.06f - .34f * g; } else { w = Mathf.SmoothStep(0, 1, V - CHOC + 1) * (1 - Mathf.SmoothStep(0, 1, (V - TIRE) / 5)); but = -.22f - .42f * g; }
        w *= Mathf.SmoothStep(0, 1, Poids); but *= Ech; poignet = 0; if (w <= 0) return; Vector3 o = main.position, axe = Vector3.Cross(main.rotation * d.acierRot * Vector3.forward, Vector3.up).normalized; Lire(); float a = -30, b = 40;
        for (int k = 0; k < 14; k++) { float m = (a + b) / 2, c = Mathf.Cos(m * Mathf.Deg2Rad), s = Mathf.Sin(m * Mathf.Deg2Rad), y = 1e9f; foreach (var q in fil) { var r = q - o; y = Mathf.Min(y, o.y + r.y * c + (axe.z * r.x - axe.x * r.z) * s); } if (y < but) a = m; else b = m; }
        poignet = b * w; if (!lache) poignet += .22f * g * Mathf.Sin(Time.time * 71) * Mathf.PerlinNoise(Time.time * 6, 1); main.rotation = Quaternion.AngleAxis(poignet, axe) * main.rotation;      // it shakes while he holds it
    }
    Vector3[] fil; void Lire() { Placer(); fil ??= new Vector3[d.acierFil.Length]; var m = lame.transform.localToWorldMatrix; bas = 9; for (int i = 0; i < fil.Length; i++) { fil[i] = m.MultiplyPoint3x4(new Vector3(0, d.acierFil[i].x, d.acierFil[i].y)); bas = Mathf.Min(bas, fil[i].y); } }
    void Placer() { var e = d.acierEchelle; lame.transform.SetPositionAndRotation(main.TransformPoint(d.acierPos), main.rotation * d.acierRot); lame.transform.localScale = new Vector3(Mathf.Lerp(e.x, 1, g), Mathf.Lerp(e.y, 1, g), Mathf.Lerp(e.z, 1, g)) * orc.Taille; }
    public void Dessiner(float dt)
    {
        Ranger(dt); bool vu = g > .004f; lame.enabled = vu; if (!vu && Poids <= 0) { Voiler(false); lampe.enabled = false; Feu = Vector4.zero; return; }
        Appuyer(dt); Lire(); var T = lame.transform; { var x = T.position + T.forward * (.67f * Long * Ech) - avant; avant += x; x -= T.forward * Vector3.Dot(x, T.forward); ecart = x.magnitude > .06f * Ech ? Vector3.Angle(x, -T.up) : -1; }
        float chaud = Mathf.Clamp01(Tient ? Mathf.Lerp(.30f, 1, tc / PLEIN) : 1) * Mathf.Clamp01(g * 6), fl = Mathf.PerlinNoise(Time.time * 9, 5); bloc.SetFloat(CHALEUR, chaud); bloc.SetFloat(TETE, onde); lame.SetPropertyBlock(bloc); Voiler(vu && lache && V > LEVE - 1 && V < CHOC + .6f);
        if (plante) Broyer(); Vector3 mi = T.position + T.forward * (.62f * Long * Ech); lampe.enabled = chaud > .02f; lampe.transform.position = new Vector3(mi.x, Mathf.Max(mi.y, 0) + 1.8f * Ech, mi.z); lampe.range = 10 * Ech; lampe.intensity = chaud * g * (7 + 3 * fl + 7 * Mathf.Clamp01(1 - onde)) * Ech * Ech; Feu = new(mi.x, Mathf.Max(mi.y, .6f * Ech), mi.z, chaud * g * (.030f + .015f * fl));
        reste += dt * chaud * g * (V < LEVE ? 70 : 150); for (; reste >= 1; reste--) { var f = fil[Random.Range(2, fil.Length)]; if (f.y < .05f * Ech) f = new Vector3(f.x, .05f * Ech, f.z) + Random.insideUnitSphere * (.25f * Ech); sorts.Escarbiller(f, Vector3.up * (.3f * Ech), 1, .08f); }
    }
    Vector3 avant;
    /// While it lies there, the floor gives way as far as the blade reaches.
    void Broyer()
    {
        float loin = 0; foreach (var f in fil) if (f.y < .03f * Ech) loin = Mathf.Max(loin, Vector3.Dot(f - origine, sens) / Ech); if (loin > entaille.avance) entaille.avance = loin; if (sillon.V > 60) sillon.V = 60;
        for (; broye < entaille.avance; broye += Random.Range(.24f, .62f)) Lever(origine + sens * (broye * Ech), Random.value < .5f ? -1 : 1, Mathf.Lerp(.62f, 1.05f, g), 99, 0, Random.Range(.34f, .72f)); for (; mordu < entaille.avance; mordu += .8f) Effet.Lancer(d.aciers[1], 0, origine + sens * (mordu * Ech), Quaternion.LookRotation(sens), Ech);
        foreach (var m in Ecorce.Tous) if (m.Debout) { var p = m.transform.position - origine; float z = Mathf.Clamp(Vector3.Dot(p, sens), 0, Long * Ech); if (Vector3.Distance(p, sens * z) < .45f * m.Ech + .5f * Ech && !m.Deja(passe)) m.Souffler(origine + sens * z, 2); }          // nobody stands in the steel
    }
    void Ranger(float dt)
    {
        for (int k = 0; k < DALLES; k++)
        {
            if (dalleD[k] <= 0) continue; float a = dalleT[k] += dt; if (a < 0) continue; var o = dalles[k].gameObject; if (a > dalleD[k]) { dalleD[k] = 0; o.SetActive(false); continue; } if (!o.activeSelf) o.SetActive(true);
            float y = 1 - Mathf.SmoothStep(0, 1, a / .07f) + Mathf.SmoothStep(0, 1, Mathf.InverseLerp(dalleD[k] - .6f, dalleD[k], a)); dalles[k].SetPositionAndRotation(dalleP[k] + Vector3.down * (.75f * dalleE[k] * y), Quaternion.Slerp(dalleR[k], Quaternion.Euler(0, dalleR[k].eulerAngles.y, 0), y)); dalles[k].localScale = Vector3.one * dalleE[k];
        }
    }

    // ---- what the eye keeps of the blade in the air: columns of points along it, one every few degrees whatever the frame rate, in a ring buffer
    readonly Vector3[] v = new Vector3[COLONNES * RANGS]; readonly Vector4[] u = new Vector4[COLONNES * RANGS]; int tete; bool trace; Vector3 vp, ve; Quaternion vq; float vt, fini = 9;
    void Voiler(bool actif)
    {
        float t = Time.timeSinceLevelLoad; var T = lame.transform; fini = actif ? 0 : fini + Time.deltaTime; voile.enabled = fini < .5f; if (!actif) { trace = false; return; }
        if (!trace) { trace = true; vp = T.position; vq = T.rotation; ve = T.localScale; vt = t; Colonne(vp, vq, ve, t, 0); return; }
        int n = Mathf.Clamp(Mathf.CeilToInt(Quaternion.Angle(vq, T.rotation) / 3.5f), 1, 20); for (int i = 1; i <= n; i++) { float k = i / (float)n; Colonne(Vector3.Lerp(vp, T.position, k), Quaternion.Slerp(vq, T.rotation, k), Vector3.Lerp(ve, T.localScale, k), Mathf.Lerp(vt, t, k), 1); }
        vp = T.position; vq = T.rotation; ve = T.localScale; vt = t; toile.vertices = v; toile.SetUVs(0, u); toile.bounds = new Bounds(vp, Vector3.one * 60); voile.transform.position = Vector3.zero;
    }
    void Colonne(Vector3 p, Quaternion q, Vector3 e, float t, float f)
    {
        tete = (tete + 1) % COLONNES; int s = (tete + 1) % COLONNES; for (int k = 0; k < RANGS; k++) { float a = Mathf.Lerp(.22f, 1, k / (RANGS - 1f)); v[tete * RANGS + k] = v[s * RANGS + k] = p + q * Vector3.Scale(e, new Vector3(0, d.acierFil[Mathf.RoundToInt(a * (d.acierFil.Length - 1))].x, d.acierFil[Mathf.RoundToInt(a * (d.acierFil.Length - 1))].y)); u[tete * RANGS + k] = new(a, t, f, 0); u[s * RANGS + k] = new(a, -99, 0, 0); }      // the column after the head closes the ring, invisible
    }
}
