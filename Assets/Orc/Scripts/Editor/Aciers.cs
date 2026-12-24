using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

/// The giant steel of the orc: clip, blade, gash in the floor, and what the stone throws. Same layers as Demesure.cs. In every effect +Z runs along the blade, 0 is the floor under the guard; drawn for the full size, 9 m, and scaled down with the blade.
public static partial class Construire
{
    [System.Serializable] class JAcier { public float[] sommets, normales, uv, uv1, echelle, origine, dos, fil; public float[] @long; public int[] tris; public float longueur; }
    [MenuItem("Orc/9 Acier")] public static void Aciers()
    {
        Lire(); bruit = AssetDatabase.LoadAssetAtPath<Texture3D>(R + "Effets/Bruit.asset"); var D = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Combo.asset"); var a = JsonUtility.FromJson<JAcier>(System.IO.File.ReadAllText(R + "Effets/acier_lame.json"));
        var m = (ModelImporter)AssetImporter.GetAtPath(R + "Modele/Acier.fbx"); m.materialImportMode = ModelImporterMaterialImportMode.None; m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel; m.animationCompression = ModelImporterAnimationCompression.Off; m.importCameras = m.importLights = false; m.optimizeGameObjects = false; m.resampleCurves = false; m.preserveHierarchy = true;
        var cl = m.defaultClipAnimations; foreach (var c in cl) { c.name = "Acier"; c.loopTime = false; } m.clipAnimations = cl; m.SaveAndReimport(); D.acier = AssetDatabase.LoadAllAssetsAtPath(R + "Modele/Acier.fbx").OfType<AnimationClip>().First(c => c.name == "Acier"); D.acierAvance = new Canal { n = "avance", l = 1, d = JsonUtility.FromJson<JSalve>(System.IO.File.ReadAllText(R + "Effets/acier.json")).avance };
        string[] Os(AnimationClip c) => AnimationUtility.GetCurveBindings(c).Select(b => b.path).Distinct().OrderBy(x => x).ToArray(); var ecart = Os(D.surf).Except(Os(D.acier)).ToArray(); if (ecart.Length > 0) throw new System.Exception("Acier.fbx: bones missing or placed elsewhere: " + string.Join(", ", ecart.Take(4)));
        Material M(string nom, string sh) { string f = R + $"Materiaux/{nom}.mat"; var x = AssetDatabase.LoadAssetAtPath<Material>(f); if (!x) { x = new Material(Shader.Find(sh)); AssetDatabase.CreateAsset(x, f); } x.shader = Shader.Find(sh); x.SetTexture("_Bruit", bruit); EditorUtility.SetDirty(x); return x; }
        D.acierMatiere = M("MAT_Acier", "Orc/Acier"); D.acierMatiere.SetTexture("_Matieres", AssetDatabase.LoadAssetAtPath<Texture2DArray>(R + "Textures/T_Orc_Matieres.png")); D.acierTraine = M("MAT_FX_Acier_Traine", "Orc/AcierTraine");

        O.Clear(); Lu.Clear(); rangs.Clear(); de = new System.Random(909); groupe = "X_Acier1"; Lampe("Lumiere", FEU, Pos(0, .3f, 4.4f), Cles("energie", -1, 0, 6, 0, 40, 80, 60, 80, 84, 0)); groupe = "X_Acier2"; Mordre(); groupe = "X_Acier3"; Pourfendre(); groupe = "X_Acier4"; Deterrer();
        j.objets = O.ToArray(); j.lumieres = Lu.ToArray(); j.camera = new() { pos = new[] { 0, 6f, -12 }, vise = new[] { 0, 1f, 3 } };
        var boite = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Acier.asset"); if (!boite) { boite = ScriptableObject.CreateInstance<Donnees>(); AssetDatabase.CreateAsset(boite, R + "Effets/Acier.asset"); } foreach (var x in AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Acier.asset").OfType<Mesh>().ToArray()) Object.DestroyImmediate(x, true);
        // the blade, in the frame of the hand at rest: his real sword is skinned to that bone alone
        var g = new Mesh { name = "Lame_Geante", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; g.vertices = VV(a.sommets); g.normals = VV(a.normales); Vector2[] Deux(float[] u) => Enumerable.Range(0, u.Length / 2).Select(i => new Vector2(u[2 * i], u[2 * i + 1])).ToArray(); g.uv = Deux(a.uv); g.uv2 = Deux(a.uv1); g.triangles = a.tris; g.RecalculateBounds(); AssetDatabase.AddObjectToAsset(g, boite); D.acierLame = g;
        var fbx = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Modele/Orc.fbx"); var rs = fbx.GetComponentsInChildren<SkinnedMeshRenderer>().First(r => r.name.StartsWith("Orc_Sabre")); int b = System.Array.FindIndex(rs.bones, x => x.name == "R_hand"); var H = rs.sharedMesh.bindposes[b] * rs.transform.worldToLocalMatrix * fbx.transform.localToWorldMatrix;
        D.acierPos = H.MultiplyPoint3x4(V3(a.origine)); D.acierRot = Quaternion.LookRotation(H.MultiplyVector(V3(a.@long)), H.MultiplyVector(V3(a.dos))); D.acierEchelle = V3(a.echelle); D.acierLong = a.longueur; D.acierFil = Deux(a.fil);

        D.aciers = new[] { "X_Acier1", "X_Acier2", "X_Acier3", "X_Acier4" }.Select(x => Groupe(x, boite, rangs, null)).ToArray(); var (haut, champs) = Entailler();
        void Ouvrir(string nom, float fin, float f0, params float[] chaleur) { string f = R + $"Effets/FX_{nom}.prefab"; var p = PrefabUtility.LoadPrefabContents(f); var c = p.AddComponent<Crevasse>(); c.carte = haut; c.champs = champs; c.entaille = true; c.debut = 0; c.tete = Val("tete", 99); c.chaleur = Cles("chaleur", chaleur); var e = p.GetComponent<Effet>(); e.fin = fin; e.fondu0 = f0; e.fondu1 = fin - 3; PrefabUtility.SaveAsPrefabAsset(p, f); PrefabUtility.UnloadPrefabContents(p); }
        Ouvrir("X_Acier1", 140, 98, 0, .8f, 60, .8f, 110, 0); Ouvrir("X_Acier3", 165, 122, 0, 1.05f, 40, 1, 75, .75f, 125, 0); EditorUtility.SetDirty(D); AssetDatabase.SaveAssets(); Debug.Log($"ACIER {g.vertexCount} sommets, pos {D.acierPos}, long {D.acierLong}");
    }
    /// The gash: one straight cut, widest where the belly of the blade goes deepest, and cracks that run away from it.
    static (Texture2D, Texture2D) Entailler()
    {
        traits.Clear(); var l = new List<Vector3>(); for (float z = .9f; z <= 9.01f; z += .27f) l.Add(new(Al(-.05f, .05f), 0, z)); for (int i = 1; i < l.Count; i++) { float La(float z) => .10f + .25f * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.InverseLerp(.8f, 9.15f, z), 1.25f)); Vector3 p = l[i - 1], q = l[i]; traits.Add(new() { a = new(p.x, p.z), b = new(q.x, q.z), la = La(p.z), lb = La(q.z), fa = p.z, fb = q.z }); }
        for (int i = 0; i < 17; i++)
        {
            float z = 1.5f + i * .45f + Al(-.15f, .15f), c = i % 2 * 2 - 1, cap = c * Al(38, 82), L = Al(.7f, 2.3f), z0 = z; var p = new Vector3(0, 0, z); var f = new List<Vector3> { p }; for (int k = 0; k < 6; k++) { cap += Al(-22, 22); p += Quaternion.Euler(0, cap, 0) * Vector3.forward * (L / 6); f.Add(p); }
            Tracer(f, Al(.09f, .15f), .005f, q => z0 + Vector3.Distance(q, new(0, 0, z0)) * .5f);
        }
        var r = Cuire(Vector3.zero, "Entaille", -9, .70f); traits.Clear(); return r;
    }
    static Vector3 Lateral(float x0, float x1, float y0, float y1, float z) { float c = Al(0, 1) < .5f ? -1 : 1; return new(c * Al(x0, x1), Al(y0, y1), z); }
    /// One metre of floor gives way under the steel.
    static void Mordre()
    {
        Semis("Pierres", "MAT_Pierre", 22, 0, i => new() { p = new(Al(-.2f, .2f), .03f, Al(-.5f, .5f)), v = Lateral(.6f, 3.4f, 1.6f, 4.6f, Al(-1, 1)), axe = Random3(), ne = Al(0, 2), vie = Al(.5f, 1), taille = i < 4 ? Al(.10f, .17f) : Al(.03f, .08f) }, 11, .5f, 0, .03f, c: Val("chaude", .9f));
        Etincelles("Etincelles", 46, 332, i => new() { p = new(Al(-.15f, .15f), .05f, Al(-.5f, .5f)), v = Lateral(.8f, 6, .8f, 5, Al(-2, 2)), ne = Al(0, 2.5f), vie = Al(.25f, .8f), taille = Taille() });
        Semis("Poussiere", "MAT_FX_Poussiere", 5, 40, i => new() { p = new(Al(-.3f, .3f), .3f, Al(-.5f, .5f)), v = Lateral(1.2f, 4, .3f, 1.3f, Al(-.6f, .6f)), ne = Al(0, 2), vie = Al(.7f, 1.3f), taille = Al(.7f, 1.3f), tour = Al(0, 6.3f) }, 0, 2.6f, carte: true);
    }
    /// The slam. The blade is a wedge: everything leaves sideways, in two walls, from the guard to the tip.
    static void Pourfendre()
    {
        float Z() => Al(1.1f, 9.2f); float Ne(float z) => .10f * z + Al(0, .5f);
        Semis("Blocs", "MAT_Pierre", 44, 0, i => { float z = Z(); return new() { p = new(Al(-.3f, .3f), .05f, z), v = Lateral(1.6f, 6.5f, 4, 10.5f, Al(-1.5f, 2.5f)), axe = Random3(), ne = Ne(z), vie = Al(.9f, 1.6f), taille = .10f + .34f * Mathf.Pow(Al(0, 1), 2.2f) }; }, 16, .35f, 0, .06f, c: Val("chaude", .9f));
        Semis("Pierres", "MAT_Pierre", 250, 0, i => { float z = Z(); return new() { p = new(Al(-.3f, .3f), .03f, z), v = Lateral(1, 9, 2, 9, Al(-2, 3)), axe = Random3(), ne = Ne(z), vie = Al(.6f, 1.5f), taille = Al(.03f, .10f) }; }, 14, .5f, 0, .03f, c: Val("chaude", .9f));
        Etincelles("Etincelles", 260, 333, i => { float z = Z(); return new() { p = new(Al(-.12f, .12f), Al(.03f, .4f), z), v = Lateral(1, 16, .4f, 11, Al(-5, 7)), ne = Ne(z) + Al(0, 3), vie = Al(.3f, 1.1f), taille = Taille() }; });
        Semis("Traits", "MAT_FX_Etincelle_Sort", 34, 334, i => { float z = Z(); return new() { p = new(Al(-.1f, .1f), Al(.04f, .3f), z), v = Lateral(10, 26, .2f, 2.4f, Al(-3, 5)), ne = Ne(z), vie = Al(.18f, .5f), taille = Al(.005f, .012f) }; }, 5, 2.6f, .7f, turbulence: .3f, c: Val("trait", 1));
        Semis("Murs", "MAT_FX_Poussiere", 62, 41, i => { float z = Z(); return new() { p = new(Al(-.4f, .4f), Al(.3f, .8f), z), v = Lateral(4, 14, .4f, 3.2f, Al(-1, 2.5f)), ne = Ne(z), vie = Al(.9f, 1.9f), taille = Al(1.1f, 2.4f), tour = Al(0, 6.3f) }; }, 0, 3, carte: true);
        Semis("Rideau", "MAT_FX_Poussiere", 30, 42, i => { float z = Z(); return new() { p = new(Al(-.4f, .4f), .3f, z), v = Lateral(.6f, 2.6f, 3.5f, 9, Al(-1, 1)), ne = Ne(z), vie = Al(.45f, .95f), taille = Al(.8f, 1.6f), tour = Al(0, 6.3f) }; }, 6, 2.2f, carte: true);
        Semis("Souffle", "MAT_FX_Poussiere", 16, 43, i => new() { p = new(Al(-.5f, .5f), Al(.3f, .6f), Al(8.4f, 9.4f)), v = Rond(Al(-.7f, .7f), Al(6, 15), Al(.3f, 2)), ne = 1 + Al(0, 1), vie = Al(.8f, 1.5f), taille = Al(1, 2), tour = Al(0, 6.3f) }, 0, 3, carte: true);
        Semis("Braises", "MAT_FX_Etincelle_Sort", 130, 335, i => { float z = Z(); return new() { p = new(Al(-.35f, .35f), Al(.05f, .5f), z), v = Lateral(.1f, 1.2f, .5f, 2.4f, Al(-.5f, .5f)), ne = Al(2, 26), vie = Al(1.1f, 2.6f), taille = Al(.006f, .013f) }; }, -.5f, .8f, .1f, turbulence: .35f);
        Copier("FX_C3_Halo", "Halo", 0, 6, 350, Pos(0, .8f, 4.6f), Taille3(0, 2, 6, 3.6f), Cles("force", 0, .26f, 2, .16f, 6, 0));
        Lampe("Lumiere_1", FEU, Pos(0, 1.7f, 3), Cles("energie", -1, 0, 0, 2100, 5, 1000, 26, 500, 70, 0)); Lampe("Lumiere_2", FEU, Pos(0, 1.7f, 7.4f), Cles("energie", -1, 0, 0, 2100, 6, 1000, 26, 500, 70, 0));
    }
    /// It is torn out of the floor behind him, on its way up.
    static void Deterrer()
    {
        float Z() => Al(1.6f, 9);
        Semis("Pierres", "MAT_Pierre", 210, 0, i => { float z = Z(); return new() { p = new(Al(-.35f, .35f), .04f, z), v = Lateral(.2f, 3.4f, 2, 6 + z * .35f, Al(-2.5f, 1)), axe = Random3(), ne = Al(0, 3), vie = Al(.7f, 1.4f), taille = i < 34 ? Al(.12f, .26f) : Al(.03f, .09f) }; }, 14, .4f, 0, .04f, c: Val("chaude", .9f));
        Etincelles("Etincelles", 260, 333, i => { float z = Z(); return new() { p = new(Al(-.15f, .15f), .06f, z), v = Lateral(.4f, 5, 1.5f, 9, Al(-4, 1)), ne = Al(0, 3), vie = Al(.35f, 1), taille = Taille() }; });
        Semis("Poussiere", "MAT_FX_Poussiere", 26, 41, i => { float z = Z(); return new() { p = new(Al(-.4f, .4f), .35f, z), v = Lateral(.6f, 4, .8f, 3.6f, Al(-1.5f, 1)), ne = Al(0, 3), vie = Al(.8f, 1.6f), taille = Al(.9f, 1.8f), tour = Al(0, 6.3f) }; }, 0, 2.4f, carte: true);
    }
}
