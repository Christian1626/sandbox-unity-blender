using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// What the night left alive or dead around the fight: twisted trees, sculpted rocks, dry grass in the joints, falling leaves, dust in the moonbeams.
/// All shapes are made at launch, always the same ones. Added by Arene; the materials are in Resources/Nature, see Editor/Natures.cs.
[DefaultExecutionOrder(110)] public class Nature : MonoBehaviour
{
    const float MAILLE = 96, HERBE = 32, FEUILLES = 26, POUSSIERE = 24; const int ARBRES = 44, TOUFFES = 9000, CHUTES = 190, GRAINS = 2600, BRAISES = 900, AMES = 32, GRAINS_AME = 64, NAIT = 100, JAMAIS = 1000, GRAVIER = 1800, FUMEE = 26; public const float TRONC = .42f;
    static readonly int CENTRE = Shader.PropertyToID("_Centre"), FONDU = Shader.PropertyToID("_Fondu01"), FOYER = Shader.PropertyToID("_Foyer"), AME = Shader.PropertyToID("_Ames"), AMET = Shader.PropertyToID("_AmesT");
    Arene ar; Corbeaux corbeaux; Material ecorce, ecorceFondue, roche, herbe, feuille, poussiere, braise, ame, gravier, regard; Mesh caillou; readonly Vector4[] ames = new Vector4[AMES]; readonly float[] amesT = new float[AMES]; readonly Dictionary<Ecorce, Vector3> debout = new(); int suivante; float derniere = 99; Vector4 foyer = new(0, 0, 0, 99); Mesh touffe, limbe, carre; Transform[] arbres; MeshRenderer[] peaux; float[] vus; MaterialPropertyBlock bloc;
    /// Trunks as the rocks of Arene: x, z, radius. Nobody walks through. None in act 1, where the forest starts beyond the edge of the ground.
    public Vector3[] Troncs { get; private set; }

    public void Planter(Arene a, int nbRocs)
    {
        ar = a; Material M(string n) => Resources.Load<Material>("Nature/" + n); ecorce = M("Arbre"); ecorceFondue = M("ArbreFondu"); roche = M("Rocher"); herbe = M("Herbe"); feuille = M("Feuille"); poussiere = M("Poussiere"); braise = M("Braise"); ame = M("Ame"); gravier = M("Gravier"); regard = M("Regard"); caillou = Roc(new Bounds(Vector3.zero, Vector3.one * 2), 9, 1); for (int i = 0; i < AMES; i++) ames[i].w = JAMAIS; bloc = new(); a.poussieres.gameObject.SetActive(false);      // the round dust of before, still the model of the grains of Sillage
        touffe = Lames(7, 5); limbe = Lames(1, 9); carre = new Mesh { name = "Carre" }; carre.SetVertices(new Vector3[] { new(-1, -1), new(1, -1), new(1, 1), new(-1, 1) }); carre.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0);
        // the rocks keep their place, their size and their collider: only the skin changes
        var faits = new Dictionary<Mesh, Mesh>(); for (int i = 1; i <= nbRocs; i++) { var f = a.decor[i].GetComponent<MeshFilter>(); var m0 = f.sharedMesh; if (!faits.TryGetValue(m0, out var m1)) faits[m0] = m1 = Roc(m0.bounds, 40 + faits.Count); f.sharedMesh = m1; a.decor[i].sharedMaterial = roche; }
        var h = new System.Random(2612); float Al(float x, float y) => x + (y - x) * (float)h.NextDouble(); GameObject Dresser(Vector3 p, Vector3 cap, float e, Mesh m, Material x) { var g = new GameObject("Arbre mort"); g.transform.SetParent(transform); g.transform.SetPositionAndRotation(p, Quaternion.Euler(cap)); g.transform.localScale = Vector3.one * e; g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = x; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.lightProbeUsage = LightProbeUsage.Off; return g; }
        if (Acte1.I)                                                                             // the forest of act 1 does not repeat: it stands along the road, and only what is near is awake
        {
            var F = new Mesh[15]; for (int i = 0; i < 15; i++) F[i] = Arbre(11 + i % 5 + (i < 10 ? 0 : 20), i < 5 ? 3 : i < 10 ? 2 : 1, i < 5 ? 1 : 1.7f); var A = Acte1.I.Semis.arbres; int n = A.Count; arbres = new Transform[n]; peaux = new MeshRenderer[n]; vus = new float[n]; plein = new Material[n]; fondu = new Material[n]; ou = new Vector3[n]; Troncs = new Vector3[0]; var forme = new int[n]; System.Array.Fill(vus, 1);
            Material Noircir(Material m) { var x = new Material(m); x.SetVector("_C1", m.GetVector("_C1") * .45f); x.SetVector("_C2", m.GetVector("_C2") * .22f); return x; } Material noir = Noircir(ecorce), noirFondu = Noircir(ecorceFondue);
            for (int i = 0; i < n; i++) { var t = A[i]; bool brule = t.forme > 9; plein[i] = brule ? noir : ecorce; fondu[i] = brule ? noirFondu : ecorceFondue; var g = Dresser(t.p, new(brule ? Al(-7, 7) : 0, t.cap, brule ? Al(-7, 7) : 0), t.taille, F[t.forme], plein[i]); g.SetActive(false); arbres[i] = g.transform; peaux[i] = g.GetComponent<MeshRenderer>(); if (t.forme > 4 && t.forme < 10) peaux[i].shadowCastingMode = ShadowCastingMode.Off; ou[i] = t.p; forme[i] = t.forme; }
            Veiller(Vector3.zero); corbeaux = gameObject.AddComponent<Corbeaux>(); corbeaux.Proches = proches; corbeaux.Nicher(arbres, F, M("Corbeau"), forme); return;
        }
        var formes = new Mesh[5]; for (int i = 0; i < formes.Length; i++) formes[i] = Arbre(11 + i);
        arbres = new Transform[ARBRES]; peaux = new MeshRenderer[ARBRES]; vus = new float[ARBRES]; Troncs = new Vector3[ARBRES]; plein = new Material[ARBRES]; fondu = new Material[ARBRES]; System.Array.Fill(plein, ecorce); System.Array.Fill(fondu, ecorceFondue); proches = new int[ARBRES]; for (int i = 0; i < ARBRES; i++) proches[i] = i; var places = new List<Vector2>();
        for (int i = 0; i < ARBRES; i++)
        {
            // not on the arena of the start, not on top of each other
            Vector2 p; int essais = 0; do p = new(Al(-MAILLE / 2, MAILLE / 2), Al(-MAILLE / 2, MAILLE / 2)); while (essais++ < 200 && (p.magnitude < 10.5f || places.Exists(q => { var d = q - p; d.x -= MAILLE * Mathf.Round(d.x / MAILLE); d.y -= MAILLE * Mathf.Round(d.y / MAILLE); return d.magnitude < 7.5f; }))); places.Add(p);
            float cap = Al(0, 360); var g = Dresser(new(p.x, 0, p.y), new(0, cap, 0), Al(.78f, 1.25f), formes[i % formes.Length], ecorce); peaux[i] = g.GetComponent<MeshRenderer>();
            var c = g.AddComponent<CapsuleCollider>(); c.radius = TRONC; c.height = 5; c.center = Vector3.up * 2; arbres[i] = g.transform; vus[i] = 1; g.SetActive(Porte.Libre(g.transform.position));
        }
        corbeaux = gameObject.AddComponent<Corbeaux>(); corbeaux.Proches = proches; corbeaux.Nicher(arbres, formes, M("Corbeau"), System.Array.ConvertAll(proches, i => i % 5)); Cerner();
    }
    Vector3[] ou; int[] proches; Material[] plein, fondu; Vector3 la;
    /// Act 1: the trees within 48 m of the camera are awake. Nature.shader has thinned them out to nothing at 45 m.
    void Veiller(Vector3 c) { la = c; if (proches != null) foreach (var i in proches) if ((ou[i] - c).sqrMagnitude >= 48 * 48) arbres[i].gameObject.SetActive(false); var l = new List<int>(); for (int i = 0; i < ou.Length; i++) if ((ou[i] - c).sqrMagnitude < 48 * 48) { l.Add(i); if (!arbres[i].gameObject.activeSelf) arbres[i].gameObject.SetActive(true); } proches = l.ToArray(); if (corbeaux) corbeaux.Proches = proches; }
    void Cerner() { for (int i = 0; i < arbres.Length; i++) { var p = arbres[i].position; Troncs[i] = new(p.x, p.z, arbres[i].gameObject.activeSelf ? TRONC * arbres[i].localScale.x + .1f : -99); } }
    /// Is this place between the camera c and the orc o, or right in front of the lens?
    public static bool Gene(Vector3 p, Vector3 c, Vector3 o) { Vector2 a = new(c.x, c.z), b = new Vector2(o.x, o.z) - a, x = new Vector2(p.x, p.z) - a; float u = Mathf.Clamp01(Vector2.Dot(x, b) / Mathf.Max(b.sqrMagnitude, .01f)), d = (x - b * u).magnitude; return d < 2.4f && u < .93f || x.magnitude < 7.5f; }
    void LateUpdate()
    {
        bool choc = ar.cam.clearFlags == CameraClearFlags.SolidColor; Vector3 o = ar.cible.position, c = ar.cam.transform.position; bool bouge = false;      // the white flash of the slam shows nothing of the arena
        if (ou != null && (c - la).sqrMagnitude > 4) Veiller(c); foreach (int i in proches)
        {
            Vector3 p = ou != null ? ou[i] : arbres[i].position; if (ou == null) { var q = Arene.Replier(p, o, MAILLE); if (q != p) { arbres[i].position = p = q; arbres[i].gameObject.SetActive(Porte.Libre(q)); bouge = true; } } peaux[i].enabled = !choc;
            // a tree between the camera and the orc, or right in front of the lens, melts away; its shadow stays
            float veut = Gene(p, c, o) || ou == null && !arbres[i].gameObject.activeSelf ? 0 : 1;
            if (vus[i] == veut) continue; vus[i] = Mathf.MoveTowards(vus[i], veut, Time.deltaTime * 3); bool entier = vus[i] >= 1; if (peaux[i].shadowCastingMode != ShadowCastingMode.Off) peaux[i].shadowCastingMode = vus[i] <= 0 ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On; else peaux[i].forceRenderingOff = vus[i] <= 0; peaux[i].sharedMaterial = entier ? plein[i] : fondu[i]; bloc.SetFloat(FONDU, vus[i]); peaux[i].SetPropertyBlock(entier ? null : bloc);
        }
        corbeaux.Montrer(!choc); corbeaux.Vivre(o, foyer, vus); if (bouge) Cerner(); if (choc) return;
        // embers go on rising over the place of the last slam
        foyer.w += Time.deltaTime; if (ar.slam && ar.slam.gameObject.activeSelf && ar.slam.V is >= 57 and < 62) { foyer = ar.slam.transform.TransformPoint(ar.donnees.impact); foyer.w = (ar.slam.V - 57) / 30; }
        if (foyer.w < 9) braise.SetVector(FOYER, foyer);
        herbe.SetVector(FOYER, foyer);                                                           // the grass burns around it
        // a husk that dies lets its soul go; one that comes out of the mist is put together by the same light (100 s added to its clock)
        derniere += Time.deltaTime; for (int i = 0; i < AMES; i++) { ref float w = ref ames[i].w; w += Time.deltaTime; if (w is > 6 and < NAIT or > NAIT + 3) w = JAMAIS; } void Lueur(Vector3 p, float t, float taille) { ames[suivante] = new(p.x, p.y, p.z, t); amesT[suivante] = taille; derniere = 0; suivante = (suivante + 1) % AMES; }
        foreach (var e in Ecorce.Tous) if (e.Vivant) { if (!debout.TryGetValue(e, out var avant) || (e.Buste - avant).sqrMagnitude > 25) { if (e.Ech > .6f) Lueur(e.Buste, NAIT, e.Ech); } debout[e] = e.Buste; } else if (debout.Remove(e, out var b)) Lueur(b, 0, e.Ech);      // the small ones come up out of the water
        if (derniere < 6) { ame.SetVectorArray(AME, ames); ame.SetFloatArray(AMET, amesT); } Etaler();
    }
    /// Everything that is drawn by its number, for one picture. The player sets how much grass, leaves and dust there is: each one finds its place from its number, so that fewer are as evenly spread.
    public void Etaler()
    {
        Vector3 o = ar.cible.position, c = ar.cam.transform.position; var av = ar.cam.transform.forward; av.y = 0; av.Normalize(); int Part(int n) => Mathf.RoundToInt(n * Options.Vegetation);
        Dessiner(touffe, herbe, Part(TOUFFES), o + av * 5, HERBE, 1.2f); Dessiner(caillou, gravier, Part(GRAVIER), o + av * 3, 26, 1.2f); int nh = 0; foreach (var e in Ecorce.Tous) if (e.Vivant) nh++; if (nh > 0) Dessiner(carre, regard, Mathf.Min(nh, 40) * FUMEE, o, 60, 5); Dessiner(limbe, feuille, Part(CHUTES), o + av * 3, FEUILLES, 7); Dessiner(carre, poussiere, Part(GRAINS), c + av * 9, POUSSIERE, 6.5f);
        if (foyer.w < 9) Dessiner(carre, braise, BRAISES, foyer, 20, 14); if (derniere < 6) Dessiner(carre, ame, AMES * GRAINS_AME, o, 60, 16);
    }
    /// One of each for the launch pictures of Orc.Start: souls, embers and glowing eyes wait for the first fight otherwise. None of them shows yet.
    public void Preparer(Vector3 p) { braise.SetVector(FOYER, foyer); ame.SetVectorArray(AME, ames); ame.SetFloatArray(AMET, amesT); foreach (var x in new[] { poussiere, regard, braise, ame }) Dessiner(carre, x, 1, p, 1, 1); Dessiner(limbe, feuille, 1, p, 1, 1); Dessiner(touffe, herbe, 1, p, 1, 1); Dessiner(caillou, gravier, 1, p, 1, 1); }
    static void Dessiner(Mesh m, Material x, int nb, Vector3 centre, float cote, float haut)
    {
        x.SetVector(CENTRE, new(centre.x, centre.z, cote, haut)); var p = new RenderParams(x) { worldBounds = new Bounds(new(centre.x, haut / 2, centre.z), new(cote + 2, haut + 2, cote + 2)), shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true }; Graphics.RenderMeshPrimitives(p, m, 0, nb);
    }

    // ------------------------------------------------------------------ shapes
    /// Blades side by side: x, side; y, place along; z, which one. The shader does the rest.
    static Mesh Lames(int nb, int rangs)
    {
        var v = new List<Vector3>(); var t = new List<int>(); for (int k = 0; k < nb; k++) for (int i = 0; i < rangs; i++) { int b = v.Count; float y = i / (rangs - 1f); v.Add(new(-1, y, k)); v.Add(new(1, y, k)); if (i < rangs - 1) t.AddRange(new[] { b, b + 1, b + 2, b + 1, b + 3, b + 2 }); }
        var m = new Mesh { name = "Lames" }; m.SetVertices(v); m.SetTriangles(t, 0); return m;
    }
    /// A dead tree, 7 to 10 m: roots that grip the stone, a trunk that twists, limbs broken by elbows, twigs like claws. Same family as the antlers of the husks.
    /// rangs: how far it branches, 3 down to the twigs, 1 for a burnt one; large: longer pieces, for a tree that stays far.
    static Mesh Arbre(int graine, int rangs = 3, float large = 1)
    {
        var h = new System.Random(graine * 7919); float Al(float a, float b) => a + (b - a) * (float)h.NextDouble(); Vector3 Boule() { Vector3 x; do x = new(Al(-1, 1), Al(-1, 1), Al(-1, 1)); while (x.sqrMagnitude > 1); return x; }
        var P = new List<Vector3>(); var N = new List<Vector3>(); var U = new List<Vector4>(); var W = new List<Vector4>(); var T = new List<int>(); int[] cotes = { 12, 8, 6, 4 }; float[] pas = { .22f, .24f, .22f, .20f }, noeud = { .20f, .34f, .42f, .46f };
        void Pousser(Vector3 p, Vector3 dir, float r, float l, int rang, float s0, bool racine)
        {
            int C = large > 1 ? cotes[rang] * 2 / 3 + 1 : cotes[rang], k = Mathf.Max(4, Mathf.CeilToInt(l / (pas[rang] * large))), b = P.Count; float id = (float)h.NextDouble(), ph = Al(0, 6), dl = l / k, tour = Al(-.5f, .5f); Vector3 virage = Boule(), bout = p, x = Vector3.Cross(dir, Mathf.Abs(dir.y) < .9f ? Vector3.up : Vector3.right).normalized; var suite = new List<System.Action>();
            for (int i = 0; i <= k; i++)
            {
                float q = i / (float)k, s = s0 + (rang == 0 ? .10f : .30f) * q * (racine ? 0 : 1), g = r * Mathf.Lerp(1, rang == 0 ? .58f : .22f, Mathf.Pow(q, .8f)) * (1 + .10f * Mathf.Sin(i * 1.7f + ph)); if (i == k) g *= rang == 0 ? .8f : .25f; float pied = rang == 0 ? Mathf.Exp(-i * dl / .42f) : 0;
                x = (x - dir * Vector3.Dot(x, dir)).normalized; var y = Vector3.Cross(dir, x);
                for (int c = 0; c <= C; c++) { float a = c * Mathf.PI * 2 / C, w = a + i * dl * tour, lobe = 1 + (rang == 0 ? .13f : .06f) * Mathf.Sin(3 * a + ph) + pied * (.55f + .55f * Mathf.Sin(5 * a + ph)); var n = x * Mathf.Cos(w) + y * Mathf.Sin(w); P.Add(p + n * (g * lobe)); N.Add(n); U.Add(new(c / (float)C, i * dl, g, s)); W.Add(new(n.x * g * lobe, n.y * g * lobe, n.z * g * lobe, id)); if (i < k && c < C) { int z = b + i * (C + 1) + c; T.AddRange(new[] { z, z + 1, z + C + 1, z + 1, z + C + 2, z + C + 1 }); } }
                // side shoots
                if (!racine && rang < rangs && i < k && q > (rang == 0 ? .52f : .22f)) { float chance = rang == 0 ? .34f : rang == 1 ? .50f : .62f; if (h.NextDouble() < chance) { Vector3 o = p, d = (Quaternion.AngleAxis(Al(0, 360), dir) * x * Al(.7f, 1.2f) + dir * Al(.35f, .8f) + Vector3.up * .18f).normalized; float gg = g * Al(.48f, .70f), ll = rang == 0 ? Al(1.8f, 3.2f) : rang == 1 ? Al(.9f, 1.9f) : Al(.35f, .95f); suite.Add(() => Pousser(o, d, gg, ll, rang + 1, s, false)); } }
                bout = p; virage = Vector3.Lerp(virage, Boule() * 1.6f, .38f); dir += virage * noeud[rang] + (racine ? Vector3.down * .10f : Vector3.up * (rang == 0 ? .10f : .05f)); if (racine && p.y < .02f) dir.y = Mathf.Max(dir.y, -.05f); dir.Normalize(); p += dir * dl;
            }
            // the trunk ends in a fork
            if (rang == 0 && !racine) { int f = 2 + h.Next(2); float a0 = Al(0, 360); for (int i = 0; i < f; i++) { var d = (dir * .8f + Quaternion.AngleAxis(a0 + i * 360f / f + Al(-25, 25), dir) * x * Al(.6f, 1.1f)).normalized; float gg = r * Al(.38f, .52f), ll = Al(2.6f, 4.2f); suite.Add(() => Pousser(bout - dir * .20f - d * .06f, d, gg, ll, 1, s0 + .10f, false)); } }
            foreach (var z in suite) z();
        }
        Pousser(new(0, -.12f, 0), (Vector3.up + new Vector3(Al(-.3f, .3f), 0, Al(-.3f, .3f))).normalized, Al(.27f, .36f), Al(2.7f, 4), 0, 0, false);
        int nr = 5 + h.Next(3); for (int i = 0; i < nr; i++) { float a = (i + Al(-.3f, .3f)) / nr * Mathf.PI * 2; var d = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); Pousser(d * .16f + Vector3.up * .24f, (d + Vector3.down * .28f).normalized, Al(.10f, .17f), Al(1.1f, 2.3f), 1, 0, true); }
        var m = new Mesh { name = "Arbre_" + graine, indexFormat = IndexFormat.UInt32 }; m.SetVertices(P); m.SetNormals(N); m.SetUVs(0, U); m.SetUVs(1, W); m.SetTriangles(T, 0); m.RecalculateBounds(); var bo = m.bounds; bo.Expand(1.5f); m.bounds = bo; m.UploadMeshData(false); return m;
    }
    /// A rock as a sculptor would start it: a ball cut by a few broad planes, then broken by finer noise. uv.x: worn edge above zero, hollow below. Fills the box of the rock it replaces.
    static Mesh Roc(Bounds boite, int graine, int finesse = 4)
    {
        var h = new System.Random(graine * 104729); float Al(float a, float b) => a + (b - a) * (float)h.NextDouble(); float t = (1 + Mathf.Sqrt(5)) / 2; var v = new List<Vector3>(); foreach (var x in new Vector3[] { new(-1, t, 0), new(1, t, 0), new(-1, -t, 0), new(1, -t, 0), new(0, -1, t), new(0, 1, t), new(0, -1, -t), new(0, 1, -t), new(t, 0, -1), new(t, 0, 1), new(-t, 0, -1), new(-t, 0, 1) }) v.Add(x.normalized);
        var f = new List<int> { 0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1 };
        for (int n = 0; n < finesse; n++) { var mil = new Dictionary<(int, int), int>(); int Mi(int a, int b) { var c = a < b ? (a, b) : (b, a); if (!mil.TryGetValue(c, out int i)) { mil[c] = i = v.Count; v.Add((v[a] + v[b]).normalized); } return i; } var g = new List<int>(); for (int i = 0; i < f.Count; i += 3) { int a = f[i], b = f[i + 1], c = f[i + 2], ab = Mi(a, b), bc = Mi(b, c), ca = Mi(c, a); g.AddRange(new[] { a, ab, ca, b, bc, ab, c, ca, bc, ab, bc, ca }); } f = g; }
        var plans = new (Vector3 d, float o)[13]; for (int i = 0; i < plans.Length; i++) { Vector3 d; do d = new(Al(-1, 1), Al(-.7f, 1), Al(-1, 1)); while (d.sqrMagnitude > 1 || d.sqrMagnitude < .1f); plans[i] = (d.normalized, Al(.66f, .90f)); }
        float gx = Al(0, 90); float B(Vector3 p, float e) { p = p * e + Vector3.one * gx; return (Mathf.PerlinNoise(p.x, p.y + p.z * .7f) + Mathf.PerlinNoise(p.y + 31, p.z + p.x * .6f) + Mathf.PerlinNoise(p.z + 67, p.x + p.y * .8f)) / 1.5f - 1; }
        for (int i = 0; i < v.Count; i++) { var p = v[i] * (1 + .16f * B(v[i], 1.1f)); foreach (var (d, o) in plans) { float e = Vector3.Dot(p, d) - o; if (e > 0) p -= d * e * .94f; } p += v[i] * (.040f * B(p, 3.1f) - .055f * Mathf.Pow(1 - Mathf.Abs(B(p, 2.2f)), 6) + .016f * B(p, 8)); v[i] = p; }
        // curvature: how far a point stands out of its neighbours
        var som = new Vector3[v.Count]; var nb = new int[v.Count]; for (int i = 0; i < f.Count; i += 3) for (int c = 0; c < 3; c++) { int a = f[i + c], b = f[i + (c + 1) % 3]; som[a] += v[b]; nb[a]++; som[b] += v[a]; nb[b]++; }
        var bo = new Bounds(v[0], Vector3.zero); foreach (var p in v) bo.Encapsulate(p); var m = new Mesh { name = "Roc_" + graine }; var fin = new Vector3[v.Count]; for (int i = 0; i < fin.Length; i++) { var p = v[i] - bo.center; fin[i] = boite.center + new Vector3(p.x / bo.extents.x * boite.extents.x, p.y / bo.extents.y * boite.extents.y, p.z / bo.extents.z * boite.extents.z); }
        m.vertices = fin; m.triangles = f.ToArray(); m.RecalculateNormals(); var no = m.normals; var uv = new Vector4[fin.Length]; for (int i = 0; i < uv.Length; i++) uv[i] = new(Mathf.Clamp(Vector3.Dot(v[i] - som[i] / nb[i], no[i]) * 55, -1, 1), 0, 0, 0); m.SetUVs(0, uv); m.RecalculateBounds(); return m;
    }
}
