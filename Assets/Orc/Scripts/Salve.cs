using System.Collections.Generic;
using UnityEngine;

/// The salvo of the orc (key 5). Three flat cuts while he walks into the horde: right to left, back again, then a long coil and a lunge. Each sends a crescent of fire ahead, three times the one of his plain attack at the end: 6 m wide, 11 m, then 19 m: thin blades, flat, at waist height, that cut the horde in two.
/// The gesture is a clip of its own, Salve.fbx. Each is a stack of thin sheets, SalveLame.shader, on grids bent by the graphics card: glare, two of wake, four strokes of a brush of fire that sweep the arc again and again, strands and stars that run along the edge; sparks, dust and stones are the prefabs of Editor/Salves.cs, on the same flight law.
/// By level (Partie.Palier): one crescent, two, three.
/// Everything is counted in metres of an orc of full size, then scaled by Ech: what the shaders get, foot included, is divided by it.
/// Sorts calls Avancer before the orc takes his pose, Dessiner once it is taken.
public class Salve : MonoBehaviour
{
    /// Video frames of the clip: the blade passes in front of him, then he may walk away, then the end.
    public static readonly float[] LACHE = { 7.6f, 20.6f, 41 }; const float FIN = 68, ARME = 22; static readonly float[] FINS = { 12, 24, FIN }, SORTIES = { 11, 23, 53 }; int niv = 3; public float Sortie => SORTIES[niv - 1]; const int NB = 3, COUCHES = 8;
    /// Half width, depth, height above the floor, breadth of the blade; seconds in the air.
    public static readonly Vector4[] FORME = { new(3, 2.7f, 1.0f, 1.25f), new(5.4f, 4.8f, 1.1f, 2.1f), new(9.5f, 8.4f, 1.25f, 3.7f) }; public static readonly float[] VIE = { .85f, 1.0f, 1.5f }; static readonly float[] PENTE = { .35f, -.35f, 0 }, LONG = { 3.4f, 6, 10.5f }, LANGUE = { .30f, .45f, .70f }; const float RESTE = .6f; const int BRINS = 21;      // PENTE: metres one tip is higher; wake: its length, the height of its tongues, seconds it outlives the blade
    /// Strokes: seconds one takes to cross the arc, and how far each is when the crescent leaves: two are drawn at once, or its edge would be bare.
    const float COUP = .44f; static readonly float[] DEPART = { .30f, .05f, -.20f, .55f };
    /// Metres between where he stands and the middle of the edge, t seconds after it left: a burst, then a steady run. They reach 13, 16 and 29 m: the last one must find someone left to mow.
    public static float Vol(int i, float t) => 1.5f + new[] { 3.6f, 4.6f, 5.6f }[i] * (1 - Mathf.Exp(-t / .16f)) + new[] { 9.5f, 10.5f, 15 }[i] * t;
    /// It leaves the blade small and opens out.
    public static float Taille(int i, float t) => Mathf.Lerp(new[] { .55f, .40f, .28f }[i], 1, 1 - Mathf.Exp(-t / new[] { .06f, .08f, .11f }[i]));

    class Croissant { public Vector3 p, av; public float t = 99, avant; public int passe; public readonly HashSet<Ecorce> vus = new(); }
    readonly Croissant[] vagues = { new(), new(), new() }; readonly MeshRenderer[] couches = new MeshRenderer[NB * COUCHES]; readonly Vector4[] pied = new Vector4[NB], cap = new Vector4[NB], forme = new Vector4[NB];
    float Ech => sorts.Ech; Orc orc; Donnees d; Sorts sorts; Transform main; Vector3 garde, pointe; Light lampe; MaterialPropertyBlock bloc; float reste; bool vu; Effet elan;
    static readonly int PIED = Shader.PropertyToID("_SalPied"), CAP = Shader.PropertyToID("_SalCap"), FORMES = Shader.PropertyToID("_SalForme"), C1 = Shader.PropertyToID("_C1"), C2 = Shader.PropertyToID("_C2"), GRAINE = Shader.PropertyToID("_Graine"), TETE = Shader.PropertyToID("_Tete"), LONGUEUR = Shader.PropertyToID("_Longueur"), FORCE = Shader.PropertyToID("_Force");

