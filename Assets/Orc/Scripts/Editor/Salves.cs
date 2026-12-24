using System.Linq;
using UnityEditor;
using UnityEngine;

/// The salvo of the orc: clip, materials, and for each crescent the trail of the blade, the sparks it sheds, the dust and the stones it throws. Same layers as Demesure.cs. Time 0 is the frame where the crescent leaves the blade; +Z is where it flies.
public static partial class Construire
{
    [System.Serializable] class JSalve { public float[] avance, lame; }
    [MenuItem("Orc/8 Salve")] public static void Salves()
    {
        Lire(); bruit = AssetDatabase.LoadAssetAtPath<Texture3D>(R + "Effets/Bruit.asset"); var D = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Combo.asset"); var s = JsonUtility.FromJson<JSalve>(System.IO.File.ReadAllText(R + "Effets/salve.json"));
        var m = (ModelImporter)AssetImporter.GetAtPath(R + "Modele/Salve.fbx"); m.materialImportMode = ModelImporterMaterialImportMode.None; m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel; m.animationCompression = ModelImporterAnimationCompression.Off; m.importCameras = m.importLights = false; m.optimizeGameObjects = false; m.resampleCurves = false; m.preserveHierarchy = true;      // a skeleton alone would lose its top node, and the clip would move nothing
        var cl = m.defaultClipAnimations; foreach (var c in cl) { c.name = "Salve"; c.loopTime = false; } m.clipAnimations = cl; m.SaveAndReimport(); D.salve = AssetDatabase.LoadAllAssetsAtPath(R + "Modele/Salve.fbx").OfType<AnimationClip>().First(c => c.name == "Salve");
        string[] Os(AnimationClip c) => AnimationUtility.GetCurveBindings(c).Select(b => b.path).Distinct().OrderBy(x => x).ToArray(); var ecart = Os(D.surf).Except(Os(D.salve)).ToArray(); if (ecart.Length > 0) throw new System.Exception("Salve.fbx: bones missing or placed elsewhere: " + string.Join(", ", ecart.Take(4)));
        Material M(string nom, string sh) { string f = R + $"Materiaux/{nom}.mat"; var x = AssetDatabase.LoadAssetAtPath<Material>(f); if (!x) { x = new Material(Shader.Find(sh)); AssetDatabase.CreateAsset(x, f); } x.shader = Shader.Find(sh); x.SetTexture("_Bruit", bruit); EditorUtility.SetDirty(x); return x; }
        D.salveLame = M("MAT_FX_Salve_Lame", "Orc/SalveLame"); D.salveAvance = new Canal { n = "avance", l = 1, d = s.avance };
        O.Clear(); Lu.Clear(); rangs.Clear(); de = new System.Random(5150); for (int i = 0; i < 3; i++) { groupe = "X_Salve" + (i + 1); Vague(i, s); }
        j.objets = O.ToArray(); j.lumieres = Lu.ToArray(); j.camera = new() { pos = new[] { 0, 4.2f, -8.6f }, vise = new[] { 0, 1.7f, 0 } };
        var boite = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Salve.asset"); if (!boite) { boite = ScriptableObject.CreateInstance<Donnees>(); AssetDatabase.CreateAsset(boite, R + "Effets/Salve.asset"); } foreach (var x in AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Salve.asset").OfType<Mesh>().ToArray()) Object.DestroyImmediate(x, true);
        D.salves = new[] { "X_Salve1", "X_Salve2", "X_Salve3" }.Select(g => Groupe(g, boite, rangs, null)).ToArray(); EditorUtility.SetDirty(D); AssetDatabase.SaveAssets();
    }
    /// i: which crescent. The bigger, the more it throws.
    static void Vague(int i, JSalve s)
    {
        float L = Salve.LACHE[i], v0 = new[] { 4.6f, 16.4f, 37.4f }[i], v1 = new[] { 9.6f, 23, 43 }[i], vie = Salve.VIE[i] * 30; var F = Salve.FORME[i]; float gros = F.x / 9; float Marche(float v) { int a = Mathf.Clamp((int)v, 0, s.avance.Length - 2); return Mathf.Lerp(s.avance[a], s.avance[a + 1], v - a); }
        // the blade itself: base and tip in the clip, pushed out by ext, seen from where he stands when the crescent leaves
        Vector3 Bout(float v, float ext) { int k = Mathf.Clamp(Mathf.RoundToInt(v / .125f), 0, s.lame.Length / 6 - 1); Vector3 a = V3(s.lame, 2 * k), b = V3(s.lame, 2 * k + 1); return a + (b - a) * (1 + ext) + Vector3.forward * (Marche(v) - Marche(L)); }
        Vector3[] Chemin(float ext) { var p = Enumerable.Range(0, Mathf.RoundToInt((v1 - v0) * 8) + 1).Select(k => Bout(v0 + k * .125f, ext)).ToArray(); return Enumerable.Range(0, (p.Length - 1) * 3 + 1).Select(k => { int a = Mathf.Min(k / 3, p.Length - 2); float t = k / 3f - a; Vector3 A = p[Mathf.Max(a - 1, 0)], B = p[a], C = p[a + 1], E = p[Mathf.Min(a + 2, p.Length - 1)]; return .5f * (2 * B + (C - A) * t + (2 * A - 5 * B + 4 * C - E) * t * t + (3 * B - A - 3 * C + E) * t * t * t); }).ToArray(); }
        float Ne(float a) => v0 - L + a * (v1 - v0);
        Ruban("Trainee", "MAT_FX_Trainee", Chemin(.30f + .15f * i), a => (.10f + (.24f + .10f * i) * Mathf.Pow(a, .7f)) * Mathf.Clamp01((1 - a) / .45f), Ne, v0 - L, v1 - L + 11, 311, Val("graine", 3 + i), Val("vie", 6), Val("force", 1.0f + .15f * i), Val("opacite", .8f));
        Ruban("Coeur", "MAT_FX_Trainee", Chemin(.20f + .10f * i), a => (.03f + (.08f + .03f * i) * a) * Mathf.Clamp01((1 - a) / .45f), Ne, v0 - L, v1 - L + 8, 312, Val("graine", 9 + i), Val("vie", 4), Val("force", 1.35f), Val("trait", 1));
        // everything else is born on the edge as it passes. v: video frames after it left; u: along the arc
        Vector3 Bord(float v, float u, float haut) { float g = Salve.Taille(i, v / 30); return new(u * F.x * g, haut, Salve.Vol(i, v / 30) - Salve.Bord(u) * F.y * g); } float Large() => Al(-1, 1) * Al(.55f, .97f);
        Etincelles("Etincelles", (int)(1000 * gros) + 60, 290, k => { float v = Al(0, vie * .95f), u = Large(); return new() { p = Bord(v, u, F.z + Al(-.12f, .10f)), v = new(Mathf.Sign(u + Al(-.4f, .4f)) * Al(3, 13), Al(-.5f, 2.2f), Al(2, 12) * (1 - .6f * u * u)), ne = v, vie = Al(.25f, .9f), taille = Taille() * (.7f + .25f * gros) }; }, 6, 2);
        Semis("Traits", "MAT_FX_Etincelle_Sort", (int)(16 * gros) + 6, 330, k => { float v = Al(0, vie * .9f), u = Large(); return new() { p = Bord(v, u, F.z + Al(-.06f, .06f)), v = new(Mathf.Sign(u + Al(-.35f, .35f)) * Al(7, 20), Al(-.6f, 1.2f), Al(6, 11) * (1 - u * u) - Al(2, 9) * u * u), ne = v, vie = Al(.18f, .5f), taille = Al(.003f, .008f) }; }, 5, 2.4f, .60f, turbulence: .3f, c: Val("trait", 1));
        Semis("Langues", "MAT_FX_Feu_Sort", (int)(36 * gros) + 8, 317, k => { float v = Al(0, vie), u = Large(); return new() { p = Bord(v, u, F.z - Al(.05f, .3f)) - Vector3.forward * Al(0, F.w * (1 - u * u)), v = new(u * Al(0, 2), Al(.2f, 1), Al(4, 9)), axe = new(0, 1, 0), ne = v, vie = Al(.12f, .30f), taille = Al(.25f, .5f) * (1 + .6f * gros), tour = Al(-.4f, .4f) }; }, -1.5f, 2.4f, turbulence: .4f, carte: true);
        Semis("Pierres", "MAT_Pierre", (int)(110 * gros) + 12, 0, k => { float v = Al(0, vie * .85f), u = Large(), t = Al(0, 1); return new() { p = Bord(v, u, .03f), v = new(u * Al(1, 4), Al(2, 4 + 5 * gros), Al(3, 10)), axe = Random3(), ne = v, vie = Al(.6f, 1.2f), taille = t < .12f ? Al(.10f, .10f + .16f * gros) : Al(.025f, .08f) }; }, 11, .5f, 0, .03f, c: Val("chaude", .9f));
        // the end: the blade breaks, and its pieces fly on, black and hot
        Semis("Eclats", "MAT_Pierre", (int)(420 * gros) + 30, 0, k => { float a = Al(.60f, .98f), v = a * vie, u = Large(); return new() { p = Bord(v, u, F.z + Al(-.1f, .1f)) - Vector3.forward * Al(0, .6f * F.w * (1 - u * u)), v = new(u * Al(0, 4), Al(-.5f, 3.5f), (i < 2 ? 10 : 15) * Al(.45f, 1.05f)), axe = Random3(), ne = v, vie = Al(.5f, 1.1f), taille = Al(0, 1) < .15f ? Al(.07f, .09f + .06f * gros) : Al(.02f, .06f) }; }, 9, .7f, .05f, .03f, c: Val("chaude", .9f));
        Semis("Poussiere", "MAT_FX_Poussiere", (int)(9 * gros) + 3, 40, k => { float v = Al(0, vie), u = Large(); return new() { p = Bord(v, u, Al(.2f, .5f)) - Vector3.forward * Al(0, 1.5f), v = new(u * Al(1, 4), Al(.3f, 1.4f), Al(1, 5)), ne = v, vie = Al(.8f, 1.6f), taille = Al(.8f, 1.5f) * (1 + .6f * gros), tour = Al(0, 6.3f) }; }, 0, 2.6f, carte: true);
        Copier("FX_C3_Halo", "Halo", 0, 6, 350, Pos(0, 1.3f, 2.2f), Taille3(0, .8f + 1.6f * gros, 6, 1.6f + 2.6f * gros), Cles("force", 0, .16f + .34f * gros, 2, .10f + .22f * gros, 6, 0));
        Lampe("Lumiere", FEU, Suite("pos", 3, v => new[] { 0, F.z, Salve.Vol(i, v / 30) - 1.2f }), Cles("energie", -1, 0, 0, 1200 + 2600 * gros, 5, 500 + 1300 * gros, vie * .7f, 400 + 1000 * gros, vie, 0));
    }
}
