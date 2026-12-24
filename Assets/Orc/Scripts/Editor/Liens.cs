using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

/// The link of the orc: the bead taken from his own necklace, the mask that hides the necklace while he uses it, the golden materials, and the effects. Same layers as Demesure.cs in the third palette. Time 0 is the instant it happens; +Z is where it goes.
public static partial class Construire
{
    static readonly Color DORE = new(1, .56f, .12f);
    [MenuItem("Orc/10 Lien")] public static void Liens()
    {
        Lire(); bruit = AssetDatabase.LoadAssetAtPath<Texture3D>(R + "Effets/Bruit.asset"); var D = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Combo.asset"); var fx = Shader.Find("Orc/FX");
        Material M(string nom, Shader s, params string[] cles) { string f = R + $"Materiaux/{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(s); AssetDatabase.CreateAsset(m, f); } m.shader = s; m.shaderKeywords = cles; m.SetTexture("_Bruit", bruit); EditorUtility.SetDirty(m); return mats[nom] = m; }
        foreach (var (n, g, v) in new[] { ("Etincelle", "ETINCELLE", "_V_GRAIN"), ("Halo", "HALO", "_V_CARTE"), ("Etoile", "ETOILE", "_V_CARTE"), ("Onde", "ONDE", null), ("Trainee", "TRAINEE", "_V_RUBAN") }) M($"MAT_FX_{n}_Or", fx, v == null ? new[] { "_G_" + g } : new[] { "_G_" + g, v }).SetFloat("_Froid", 2); mats["MAT_FX_Etincelle_Or"].SetFloat("_Coeur", 1);
        D.fil = M("MAT_FX_Lien", Shader.Find("Orc/Lien")); D.paillette = M("MAT_FX_Paillette", Shader.Find("Orc/Lueur")); D.paillette.SetFloat("_Force", 5); D.paillette.SetVector("_Teinte", new Vector4(1, .60f, .15f, 1));
        var boite = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Lien.asset"); if (!boite) { boite = ScriptableObject.CreateInstance<Donnees>(); AssetDatabase.CreateAsset(boite, R + "Effets/Lien.asset"); } foreach (var m in AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Lien.asset").OfType<Mesh>().ToArray()) Object.DestroyImmediate(m, true);
        Egrainer(D, boite); O.Clear(); Lu.Clear(); rangs.Clear(); de = new System.Random(108); groupe = "X_LienNoeud"; Nouer(1); groupe = "X_LienClaque"; Nouer(2.4f); Claquer(); groupe = "X_LienDrague"; Draguer(); groupe = "X_LienCoupe"; Couper();
        j.objets = O.ToArray(); j.lumieres = Lu.ToArray(); j.camera = new() { pos = new[] { 0, 4.2f, -8.6f }, vise = new[] { 0, 1.7f, 0 } };
        D.liens = new[] { "X_LienNoeud", "X_LienClaque", "X_LienDrague", "X_LienCoupe" }.Select(g => Groupe(g, boite, rangs, null)).ToArray(); foreach (var e in D.liens) { e.fin = 45; EditorUtility.SetDirty(e); } EditorUtility.SetDirty(D); AssetDatabase.SaveAssets();
    }
    /// A bead is a sphere of 952 triangles, the ring between two is a lathe of 176: see build_beads in gear.py.
    static void Egrainer(Donnees D, Object boite)
    {
        var r = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Modele/Orc.fbx").GetComponentsInChildren<SkinnedMeshRenderer>().First(x => x.name == "Orc_Corps"); var m = r.sharedMesh; Vector3[] V = m.vertices, N = m.normals; int[] T = m.triangles, par = Enumerable.Range(0, V.Length).ToArray(); List<Vector4> a = new(), b = new(), c = new(); m.GetUVs(0, a); m.GetUVs(1, b); m.GetUVs(2, c);
        int F(int i) { while (par[i] != i) i = par[i] = par[par[i]]; return i; } var vus = new Dictionary<Vector3Int, int>(); for (int i = 0; i < V.Length; i++) { var k = Vector3Int.RoundToInt(V[i] * 50000); if (vus.TryGetValue(k, out int q)) par[F(i)] = F(q); else vus[k] = i; } for (int i = 0; i < T.Length; i += 3) { par[F(T[i])] = F(T[i + 1]); par[F(T[i + 1])] = F(T[i + 2]); }
        var P = Enumerable.Range(0, T.Length / 3).GroupBy(i => F(T[3 * i])).Select(g => { var s = g.SelectMany(i => new[] { T[3 * i], T[3 * i + 1], T[3 * i + 2] }).ToArray(); var z = new Bounds(V[s[0]], Vector3.zero); foreach (int i in s) z.Encapsulate(V[i]); return (n: s.Length / 3, s, z); }).ToArray(); float e = r.transform.lossyScale.x;
        var boules = P.Where(p => p.n == 952 && Mathf.Abs(p.z.size.x - .112f) < .008f && Mathf.Abs(p.z.size.y - .112f) < .008f).ToArray(); var anneaux = P.Where(p => p.n == 176 && p.z.size.magnitude < .075f && boules.Any(q => Vector3.Distance(q.z.center, p.z.center) < .1f)).ToArray(); Debug.Log($"LIEN {boules.Length} perles, {anneaux.Length} anneaux, echelle {e}"); if (boules.Length < 15 || anneaux.Length < 15) throw new System.Exception("Orc_Corps: beads not found");
        // one bead with its ring, the ring towards +Z
        var o = boules[0]; var an = anneaux.OrderBy(p => Vector3.Distance(p.z.center, o.z.center)).First(); var tour = Quaternion.Inverse(Quaternion.LookRotation(an.z.center - o.z.center)); var ids = o.s.Concat(an.s).Distinct().ToList(); var nu = ids.Select((x, i) => (x, i)).ToDictionary(x => x.x, x => x.i);
        var perle = new Mesh { name = "Perle" }; perle.SetVertices(ids.Select(i => tour * (V[i] - o.z.center)).ToList()); perle.SetNormals(ids.Select(i => tour * N[i]).ToList()); perle.SetUVs(0, ids.Select(i => a[i]).ToList()); perle.SetUVs(1, ids.Select(i => b[i]).ToList()); perle.SetUVs(2, ids.Select(i => c[i]).ToList()); perle.SetTriangles(o.s.Concat(an.s).Select(i => nu[i]).ToArray(), 0); perle.RecalculateBounds(); AssetDatabase.AddObjectToAsset(perle, boite); D.perle = perle;
        // where the necklace is on the atlas: the texel of each of its points. The shader asks point by point, nothing more is needed
        const int K = 2048; var pix = new byte[K * K]; int Case(int i) => Mathf.Clamp((int)(a[i].y * K), 0, K - 1) * K + Mathf.Clamp((int)(a[i].x * K), 0, K - 1); var siens = new HashSet<int>(); foreach (var p in boules.Concat(anneaux)) foreach (int i in p.s) { siens.Add(i); pix[Case(i)] = 255; }
        // nothing else of the body may sit on it
        int intrus = Enumerable.Range(0, V.Length).Count(i => pix[Case(i)] > 0 && !siens.Contains(i)); Debug.Log($"LIEN points du corps caches par erreur : {intrus}"); if (intrus > 0) throw new System.Exception("the mask of the necklace hides something else");
        string f = R + "Textures/T_Orc_Collier.png"; var tx = new Texture2D(K, K, TextureFormat.R8, false); tx.SetPixelData(pix, 0); System.IO.File.WriteAllBytes(f, tx.EncodeToPNG()); AssetDatabase.ImportAsset(f); var im = (TextureImporter)AssetImporter.GetAtPath(f); im.sRGBTexture = false; im.mipmapEnabled = false; im.filterMode = FilterMode.Point; im.wrapMode = TextureWrapMode.Clamp; im.textureType = TextureImporterType.SingleChannel; var se = new TextureImporterSettings(); im.ReadTextureSettings(se); se.singleChannelComponent = TextureImporterSingleChannelComponent.Red; im.SetTextureSettings(se); im.textureCompression = TextureImporterCompression.Uncompressed; im.SaveAndReimport();
        var corps = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/MAT_Orc_Corps.mat"); string g = R + "Materiaux/MAT_Perles.mat"; var mp = AssetDatabase.LoadAssetAtPath<Material>(g); if (!mp) { mp = new Material(corps); AssetDatabase.CreateAsset(mp, g); } mp.CopyPropertiesFromMaterial(corps); mp.shaderKeywords = corps.shaderKeywords; mp.SetTexture("_Collier", null); mp.SetFloat("_Lueur", .9f); EditorUtility.SetDirty(mp); D.matPerle = mp; corps.SetTexture("_Collier", AssetDatabase.LoadAssetAtPath<Texture2D>(f)); EditorUtility.SetDirty(corps);
    }
    /// The thread closes on a chest: a flash, sparks thrown around like a ring that tightens, chips of bark.
    static void Nouer(float k)
    {
        Copier("FX_C2_Halo", "Halo", 0, 6, 352, Pos(0, 0, 0), Ech(.75f * Mathf.Sqrt(k)), Cles("force", 0, .8f, 5, 0)); Copier("FX_C2_Etoile", "Etoile", 0, 4, 353, Pos(0, 0, 0), Ech(1.5f * k), Cles("force", 0, 1.1f, 4, 0));
        Etincelles("Etincelles", (int)(46 * k), 333, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, .45f, Al(-.08f, .08f)), v = Rond(a + 1.4f, Al(2, 7) * k, Al(-.5f, 2.5f)), ne = Al(0, 1), vie = Al(.2f, .6f), taille = Taille() * .7f }; });
        Semis("Ecorces", "MAT_Pierre", (int)(8 * k), 0, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, .3f, Al(-.2f, .2f)), v = Rond(a, Al(1, 4), Al(1, 4)), axe = Random3(), ne = Al(0, 1), vie = Al(.4f, .8f), taille = Al(.015f, .045f) }; }, 11, .5f, 0, .03f, c: Val("chaude", 0)); Lampe("Lumiere", DORE, Pos(0, .2f, -.4f), Cles("energie", 0, 420 * k, 9, 0)); foreach (var o in O.Where(o => o.coup == groupe && o.mat.StartsWith("MAT_FX") && !o.mat.EndsWith("_Or"))) o.mat += "_Or";
    }
    /// The crack: the tip passes the speed of sound. Straight needles, and the dust jumps off the floor.
    static void Claquer()
    {
        Semis("Aiguilles", "MAT_FX_Etincelle", 46, 334, i => { var d = Random3().normalized; return new() { p = d * .15f, v = d * Al(9, 26) + Vector3.forward * 5, ne = 0, vie = Al(.10f, .26f), taille = Al(.004f, .010f) }; }, 0, 5, 1.6f, turbulence: .1f, c: Val("trait", 1)); foreach (var o in O.Where(o => o.coup == groupe && o.mat.StartsWith("MAT_FX") && !o.mat.EndsWith("_Or"))) o.mat += "_Or";
        Semis("Poussiere", "MAT_FX_Poussiere", 6, 36, i => { float a = i * 2.39996f; return new() { p = Rond(a, .5f, -1), v = Rond(a, Al(3, 6), Al(.1f, .5f)), ne = Al(0, 1), vie = Al(.5f, .9f), taille = Al(1.1f, 1.9f), tour = Al(0, 6.3f) }; }, 0, 3, carte: true, c: Val("opFum", .20f));
    }
    /// Claws and feet that plough the floor. +Z looks away from the orc, what they throw goes towards him and aside.
    static void Draguer()
    {
        Semis("Pierres", "MAT_Pierre", 15, 0, i => { float a = Mathf.PI + Al(-1.3f, 1.3f); return new() { p = Rond(a, Al(0, .35f), .03f), v = Rond(a, Al(1, 5), Al(1.2f, 4.5f)), axe = Random3(), ne = Al(0, 1), vie = Al(.35f, .8f), taille = Al(.015f, .06f) }; }, 11, .6f, 0, .02f, c: Val("chaude", 0));
        Semis("Poussiere", "MAT_FX_Poussiere", 3, 36, i => { float a = Mathf.PI + Al(-1.2f, 1.2f); return new() { p = Rond(a, .3f, .15f), v = Rond(a, Al(1.5f, 4.5f), Al(.1f, .5f)), ne = Al(0, 1), vie = Al(.4f, .8f), taille = Al(1.0f, 1.8f), tour = Al(0, 6.3f) }; }, 0, 2.6f, carte: true, c: Val("opFum", .16f));
    }
    /// The cut that arrives along the thread: one straight stroke of light across the body, then beads and bark.
    static void Couper()
    {
        Vector3[] trait = Enumerable.Range(0, 13).Select(i => new Vector3((i / 12f - .5f) * 3.4f, (i / 12f - .5f) * .5f, -.35f)).ToArray(); Ruban("Trait", "MAT_FX_Trainee", trait, a => .16f * Mathf.Sin(a * Mathf.PI), a => a * 1.2f, 0, 8, 351, Val("graine", 5), Val("vie", 5), Val("force", 1.7f), Val("opacite", .7f), Val("trait", 1));
        Copier("FX_C2_Halo", "Halo", 0, 6, 352, Pos(0, 0, 0), Ech(.75f), Cles("force", 0, .45f, 5, 0)); Copier("FX_C2_Etoile", "Etoile", 0, 4, 353, Pos(0, 0, 0), Ech(2.0f), Cles("force", 0, .8f, 4, 0));
        Etincelles("Etincelles", 110, 333, i => { float c = Al(0, 1) < .5f ? -1 : 1; return new() { p = new(c * Al(0, .7f), Al(-.1f, .1f), Al(-.2f, .1f)), v = new(c * Al(2, 13), Al(-1, 4), Al(-1, 5)), ne = Al(0, 1.2f), vie = Al(.18f, .8f), taille = Taille() * .6f }; }); foreach (var o in O.Where(o => o.coup == groupe && o.mat.StartsWith("MAT_FX") && !o.mat.EndsWith("_Or"))) o.mat += "_Or"; Lampe("Lumiere", DORE, Pos(0, .2f, -.5f), Cles("energie", 0, 260, 8, 0));
    }
}