    /// He strikes: the keys only turn him, nothing can claw him.
    public bool Tient { get; private set; } public float Poids { get; private set; } public float V { get; private set; }
    /// Metres walked during this picture.
    public float Pas { get; private set; }
    /// How far the fire has run along the blade: it climbs during the coil, then goes out slowly.
    public float Chaud { get; private set; }
    /// The camera steps back and climbs, most for the last one: from low behind him an arc is only a line.
    public float Recul => Tient && V > ARME + 3 || vagues[2].t < 1.05f ? 1 : Tient ? .4f : 0;
    /// Heat between the slabs around him, radius and strength.
    public Vector2 Foyer => new(Mathf.Lerp(1.5f, 4.2f, Charge), Charge); float Charge => Tient && niv > 2 ? Mathf.InverseLerp(ARME, 38, V) * (1 - Mathf.InverseLerp(41, 47, V)) : 0;
    /// Place and strength of the fire in the mist.
    public Vector4 Feu { get; private set; }

    public void Preparer(Orc o, Sorts s, Camera cam)
    {
        orc = o; sorts = s; d = o.donnees; bloc = new(); var tr = FindAnyObjectByType<Traine>(); main = tr.main; foreach (var x in tr.bords) if (x.sqrMagnitude > pointe.sqrMagnitude) pointe = x; garde = pointe * .32f;
        Mesh g = Tornade.Grille(120, 20), g2 = Tornade.Grille(120, 48), g3 = Bandes(BRINS + 3, 1, 90); for (int i = 0; i < couches.Length; i++) couches[i] = Tornade.Objet("Croissant " + i / COUCHES + "." + i % COUCHES, (i % COUCHES) switch { < 2 => g2, < 6 => g, _ => g3 }, d.salveLame, 296 + i / COUCHES * COUCHES + (i % COUCHES + 1) % COUCHES);
        lampe = new GameObject("Lumiere de la salve").AddComponent<Light>(); lampe.type = LightType.Point; lampe.color = new Color(1, .40f, .12f); lampe.range = 9; lampe.enabled = false;
        for (int i = 0; i < NB; i++) { Effet.Preparer(d.salves[i], 1, cam); vagues[i].t = .3f; vagues[i].av = Vector3.forward; vagues[i].p = o.transform.position; } Dessiner(.01f); cam.Render(); Eteindre();                  // drawn once now, or the first one would stutter
    }
    /// n separate strips of L by K squares; uv: across, along, number of the strip.
    static Mesh Bandes(int n, int L, int K)
    {
        var u = new List<Vector3>(); var q = new List<int>(); for (int b = 0; b < n; b++) for (int i = 0; i <= K; i++) for (int j = 0; j <= L; j++) { int o = u.Count; u.Add(new((float)j / L, (float)i / K, b)); if (i < K && j < L) q.AddRange(new[] { o, o + 1, o + L + 1, o + 1, o + L + 2, o + L + 1 }); }
        var m = new Mesh { name = "Bandes" }; m.SetVertices(new Vector3[u.Count]); m.SetUVs(0, u); m.SetTriangles(q, 0); m.bounds = new Bounds(Vector3.zero, Vector3.one * 40); return m;
    }
    public void Commencer() { V = 0; niv = Partie.Palier(5); Tient = true; }
    /// Cut short: what has left the blade flies on, and the sparks and the light sent ahead of the next crescent go out with it.
    public void Rompre() { Tient = false; if (elan) elan.V = 1e6f; elan = null; }
    public void Avancer(float dt)
    {
        if (dt <= 0) return; float v0 = V; Pas = 0; if (Tient || Poids > 0) V = Mathf.Min(V + dt * (Tient ? 30 : 12), FIN);
        if (Tient)
        {
            Pas = d.salveAvance.Lire(V, 0, 1) - d.salveAvance.Lire(v0, 0, 1); bool Passe(float v) => v0 < v && V >= v;
            for (int i = 0; i < NB; i++) { if (Passe(LACHE[i] - 3.4f)) { orc.sons.Balayer(i == 1 ? 1 : 0); elan = Effet.Lancer(d.salves[i], V - LACHE[i], orc.transform.position + orc.transform.forward * ((d.salveAvance.Lire(LACHE[i], 0, 1) - d.salveAvance.Lire(V, 0, 1)) * Ech), orc.transform.rotation, Ech); } if (Passe(LACHE[i])) Lacher(i); }
            if (niv > 2 && Passe(ARME + 2)) orc.sons.Embraser(); if (Passe(31)) orc.sons.Effort(); if (Passe(39.6f)) Arene.I.Ralentir(.30f, .34f); if (V >= FINS[niv - 1]) Tient = false;
        }
        Poids = Mathf.MoveTowards(Poids, Tient ? 1 : 0, dt / (Tient ? .09f : .30f)); float chaud = Tient ? V < LACHE[2] ? Mathf.Max(.10f * Mathf.Min(V / 5, 1), Mathf.InverseLerp(ARME, 36, V)) : 1 - Mathf.InverseLerp(46, FIN, V) : 0; Chaud = Mathf.MoveTowards(Chaud, chaud, dt * (chaud > Chaud ? 5 : 1.6f));
        for (int i = 0; i < NB; i++) { var c = vagues[i]; if (c.t > 6) continue; c.avant = c.t; c.t += dt; if (c.t < VIE[i] * .9f) Faucher(i, c); }
    }
    void Lacher(int i)
    {
        elan = null; var c = vagues[i]; c.p = orc.transform.position; c.av = orc.transform.forward; c.t = c.avant = 0; c.vus.Clear(); c.passe = Partie.Passe(); Arene.I.Secouer(new[] { 9, 26, 56 }[i], new[] { 14, 33, 71 }[i]); if (i < 2) return;
        orc.sons.Dechainer(); orc.sons.FrapperSol(); Arene.I.Percuter(c.p + (c.av * 5 + Vector3.up * 1.5f) * Ech, .055f);
    }
    /// It mows what its edge meets. One cut at most per picture, a cut takes 15 ms; the others are thrown ahead.
    void Faucher(int i, Croissant c)
    {
        var F = FORME[i]; float g = Taille(i, c.t), z1 = Vol(i, c.t) + .35f, z0 = Vol(i, c.avant) - 1.3f; int n = 0; if (c.avant <= 0) z0 = -.6f; var q = Quaternion.LookRotation(c.av);
        foreach (var x in Coeur.Tous) { var l = Quaternion.Inverse(q) * (x.transform.position - c.p) / Ech; float u = l.x / (F.x * g + .8f / Ech); if (Mathf.Abs(u) > 1 || l.z < z0 - .8f / Ech || l.z > z1 + .8f / Ech) continue; x.Blesser(2, c.passe); if (x is Prise) { float t = VIE[i] * .84f; c.p += c.av * ((Vol(i, c.t) - Vol(i, t)) * Ech); c.t = t; } break; }      // it breaks on the guardian instead of flying through him: it is at once at the end of its life, where it stands
        for (int k = Ecorce.Tous.Count - 1; k >= 0; k--)
        {
            var e = Ecorce.Tous[k]; if (!e.Debout || c.vus.Contains(e)) continue; var l = Quaternion.Inverse(q) * (e.transform.position - c.p) / Ech; float u = l.x / (F.x * g); if (Mathf.Abs(u) > 1.05f) continue; float z = l.z + Bord(u) * F.y * g; if (z < z0 || z > z1) continue;
            c.vus.Add(e); var b = e.Buste; orc.sons.Toucher(); Effet.Lancer(d.demesure[5], 3, b, q); Arene.I.Percuter(b, .018f); if (n++ == 0) e.Trancher(0, new(b.x, (F.z + PENTE[i] * u) * Ech, b.z), q * new Vector3(-PENTE[i] / F.x + Random.Range(-.15f, .15f), 1, Random.Range(-.1f, .25f)).normalized, q, 2); else e.Souffler(b - c.av * 2.2f + Vector3.down * .8f, 2);
        }
    }
    /// How far behind the middle the edge is, as a part of the depth.
    public static float Bord(float u) => 1 - Mathf.Sqrt(Mathf.Max(0, 1 - u * u));

