using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

/// The oversized layers of the combo, made here and not in Blender: the exported arcs were drawn for the camera of the video and are seen edge-on from behind the orc. Ribbons that face the camera stay thick from anywhere. One prefab per retouch, same data and same player as the exported effects.
public static partial class Construire
{
    static System.Random de; static readonly List<JObjet> O = new(); static readonly List<JLum> Lu = new(); static readonly Dictionary<string, int> rangs = new(); static string groupe;
    static float Al(float a, float b) => a + (b - a) * (float)de.NextDouble();
    static Vector3 Rond(float angle, float r, float y = 0) => new(Mathf.Sin(angle) * r, y, Mathf.Cos(angle) * r);
    static float[] Aplatir(IEnumerable<Vector3> l) => l.SelectMany(v => new[] { v.x, v.y, v.z }).ToArray();
    static Canal Val(string n, params float[] d) => new() { n = n, l = d.Length, d = d };
    static Canal Suite(string n, int l, Func<float, float[]> f) => new() { n = n, l = l, d = Enumerable.Range(0, 331).SelectMany(i => f(i * Canal.PAS)).ToArray() };
    /// Curve through (v, value) pairs, eased between them.
    static float Lisse(float v, float[] k) { if (v <= k[0]) return k[1]; for (int i = 2; i < k.Length; i += 2) if (v < k[i]) return Mathf.SmoothStep(k[i - 1], k[i + 1], Mathf.InverseLerp(k[i - 2], k[i], v)); return k[^1]; }
    static Canal Cles(string n, params float[] k) => Suite(n, 1, v => new[] { Lisse(v, k) });
    static Canal Pos(float x, float y, float z) => Val("pos", x, y, z); static Canal Pos(Vector3 p) => Val("pos", p.x, p.y, p.z); static Canal Ech(float s) => Val("ech", s, s, s);

    static JObjet Ajouter(string nom, string mat, string genre, float v0, float v1, int rang, JObjet o, params Canal[] c)
    {
        o.nom = $"{groupe}_{nom}"; o.coup = groupe; o.mat = mat; o.genre = genre; o.v0 = v0; o.v1 = v1; o.props ??= new JProp[0]; o.uv ??= new float[0]; o.tv ??= new float[0]; var l = c.ToList();
        if (genre != "particules") { void Defaut(Canal d) { if (!l.Exists(x => x.n == d.n)) l.Add(d); } Defaut(Pos(0, 0, 0)); Defaut(Val("rot", 0, 0, 0, 1)); Defaut(Ech(1)); }
        o.canaux = l.ToArray(); rangs[o.nom] = rang; O.Add(o); return o;
    }
    /// Same mesh as an exported layer, with curves of its own.
    static void Copier(string modele, string nom, float v0, float v1, int rang, params Canal[] c)
    {
        var m = j.objets.First(o => o.nom == modele); var l = m.canaux.Where(x => x.d.Length <= x.l && !c.Any(y => y.n == x.n)).Concat(c).ToArray();
        Ajouter(nom, m.mat, m.genre, v0, v1, rang, new() { sommets = m.sommets, normales = m.normales, uv = m.uv, tv = m.tv, tris = m.tris, avance = m.avance }, l);
    }
    static void Lampe(string nom, Color c, Canal pos, Canal energie) => Lu.Add(new() { nom = $"{groupe}_{nom}", coup = groupe, couleur = new[] { c.r, c.g, c.b }, canaux = new[] { pos, energie } });
    static readonly Color FEU = new(1, .28f, .06f), OR = new(1, .55f, .18f);