    static float Hasard(float n) => Mathf.Repeat(Mathf.Sin(n * 12.9898f) * 43758.55f, 1);
    // ------------------------------------------------------------------ picture
    void Eteindre() { foreach (var c in vagues) c.t = 99; foreach (var r in couches) r.enabled = false; lampe.enabled = false; Vider(); vu = false; Feu = Vector4.zero; }
    void Vider() { System.Array.Clear(pied, 0, NB); System.Array.Clear(cap, 0, NB); for (int i = 0; i < NB; i++) forme[i] = Vector4.one; Shader.SetGlobalVectorArray(PIED, pied); Shader.SetGlobalVectorArray(CAP, cap); Shader.SetGlobalVectorArray(FORMES, forme); }
    void OnDisable() => Vider();
    public void Dessiner(float dt)
    {
        bool actif = Tient || Chaud > 0; foreach (var c in vagues) actif |= c.t < 5; if (!actif) { if (vu) Eteindre(); return; } vu = true; float fl = Mathf.PerlinNoise(Time.time * 9, 3); Feu = Vector4.zero;
        for (int i = 0; i < NB; i++)
        {
            var c = vagues[i]; var F = FORME[i]; float t = c.t, g = Taille(i, t), fin = Mathf.Pow(Mathf.InverseLerp(VIE[i] * .50f, VIE[i], t), 1.6f), z = Vol(i, Mathf.Min(t, VIE[i])), f = t < VIE[i] ? Mathf.Clamp01(t / .05f + .25f) : 0; var p = c.p + c.av * (z * Ech);
            pied[i] = new(p.x / Ech, p.z / Ech, f, z - .6f); cap[i] = new(c.av.x, c.av.z, fin, t < 5 ? Mathf.Min(t * 12, 1) * new[] { .7f, 1, 1.5f }[i] * Mathf.Exp(-Mathf.Max(t - VIE[i], 0) * 1.1f) : 0); forme[i] = new(F.x * g, F.y * g, F.z, F.w * g);
            float w = f * (1 - fin) * new[] { .05f, .09f, .20f }[i] * (.85f + .3f * fl); if (w > Feu.w) Feu = new(p.x, F.z * Ech, p.z, w);
            for (int k = 0; k < COUCHES; k++)                                       // wake, wake, four strokes, strands, and the glare, drawn before the others
            {
                var r = couches[i * COUCHES + k]; bool trait = k is > 1 and < 6; int n = k - 2, passage = 0; float tr = 0, sens = i == 1 ? 1 : -1, gros = F.x / 9.5f, ouvert = Mathf.Clamp01(t / .09f); if (trait) { tr = t / COUP + DEPART[n]; passage = Mathf.FloorToInt(tr); tr = passage < 0 ? 0 : tr - passage; }
                r.enabled = k < 2 ? t < VIE[i] + RESTE : f > 0 && (!trait || tr > 0); if (!r.enabled) continue; r.transform.position = p;      // the shader does not read it, but Unity draws nothing whose box is out of sight
                bloc.Clear(); bloc.SetFloat(GRAINE, i * 7.3f + k * 2.9f + passage * 1.7f); bloc.SetFloat(FORCE, 1);
                if (k < 2) { bloc.SetFloat(TETE, ouvert); bloc.SetFloat(LONGUEUR, LONG[i]); bloc.SetVector(C1, new(i, LONG[i] * (k == 0 ? 1 : .62f), LANGUE[i] * (k == 0 ? .7f : 1), k == 0 ? .35f : 0)); bloc.SetVector(C2, new(PENTE[i], sens, Mathf.InverseLerp(VIE[i] * .55f, VIE[i] + RESTE, t), 1)); }
                else if (trait) { float ha = Hasard(i * 31 + n * 7 + passage * 13), hb = Hasard(i * 17 + n * 5 + passage * 29); bloc.SetFloat(TETE, (ha - .5f) * .34f); bloc.SetVector(C1, new(i, (hb * .55f - .12f) * F.w * g, (.45f + .5f * ha) * F.w * g, (ha - .5f) * .16f * F.w)); bloc.SetVector(C2, new(PENTE[i] + (hb - .5f) * .40f * F.w, (passage + n) % 2 == 0 ? sens : -sens, tr, 0)); }
                else { bloc.SetFloat(TETE, t); bloc.SetVector(C1, k == 7 ? new(i, 1, 0, 0) : new(i, 3 + BRINS * (.4f + .6f * gros), 1, 0)); bloc.SetVector(C2, new(PENTE[i], sens, ouvert, 2)); }
                r.SetPropertyBlock(bloc);
            }
        }
        Shader.SetGlobalVectorArray(PIED, pied); Shader.SetGlobalVectorArray(CAP, cap); Shader.SetGlobalVectorArray(FORMES, forme);
        // the coil: the blade heats up, sparks fall from it and the floor around him is sucked towards it
        Vector3 a = main.TransformPoint(garde), b = main.TransformPoint(pointe); lampe.enabled = Chaud > .02f; lampe.transform.position = Vector3.Lerp(a, b, .6f) + Vector3.up * (.35f * Ech); lampe.range = 9 * Ech; lampe.intensity = Chaud * (8 + 5 * fl) * (1 + Charge) * Ech * Ech; if (Charge > 0) Feu = Feu.w > .06f * Charge ? Feu : new(b.x, .9f * Ech, b.z, .06f * Charge);
        reste += dt * (60 * Chaud + 260 * Charge); for (; reste >= 1; reste--) { var x = Vector3.Lerp(a, b, Random.Range(.1f, 1)); if (Random.value < .6f * Charge) { var o = x + Quaternion.Euler(0, Random.Range(0, 360), 0) * Vector3.forward * (Random.Range(1f, 2.8f) * Ech); o.y = Random.Range(.05f, 1.4f) * Ech; sorts.Escarbiller(o, (x - o) * 2.6f, 1, .05f); } else sorts.Escarbiller(x, Vector3.up * (.5f * Ech), 1, .08f); if (Random.value < .22f * Chaud) sorts.Souffler(x, Vector3.zero, 1, false, .30f * Ech, .05f * Ech, .5f * Ech, .35f); }
    }
}