    // ---- ribbon that faces the camera: normal = tangent, uv = (signed half-width, along, birth, side)
    static void Ruban(string nom, string mat, IList<Vector3> p, Func<float, float> large, Func<float, float> ne, float v0, float v1, int rang, params Canal[] c)
    {
        int n = p.Count; List<Vector3> V = new(), N = new(); List<float> U = new(), T = new(); List<int> I = new(); float L = 0;
        for (int i = 0; i < n; i++)
        {
            float a = i / (n - 1f), h = large(a); var t = (p[Mathf.Min(i + 1, n - 1)] - p[Mathf.Max(i - 1, 0)]).normalized; if (i > 0) L += Vector3.Distance(p[i], p[i - 1]);
            foreach (float s in new[] { -1f, -.5f, 0, .5f, 1 }) { V.Add(p[i]); N.Add(t); U.AddRange(new[] { s * h, a, 0, s }); T.Add(ne(a)); }
            if (i > 0) for (int k = 0; k < 4; k++) { int b = i * 5 + k, d = b - 5; I.AddRange(new[] { d, b, d + 1, d + 1, b, b + 1 }); }
        }
        Ajouter(nom, mat, "ruban", v0, v1, rang, new() { sommets = Aplatir(V), normales = Aplatir(N), uv = U.ToArray(), tv = T.ToArray(), tris = I.ToArray() }, c.Append(Val("longueur", L)).Concat(c.Any(x => x.n == "rayon") ? new Canal[0] : new[] { Val("rayon", .10f) }).ToArray());
    }
    static float Pointu(float a) => Mathf.Sqrt(Mathf.Clamp01((1 - a) / .16f));
    /// The blade at a video time, its tip pushed out by ext.
    static Vector3 Pointe(float v, float ext) { int k = Mathf.Clamp(Mathf.RoundToInt(v / .125f), 0, j.lame.Length / 6 - 1); Vector3 a = V3(j.lame, 2 * k), b = V3(j.lame, 2 * k + 1); return a + (b - a) * (1 + ext); }
    static List<Vector3> Course(float v0, float v1, float ext)
    {
        var l = new List<Vector3>(); const float P = .125f;
        for (float v = v0; v < v1; v += P) { Vector3 a = Pointe(v - P, ext), b = Pointe(v, ext), c = Pointe(v + P, ext), d = Pointe(v + 2 * P, ext); for (int i = 0; i < 3; i++) { float t = i / 3f; l.Add(.5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } } return l;
    }

    // ---- grains: position is a function of time, as in GN_FX_Balistique. Lives in seconds, births in video frames
    struct Un { public Vector3 p, v, axe; public float ne, vie, taille, tour; }
    static void Semis(string nom, string mat, int nb, int rang, Func<int, Un> f, float gravite = 0, float frein = 2.5f, float etire = 0, float sol = .01f, float turbulence = 0, bool carte = false, bool suivre = false, params Canal[] c)
    {
        var P = new List<float>(); static IEnumerable<float> B(Vector3 v) => new[] { -v.x, -v.z, v.y };
        for (int i = 0; i < nb; i++) { var g = f(i); P.AddRange(B(g.p)); P.AddRange(B(g.v)); P.AddRange(new[] { g.ne, g.vie, g.taille }); P.AddRange(B(g.axe)); P.AddRange(new[] { g.tour, Al(0, 1) }); }
        JProp X(string n, float v) => new() { n = n, v = v };
        Ajouter(nom, mat, "particules", -999, 9999, rang, new() { forme = carte ? "FX_Forme_Panneau" : mat == "MAT_Pierre" ? "FX_Forme_Pierre" : "FX_Forme_Eclat", points = P.ToArray(), nb = nb, props = new[] { X("gravite", gravite), X("frein", frein), X("etirement", etire), X("grossit", carte ? 1 : 0), X("sol", carte ? -5 : sol), X("turbulence", turbulence), X("panneau", carte ? 1 : 0), X("suivre", suivre ? 1 : 0) } }, c);
    }
    static void Etincelles(string nom, int nb, int rang, Func<int, Un> f, float gravite = 9.8f, float frein = 2.4f) => Semis(nom, "MAT_FX_Etincelle", nb, rang, f, gravite, frein, .95f, .01f, .5f, c: Val("trait", 1));
    static float Taille() => Al(0, 1) < .12f ? Al(.015f, .024f) : Al(.006f, .012f);

    [MenuItem("Orc/6 Demesure")] public static void Demesure()
    {
        Lire(); var fx = Shader.Find("Orc/FX"); bruit = AssetDatabase.LoadAssetAtPath<Texture3D>(R + "Effets/Bruit.asset");
        foreach (var (n, g, v) in new[] { ("Trainee", "TRAINEE", "_V_RUBAN"), ("Voile", "VOILE", null) })
        {
            string f = R + $"Materiaux/MAT_FX_{n}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(fx); AssetDatabase.CreateAsset(m, f); }
            m.shader = fx; m.shaderKeywords = v == null ? new[] { "_G_" + g } : new[] { "_G_" + g, v }; m.SetTexture("_Bruit", bruit); EditorUtility.SetDirty(m); mats["MAT_FX_" + n] = m;
        }
        var ro = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/MAT_Roche.mat"); if (!ro) { ro = new Material(Shader.Find("Orc/Solide")); AssetDatabase.CreateAsset(ro, R + "Materiaux/MAT_Roche.mat"); } ro.CopyPropertiesFromMaterial(AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/MAT_Rocher.mat")); ro.shaderKeywords = new[] { "_S_ROCHE" }; EditorUtility.SetDirty(ro); mats["MAT_Roche"] = ro;
        roches = JsonUtility.FromJson<J>(File.ReadAllText(R + "Effets/roches.json")).formes; var pierre = roches.First(x => x.nom == "FX_Forme_Pierre"); for (int i = 0; i < j.formes.Length; i++) if (j.formes[i].nom == pierre.nom) j.formes[i] = pierre; traits.Clear();
        O.Clear(); Lu.Clear(); rangs.Clear(); de = new System.Random(1626);
        groupe = "X1"; Croissant(); groupe = "X2"; Anneau(); groupe = "X3"; Charger(); groupe = "X4"; Exploser(); groupe = "X5"; Fendre(); groupe = "X6"; Gerbe();
        j.objets = O.ToArray(); j.lumieres = Lu.ToArray(); j.camera = new() { pos = new[] { 0, 4.2f, -8.6f }, vise = new[] { 0, 1.7f, 0 } };   // grains are sorted for the camera of the game, behind the orc
        var D = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Combo.asset"); var boite = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Demesure.asset");
        if (!boite) { boite = ScriptableObject.CreateInstance<Donnees>(); AssetDatabase.CreateAsset(boite, R + "Effets/Demesure.asset"); } foreach (var m in AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Demesure.asset").OfType<Mesh>().ToArray()) UnityEngine.Object.DestroyImmediate(m, true);
        D.demesure = new[] { "X1", "X2", "X3", "X4", "X5", "X6" }.Select(g => Groupe(g, boite, rangs, null)).ToArray(); var pf = PrefabUtility.LoadPrefabContents(R + "Effets/FX_X5.prefab"); var cr = pf.AddComponent<Crevasse>(); (cr.carte, cr.champs) = Cuire(V3(j.impact)); cr.tete = teteFaille; cr.chaleur = chaleurFaille; PrefabUtility.SaveAsPrefabAsset(pf, R + "Effets/FX_X5.prefab"); PrefabUtility.UnloadPrefabContents(pf); EditorUtility.SetDirty(D); AssetDatabase.SaveAssets();
    }
    static Canal teteFaille, chaleurFaille;

    // ------------------------------------------------------------------ blow 1: thick trail, and a crescent that flies ahead
    static void Croissant()
    {
        // cut before the blade climbs over the head: seen from behind, that end was a fin standing in the sky
        const float FIN = 9.4f; static float Ne(float a) => 6.9f + a * (FIN - 6.9f);
        Ruban("Trainee", "MAT_FX_Trainee", Course(6.9f, FIN, .45f), a => (.20f + .50f * Mathf.Pow(a, .7f)) * Pointu(a), Ne, 6, 18, 310, Val("graine", 3), Val("vie", 8), Val("force", 1.0f), Val("opacite", .9f));
        Ruban("Coeur", "MAT_FX_Trainee", Course(6.9f, FIN, .30f), a => (.06f + .16f * a) * Pointu(a), Ne, 6, 15, 311, Val("graine", 9), Val("vie", 5), Val("force", 1.3f), Val("trait", 1));
        // one crescent, lying at knee height, gone before the second blow: higher up it read as a blade hanging in the air
        const float R = 3.1f, B = 1.5f, H = .42f; static Vector3 Arc(float t) => new(Mathf.Sin(t) * R, 0, Mathf.Cos(t) * B - 1.1f);
        Ruban("Vague", "MAT_FX_Trainee", Enumerable.Range(0, 61).Select(i => Arc((i / 30f - 1) * 1.45f)).ToList(), a => .02f + .40f * Mathf.Pow(Mathf.Sin(a * Mathf.PI), .6f), a => 9 - 8 * Mathf.Pow(Mathf.Abs(2 * a - 1), 2.5f), 9.7f, 21, 320, Suite("pos", 3, v => new[] { 0, H, Orc.Vol(v) }), Suite("ech", 3, v => new[] { Lisse(v, new float[] { 9.5f, .7f, 12, 1 }), 1, 1 }), Val("graine", 21), Val("vie", 13), Val("force", 1.4f), Val("opacite", .95f));
        Vector3 Bord(float v, float haut) => Arc(Al(-1.3f, 1.3f)) + new Vector3(0, haut, Orc.Vol(v));
        Etincelles("Etincelles", 90, 330, i => { float v = Al(9.7f, 17); return new() { p = Bord(v, Al(.1f, .7f)), v = new(Al(-1.5f, 1.5f), Al(.5f, 3), Al(2, 9)), ne = v, vie = Al(.2f, .5f), taille = Taille() }; }, 5);
        Semis("Feu", "MAT_FX_Feu", 60, 318, i => { float v = Al(9.7f, 17); return new() { p = Bord(v, Al(.15f, .4f)), v = new(Al(-.3f, .3f), Al(.4f, 1.3f), Al(1, 3)), axe = new(0, 0, 1), ne = v, vie = Al(.15f, .35f), taille = Al(.35f, .8f), tour = Al(0, 6.3f) }; }, carte: true);
        Lampe("Lumiere", FEU, Suite("pos", 3, v => new[] { 0, .9f, Orc.Vol(v) }), Cles("energie", 8, 0, 9.5f, 1500, 14, 900, 20, 0));
    }

    // ------------------------------------------------------------------ blow 2: two rings of fire around the orc. Nothing on the floor: tried and rejected
    static void Anneau()
    {
        const float v0 = 20.3f, v1 = 26.4f; float Ne(float a) => v0 + a * (v1 - v0);
        Ruban("Grand", "MAT_FX_Trainee", Course(v0, v1, .72f), a => (.14f + .46f * Mathf.Pow(a, .5f)) * Pointu(a), Ne, 20, 36, 310, Val("graine", 5), Val("vie", 9), Val("force", 1.1f), Val("opacite", .95f));
        Ruban("Grand_Coeur", "MAT_FX_Trainee", Course(v0, v1, .66f), a => (.04f + .14f * a) * Pointu(a), Ne, 20, 33, 312, Val("graine", 13), Val("vie", 6), Val("force", 1.4f), Val("trait", 1));
        Ruban("Petit", "MAT_FX_Trainee", Course(v0 + .6f, v1, .30f).Select(p => p + Vector3.up * .35f).ToList(), a => (.08f + .26f * Mathf.Pow(a, .5f)) * Pointu(a), a => v0 + .6f + a * (v1 - v0 - .6f), 20, 35, 311, Val("graine", 41), Val("vie", 8), Val("force", .9f), Val("opacite", .7f), Val("trou", .06f));
        // tongues that keep turning with the blow
        Semis("Langues", "MAT_FX_Feu", 90, 309, i => { float v = Al(21, 26); var p = Pointe(v, Al(.3f, .85f)); var s = (Pointe(v + .125f, .8f) - Pointe(v - .125f, .8f)).normalized; return new() { p = p, v = s * Al(2, 5) + Vector3.up * Al(-.5f, .5f), axe = s, ne = v, vie = Al(.2f, .4f), taille = Al(.4f, .9f), tour = Al(-.3f, .3f) }; }, carte: true, suivre: true);
        Semis("Poussiere", "MAT_FX_Poussiere", 22, 30, i => { float a = i * 2.39996f; return new() { p = Rond(a, Al(2, 3.2f), .3f), v = Rond(a, Al(6, 11), Al(.2f, .8f)), ne = Al(23, 25), vie = Al(.6f, 1.1f), taille = Al(.7f, 1.3f), tour = Al(0, 6.3f) }; }, 0, 3, carte: true);
        Etincelles("Etincelles", 320, 330, i => { float v = Al(20.5f, 27.5f); var p = Pointe(v, Al(.2f, .85f)); var s = (Pointe(v + .125f, .8f) - Pointe(v - .125f, .8f)).normalized; return new() { p = p, v = s * Al(5, 15) + Vector3.up * Al(-1, 4), ne = v, vie = Al(.3f, .9f), taille = Taille() }; }, 7);
        Lampe("Lumiere", FEU, Suite("pos", 3, v => { var p = Pointe(Mathf.Clamp(v, v0, v1), .3f); return new[] { p.x, 1.3f, p.z }; }), Cles("energie", 20, 0, 22, 1300, 27, 1800, 34, 700, 48, 0));
    }

    // ------------------------------------------------------------------ before blow 3: the night closes in, everything flies to the blade
    static void Charger()
    {
        float[] carre = { -1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1 }; Ajouter("Voile", "MAT_FX_Voile", "maille", 36, 62, -5, new() { sommets = carre, normales = new float[] { 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0 }, uv = new float[] { -1, -1, 1, -1, 1, 1, -1, 1 }, tris = new[] { 0, 2, 1, 0, 3, 2 } }, Cles("opacite", 37, 0, 50, .80f, 55.5f, .86f, 57, .35f, 62, 0));
        Copier("FX_C3_Lave", "Fissures", 37, 66, 10, Pos(0, .012f, .2f), Ech(1.7f), Val("trait", 1), Cles("chaleur", 37, .3f, 46, .34f, 55, .7f, 66, .4f), Cles("fondu", 37, 0, 47, 1, 57, 1, 66, 0));
        Vector3 Vers(float v) => Pointe(Mathf.Clamp(v, 36, 52), 0);
        Un Aspire(float r0, float r1, float vie0, float vie1, float t) { float ne = Al(35, 49), vie = Al(vie0, vie1); var p = Rond(Al(0, 6.3f), Al(r0, r1), Al(.05f, 2.6f)); var b = Vers(ne + vie * 30); return new() { p = p, v = (b - p) / vie, axe = (b - p).normalized, ne = ne, vie = vie, taille = t, tour = Al(-.2f, .2f) }; }
        Semis("Braises", "MAT_FX_Etincelle", 520, 330, i => Aspire(2.5f, 6, .30f, .60f, Taille() * .9f), 0, .01f, .40f, c: Val("trait", 1));
        Semis("Pierres", "MAT_Pierre", 60, 0, i => new() { p = Rond(Al(0, 6.3f), Al(.9f, 4.2f), .03f), v = new(0, Al(.3f, 1.3f), 0), axe = new(Al(-1, 1), Al(-1, 1), Al(-1, 1)), ne = Al(39, 49), vie = Al(.55f, .9f), taille = Al(.04f, .12f) }, -2.2f, 1, c: Val("chaude", 0));
        Lampe("Lumiere", OR, Suite("pos", 3, v => { var p = Vers(v); return new[] { p.x, p.y + 1, p.z - 1.5f }; }), Cles("energie", 37, 0, 46, 80, 55, 260, 57, 0)); Lampe("Sol", FEU, Pos(0, .5f, .2f), Cles("energie", 40, 0, 55, 450, 62, 200, 76, 0));
    }
    // ------------------------------------------------------------------ blow 3: the blast and its pillar
    static void Exploser()
    {
        Vector3 I = V3(j.impact);   // no trail for the fall of the blade: from behind it is a spear of fire standing in the sky
        // speed lines of the shock picture, long enough to leave the screen
        Copier("FX_C3_Choc", "Choc", 56, 57, 0, Ech(1.9f));
        // blast
        Copier("FX_C3_Halo", "Halo", 57, 72, 350, Pos(I + Vector3.up * .9f), Suite("ech", 3, v => { float s = Lisse(v, new float[] { 57, 4.6f, 60, 4.2f, 72, 4 }); return new[] { s, s, s }; }), Cles("force", 57, 2.2f, 58.2f, 1, 61, .55f, 72, 0)); Copier("FX_C3_Etoile", "Etoile", 57, 64, 351, Pos(I + Vector3.up * .9f), Suite("ech", 3, v => { float s = Lisse(v, new float[] { 57, 8, 64, 3 }); return new[] { s, s, s }; }), Cles("force", 57, 4, 61, 0));
        // slabs of the crater, torn out all around
        for (int i = 0; i < 11; i++) { float a = i * .5712f + Al(-.16f, .16f), e = Al(.75f, 1.15f), r = Al(1.25f, 1.6f); if (Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, 0)) < 20) r += .3f; var q = Quaternion.AngleAxis(a * Mathf.Rad2Deg, Vector3.up) * Quaternion.Euler(Al(24, 62), 0, Al(-14, 14)) * Quaternion.Euler(0, Al(0, 360), 0); Roche($"Roche_{i}", i, 57 + Al(0, .8f), I + Rond(a, r, .06f), q, new Vector3(e, e * Al(.9f, 1.3f), e), .8f); }
        Copier("FX_C3_Couronne_Sombre", "Couronne_Sombre", 57, 90, 20, Pos(I + Vector3.up * .03f), Val("graine", 61), Val("vie", 30), Ech(1.75f)); Copier("FX_C3_Couronne", "Couronne", 57, 84, 21, Pos(I + Vector3.up * .04f), Val("graine", 67), Val("vie", 18), Val("force", .8f), Ech(1.7f));
        Copier("FX_C3_Onde", "Onde", 57, 84, 22, Pos(I + Vector3.up * .05f), Val("graine", 71), Val("vie", 12), Val("rayon", 4.6f), Val("force", .8f), Ech(1.9f)); Copier("FX_C3_Onde", "Replique", 63, 90, 23, Pos(I + Vector3.up * .06f), Val("graine", 73), Val("vie", 17), Val("t0", 62.5f), Val("rayon", 4.6f), Val("force", .8f), Ech(1.7f));
        // pillar: three sleeves, wide and slow outside, narrow and white inside
        foreach (var (n, r, h, f, v, g) in new[] { ("Large", 2.6f, 8.5f, .8f, 40f, 81f), ("Moyen", 1.7f, 10f, 1.2f, 36f, 83f), ("Coeur", .8f, 11f, 2f, 30f, 89f) }) Copier("FX_C3_Geyser_1_a", "Pilier_" + n, 57, 57 + v, 315, Pos(I), Val("graine", g), Val("force", f), Val("vie", v), Val("t0", 56.5f), Suite("ech", 3, x => { float k = 1 - Mathf.Exp(-(x - 56.2f) * .55f); float s = r * (.55f + .45f * k); return new[] { s, h * Mathf.Max(k, .01f), s }; }));
        Semis("Boule", "MAT_FX_Feu", 105, 316, i => { float a = i * 2.39996f, h = Al(0, 1); return new() { p = I + Rond(a, Al(.2f, 1.2f), Al(.2f, .9f)), v = Rond(a, Al(2, 11) * (1 - h * .6f), Al(1, 4) + h * 15), axe = new(0, 0, Al(-1, 1)), ne = 55.5f + 11 * Al(0, 1) * Al(0, 1), vie = Al(.45f, 1.15f), taille = Al(.8f, 2), tour = Al(0, 6.3f) }; }, -1.5f, 3, turbulence: .4f, carte: true);
        Semis("Fumee", "MAT_FX_Fumee", 12, 314, i => { float a = i * 2.39996f, h = Al(0, 1); return new() { p = I + Rond(a, Al(.4f, 1.8f), Al(.3f, 1)), v = Rond(a, Al(3, 8) * (1 - h * .5f), Al(.5f, 2) + h * 8), axe = new(0, 0, Al(-.5f, .5f)), ne = Al(66, 78), vie = Al(.7f, 1.3f), taille = Al(1.2f, 2.6f), tour = Al(0, 6.3f) }; }, -.4f, 1.8f, turbulence: .25f, carte: true, c: Cles("lueur", 57, 1.6f, 75, .8f, 110, .1f));
        Semis("Souffle", "MAT_FX_Poussiere", 34, 40, i => { float a = i * 2.39996f; return new() { p = I + Rond(a, Al(1, 2), .35f), v = Rond(a, Al(12, 24), Al(.2f, 1.2f)), ne = Al(56, 58), vie = Al(.8f, 1.6f), taille = Al(1, 2.2f), tour = Al(0, 6.3f) }; }, 0, 3, carte: true);
        Etincelles("Etincelles", 620, 330, i => { float a = Al(0, 6.3f); return new() { p = I + Rond(a, Al(0, .8f), Al(.1f, .5f)), v = Rond(a, Al(3, 17), Al(3, 19)), ne = Al(56, 59), vie = Al(.5f, 1.7f), taille = Taille() * 1.25f }; }, 10, 1.6f);
        Etincelles("Braises", 260, 331, i => { float a = Al(0, 6.3f); return new() { p = I + Rond(a, Al(0, 5), Al(.05f, .6f)), v = Rond(a, Al(0, 1.5f), Al(.6f, 3)), ne = Al(60, 100), vie = Al(1, 2.4f), taille = Al(.008f, .018f) }; }, -.8f, .8f);
        Semis("Roches", "MAT_Pierre", 110, 0, i => { float a = Al(0, 6.3f), t = Al(0, 1); return new() { p = I + Rond(a, Al(.3f, 1.6f), .1f), v = Rond(a, Al(2, 9), Al(5, 14)), axe = new(Al(-1, 1), Al(-1, 1), Al(-1, 1)), ne = Al(56, 58), vie = Al(1.4f, 2.6f), taille = t * t * .16f + .04f }; }, 14, .5f, 0, .05f, c: Val("chaude", 0));
        Lampe("Flash", OR, Pos(I + Vector3.up * 2.4f), Cles("energie", 56.5f, 0, 57, 9000, 60, 6000, 68, 2600, 84, 0)); Lampe("Cratere", FEU, Pos(I + Vector3.up * .6f), Cles("energie", 57, 0, 60, 1500, 80, 900, 130, 0));
    }

    // ------------------------------------------------------------------ after blow 3: the floor splits ahead, one geyser after the other
    static void Fendre()
    {
        Vector3 I = V3(j.impact); const int RANGS = Orc.GEYSERS / 3; float fond = (Orc.Geyser(Orc.GEYSERS - 1).p - I).magnitude + 1.4f;
        List<Vector3> Brise(Vector3 a, Vector3 b, float e) { var l = new List<Vector3> { a, b }; for (int n = 0; n < 3; n++, e *= .55f) for (int i = l.Count - 1; i > 0; i--) l.Insert(i, (l[i] + l[i - 1]) / 2 + new Vector3(Al(-1, 1), 0, Al(-1, 1)) * e); return l; }
        void Bande(List<Vector3> p, float l0, float l1) => Tracer(p, l0, l1, x => (x - I).magnitude / fond);
        for (int b = 0; b < 3; b++)
        {
            var ligne = new List<Vector3> { I }; for (int i = 0; i < RANGS; i++) ligne.Add(Orc.Geyser(3 * i + b).p); var sens = (ligne[^1] - I).normalized; ligne.Add(ligne[^1] + sens * 1.4f);
            var P = new List<Vector3>(); for (int i = 1; i < ligne.Count; i++) { var l = Brise(ligne[i - 1], ligne[i], .22f); P.AddRange(i == 1 ? l : l.Skip(1)); } Bande(P, .57f, .30f);
            for (int i = 0; i < 9; i++) { var a = P[3 + de.Next(P.Count - 5)]; float s = i % 2 * 2 - 1; Bande(Brise(a, a + Quaternion.Euler(0, s * Al(35, 75), 0) * sens * Al(.8f, 2), .22f), .19f, .02f); }
        }
        for (int i = 0; i < 9; i++) { float a = 1.05f + i * .52f; var d = Rond(a, 1); Bande(Brise(I + d * .6f, I + d * Al(1.8f, 3.1f), .20f), .20f, .015f); }
        chaleurFaille = Cles("chaleur", 57, 1.25f, 76, 1.05f, 105, .88f, 135, .62f, 160, .18f); teteFaille = (Suite("tete", 1, v => new[] { Mathf.Clamp((v - 57) / (Orc.Geyser(Orc.GEYSERS - 1).v - 57) * 1.05f, 0, 1.1f) }));
        for (int i = 0; i < Orc.GEYSERS; i++)
        {
            var (v0, p) = Orc.Geyser(i); int rg = i / 3; float h = 3.2f + rg * .9f, r = .9f + rg * .14f;
            foreach (var (n, l, f, g) in new[] { ("a", 1.6f, .9f, 3), ("b", .8f, 1.6f, 11) }) Copier("FX_C3_Geyser_1_a", $"Geyser_{i}_{n}", v0, v0 + 20, 300 - rg * 12 - i % 3 * 3, Pos(p), Val("graine", g + i * 5), Val("force", f), Val("vie", 22), Val("t0", v0 - .5f), Suite("ech", 3, v => { float k = 1 - Mathf.Exp(-(v - v0 + .4f) * .7f), s = l * r * (.5f + .5f * k); return new[] { s, h * Mathf.Max(k, .01f), s }; }));
            Copier("FX_C3_Onde", $"Onde_{i}", v0, v0 + 14, 24, Pos(p + Vector3.up * .05f), Val("graine", 7 * i), Val("vie", 11), Val("t0", v0 - .3f), Val("rayon", 3), Val("force", 1), Ech(.95f));
            // slabs lifted by the geyser on both sides: they pivot on their far edge
            { int b = i % 3; var pr = rg > 0 ? Orc.Geyser(i - 3).p : I; var av = (p - pr).normalized; var cote = Vector3.Cross(Vector3.up, av); for (int k = 0; k < 2; k++) { float s = (k + i) % 2 * 2 - 1, t = v0 + Al(-.5f, 1), e = Al(.62f, 1.0f) * (1 - rg * .05f), an = Al(26, 64); var q = Quaternion.AngleAxis(-an * s, av) * Quaternion.Euler(Al(-12, 12), Al(0, 360), 0); Roche($"Roche_{i}_{k}", i * 3 + k, t, p + cote * (s * Al(.72f, 1.0f)) + av * Al(-.8f, .8f) + Vector3.up * .03f, q, new Vector3(e, e * Al(.9f, 1.3f), e), .75f); } }
        }
        (float v, Vector3 p) G() => Orc.Geyser(de.Next(Orc.GEYSERS));
        Semis("Feu", "MAT_FX_Feu", 150, 304, i => { var g = Orc.Geyser(i % Orc.GEYSERS); float a = Al(0, 6.3f); return new() { p = g.p + Rond(a, Al(0, .6f), .2f), v = Rond(a, Al(.5f, 4), Al(3, 14)), axe = new(0, 0, Al(-1, 1)), ne = g.v + Al(-1, 4), vie = Al(.35f, .8f), taille = Al(.5f, 1.2f), tour = Al(0, 6.3f) }; }, -1, 2.6f, turbulence: .4f, carte: true);
        Semis("Fumee", "MAT_FX_Fumee", 10, 303, i => { var g = Orc.Geyser(i % Orc.GEYSERS); float a = Al(0, 6.3f); return new() { p = g.p + Rond(a, Al(.1f, .9f), .4f), v = Rond(a, Al(.8f, 3), Al(1.5f, 6)), axe = new(0, 0, Al(-.5f, .5f)), ne = g.v + Al(8, 16), vie = Al(.6f, 1.1f), taille = Al(.7f, 1.6f), tour = Al(0, 6.3f) }; }, -.4f, 1.6f, turbulence: .25f, carte: true, c: Cles("lueur", 57, 1, 90, .4f, 110, 0));
        // low flames that stay in the cracks
        Semis("Brasier", "MAT_FX_Feu", 90, 60, i => { var g = Orc.Geyser(i % Orc.GEYSERS); var p = Vector3.Lerp(I, g.p, Al(.35f, 1.1f)); return new() { p = p + new Vector3(Al(-.25f, .25f), .12f, Al(-.25f, .25f)), v = new(Al(-.2f, .2f), Al(.5f, 1.6f), Al(-.2f, .2f)), axe = new(0, 0, Al(-1, 1)), ne = Al(68, 118), vie = Al(.35f, .7f), taille = Al(.14f, .36f), tour = Al(-.5f, .5f) }; }, -.6f, carte: true);
        Etincelles("Etincelles", 520, 332, i => { var g = G(); float a = Al(0, 6.3f); return new() { p = g.p + Rond(a, Al(0, .4f), .1f), v = Rond(a, Al(1, 8), Al(4, 17)), ne = g.v + Al(0, 3), vie = Al(.5f, 1.4f), taille = Taille() * 1.15f }; }, 10, 1.6f);
        Semis("Roches", "MAT_Pierre", 80, 0, i => { var g = G(); float a = Al(0, 6.3f), t = Al(0, 1); return new() { p = g.p + Rond(a, Al(.1f, .6f), .1f), v = Rond(a, Al(1, 5), Al(4, 11)), axe = new(Al(-1, 1), Al(-1, 1), Al(-1, 1)), ne = g.v + Al(0, 1), vie = Al(1.2f, 2.2f), taille = t * t * .14f + .03f }; }, 14, .5f, 0, .05f, c: Val("chaude", 0));
        for (int b = 0; b < 3; b++) { int B = b; Lampe("Front_" + b, FEU, Suite("pos", 3, v => { float k = Mathf.Clamp((v - Orc.Geyser(B).v) / (Orc.Geyser(3).v - Orc.Geyser(0).v), 0, RANGS - 1); var p = Vector3.Lerp(Orc.Geyser(3 * (int)k + B).p, Orc.Geyser(3 * Mathf.Min((int)k + 1, RANGS - 1) + B).p, k - (int)k); return new[] { p.x, 1.5f, p.z }; }), Cles("energie", 57, 0, 60, 2200, 72, 2200, 84, 900, 120, 420, 150, 0)); }
    }

    // ------------------------------------------------------------------ on every monster hit: born at time 0, at its chest
    static void Gerbe()
    {
        Copier("FX_C2_Halo", "Halo", 0, 7, 352, Pos(0, 0, 0), Ech(1.2f), Cles("force", 0, .75f, 6, 0)); Copier("FX_C2_Etoile", "Etoile", 0, 4, 353, Pos(0, 0, 0), Ech(2.6f), Cles("force", 0, 1.3f, 4, 0));
        Etincelles("Etincelles", 90, 333, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, .1f), v = Rond(a, Al(1, 7), Al(-1, 7)) + Vector3.forward * Al(0, 7), ne = Al(0, 1), vie = Al(.3f, .9f), taille = Taille() }; });
        Semis("Feu", "MAT_FX_Feu", 12, 317, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(0, .3f), Al(-.4f, .4f)), v = Rond(a, Al(.5f, 2.5f), Al(.5f, 3)) + Vector3.forward * 1.5f, axe = new(0, 0, Al(-1, 1)), ne = Al(-1, 1), vie = Al(.15f, .32f), taille = Al(.4f, .9f), tour = Al(0, 6.3f) }; }, -1, carte: true);
        Lampe("Lumiere", OR, Pos(0, .2f, 0), Cles("energie", 0, 320, 9, 0));
    }
}
