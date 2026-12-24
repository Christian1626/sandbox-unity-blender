using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

/// Effects of the spells, made with the same layers as the oversized combo: see Demesure.cs. Time 0 is the frame where the spell goes off; +Z is where the orc looks.
public static partial class Construire
{
    [MenuItem("Orc/7 Sorts")] public static void Sortileges()
    {
        Lire(); var roc = JsonUtility.FromJson<J>(System.IO.File.ReadAllText(R + "Effets/roches.json")).formes; j.formes = j.formes.Select(f => roc.FirstOrDefault(r => r.nom == f.nom) ?? f).ToArray();      // the sculpted pebble, not the bare icosahedron of the first combo
        bruit = AssetDatabase.LoadAssetAtPath<Texture3D>(R + "Effets/Bruit.asset"); var D = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Combo.asset");
        Material M(string nom, Shader s, params string[] cles)
        {
            string f = R + $"Materiaux/{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(s); AssetDatabase.CreateAsset(m, f); } m.shader = s; m.shaderKeywords = cles; m.SetTexture("_Bruit", bruit); EditorUtility.SetDirty(m); return mats[nom] = m;
        }
        Shader fx = Shader.Find("Orc/FX"), so = Shader.Find("Orc/Sort");
        foreach (var (n, g, v) in new[] { ("Feu", "FEU", "_V_GRAIN"), ("Etincelle", "ETINCELLE", "_V_GRAIN"), ("Halo", "HALO", "_V_CARTE"), ("Etoile", "ETOILE", "_V_CARTE") }) M($"MAT_FX_{n}_Froid", fx, "_G_" + g, v).SetFloat("_Froid", 1); mats["MAT_FX_Feu_Froid"].SetFloat("_Coeur", 1); M("MAT_FX_Feu_Sort", fx, "_G_FEU", "_V_GRAIN").SetFloat("_Coeur", 1); M("MAT_FX_Etincelle_Sort", fx, "_G_ETINCELLE", "_V_GRAIN").SetFloat("_Coeur", 1);
        D.flamme = M("MAT_FX_Flamme", so, "_M_FLAMME"); D.flammeFroide = M("MAT_FX_Flamme_Froide", so, "_M_FLAMME"); D.flammeFroide.SetFloat("_Froid", 1); D.orbe = M("MAT_FX_Orbe", so, "_M_ORBE"); D.mur = M("MAT_FX_Mur", so, "_M_MUR"); D.faux = M("MAT_FX_Faux", so, "_M_FAUX"); D.tornade = M("MAT_FX_Tornade", Shader.Find("Orc/Tornade")); D.coque = M("MAT_FX_Tornade_Coque", Shader.Find("Orc/TornadeCoque")); foreach (var f in System.IO.Directory.GetFiles(R + "Textures", "T_Colosse_*.png")) Regler(f); Texture2D Tx(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/T_Colosse_{n}.png");
        D.basalte = M("MAT_Basalte", Shader.Find("Orc/Solide"), "_S_COLOSSE"); D.basalte.SetTexture("_Couleur", Tx("Couleur")); D.basalte.SetTexture("_Metal", Tx("Relief")); D.basalte.SetTexture("_Grain", Tx("Grain")); D.roche = M("MAT_Roche_Sort", Shader.Find("Orc/Solide"), "_S_ROCHE"); D.roche.SetTexture("_Grain", Tx("Grain")); D.roche.SetFloat("_Scan", 1); D.bande = M("MAT_Bande", Shader.Find("Orc/Bande")); D.bande.SetTexture("_Matieres", AssetDatabase.LoadAssetAtPath<Texture2DArray>(R + "Textures/T_Orc_Matieres.png"));
        D.escarbille = M("MAT_FX_Escarbille", Shader.Find("Orc/Lueur")); D.escarbille.SetFloat("_Force", 3); D.escarbille.SetVector("_Teinte", new Vector4(1, .20f, .025f, 1));
        D.carte = AssetDatabase.LoadAssetAtPath<Mesh>(R + "Effets/Oeil.asset"); D.surf = AssetDatabase.LoadAllAssetsAtPath(R + "Modele/Orc.fbx").OfType<AnimationClip>().First(c => c.name == "Surf");
        O.Clear(); Lu.Clear(); rangs.Clear(); de = new System.Random(1789);
        groupe = "X_Cri"; Pulsion(); groupe = "X_Sillage"; Sillage(); groupe = "X_Depart"; Depart(); groupe = "X_Armure"; Armer(); groupe = "X_Riposte"; Griller(); groupe = "X_Brise"; Briser(); groupe = "X_Tour"; Balayage(); groupe = "X_Geante"; Dechainer(); groupe = "X_Fin"; Disperser(); groupe = "X_Pas"; Fouler(); groupe = "X_Eclat"; Eclater();
        foreach (var o in O.Where(o => o.mat == "MAT_FX_Etincelle")) o.mat += "_Sort";                                  // warmer than the ones of the combo: these spells are seen from close
        j.objets = O.ToArray(); j.lumieres = Lu.ToArray(); j.camera = new() { pos = new[] { 0, 4.2f, -8.6f }, vise = new[] { 0, 1.7f, 0 } };
        var boite = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Sorts.asset"); if (!boite) { boite = ScriptableObject.CreateInstance<Donnees>(); AssetDatabase.CreateAsset(boite, R + "Effets/Sorts.asset"); } foreach (var m in AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Sorts.asset").OfType<Mesh>().ToArray()) Object.DestroyImmediate(m, true);
        D.dalles = roc.Where(x => x.nom.StartsWith("FX_Roche_")).Select(x => Maille(new() { nom = "Dalle_" + x.nom, genre = "maille", mat = "MAT_Rocher", coup = "Decor", sommets = x.sommets, normales = x.normales, uv = x.uv, tris = x.tris, tv = new float[0] }, boite)).ToArray();      // slabs that the tornado tears off
        Colosser(D, boite);
        D.sorts = new[] { "X_Cri", "X_Sillage", "X_Depart", "X_Armure", "X_Riposte", "X_Brise", "X_Tour", "X_Geante", "X_Fin", "X_Pas", "X_Eclat" }.Select(g => Groupe(g, boite, rangs, null)).ToArray(); EditorUtility.SetDirty(D); AssetDatabase.SaveAssets();
    }
    static Canal Taille3(params float[] k) => Suite("ech", 3, v => { float s = Lisse(v, k); return new[] { s, s, s }; });

    // ------------------------------------------------------------------ 1. the shout: a torn ring that runs along the floor, faster than a horse, then dies. Same law as Sorts.Rayon: 14.5 m, drag 3.3
    static void Pulsion()
    {
        const float F = 3.3f, V = 14.5f * F; Un Raser(float retard, float haut, float fuite) { float a = Al(0, 6.3f); return new() { p = Rond(a, .7f, haut), v = Rond(a, V * fuite, Al(0, .8f)), ne = Al(0, retard) }; }
        Copier("FX_C3_Couronne_Sombre", "Sombre", 0, 30, 20, Pos(0, .03f, 0), Val("graine", 12), Val("vie", 26), Val("t0", -.5f), Ech(2.3f));
        Copier("FX_C3_Onde", "Onde", 0, 31, 22, Pos(0, .05f, 0), Val("graine", 33), Val("vie", 30), Val("t0", -.3f), Val("rayon", 5), Cles("force", 0, .45f, 5, 1.3f), Ech(2.9f)); Copier("FX_C3_Onde", "Replique", 4, 34, 23, Pos(0, .06f, 0), Val("graine", 37), Val("vie", 28), Val("t0", 4), Val("rayon", 5), Val("force", .45f), Ech(2.1f));
        // streaks that skim the floor, tongues carried by the ring, dust it pushes
        Semis("Traits", "MAT_FX_Etincelle", 230, 330, i => { float a = Al(0, 6.3f), r = 1 + 8 * Al(0, 1) * Al(0, 1); return new() { p = Rond(a, r, Al(.03f, .35f)), v = Rond(a + Al(-.16f, .16f), Al(6, 21), Al(.2f, 3.2f)), ne = -30 / F * Mathf.Log(1 - r / 14.5f), vie = Al(.22f, .75f), taille = Al(.006f, .015f) }; }, 5, 2.6f, .85f, turbulence: .35f, c: Val("trait", 1));
        Semis("Langues", "MAT_FX_Feu_Sort", 30, 318, i => { var g = Raser(.4f, Al(.15f, .5f), Al(.82f, 1.04f)); g.axe = g.v.normalized; g.vie = Al(.30f, .75f); g.taille = Al(.5f, 1.15f); g.tour = Al(-.3f, .3f); return g; }, -.8f, F, turbulence: .3f, carte: true);
        Semis("Poussiere", "MAT_FX_Poussiere", 54, 40, i => { var g = Raser(2, Al(.2f, .5f), Al(.8f, 1.05f)); g.vie = Al(.8f, 1.5f); g.taille = Al(1, 2.1f); g.tour = Al(0, 6.3f); return g; }, 0, F, carte: true);
        Semis("Pierres", "MAT_Pierre", 80, 0, i => { float r = Al(.8f, 9), a = Al(0, 6.3f); return new() { p = Rond(a, r, .03f), v = Rond(a, Al(1, 4), Al(1.5f, 4.5f)), axe = new(Al(-1, 1), Al(-1, 1), Al(-1, 1)), ne = -30 / F * Mathf.Log(1 - r / 14.5f), vie = Al(.5f, .9f), taille = Al(.03f, .09f) }; }, 11, .5f, 0, .03f, c: Val("chaude", 0));
        Copier("FX_C3_Halo", "Halo", 0, 8, 350, Pos(0, 1.5f, 1), Taille3(0, 2.2f, 8, 3.2f), Cles("force", 0, .46f, 2, .32f, 8, 0));
        Lampe("Lumiere", FEU, Pos(0, .35f, 0), Cles("energie", -1, 0, 0, 2600, 4, 1500, 14, 0));
    }

    // ------------------------------------------------------------------ Space. The surf: one of these every 40 cm, the floor burns behind the blade. Kick-off: dust and sparks thrown back
    static void Sillage()
    {
        Vector3 Gerbe(float e, float v0, float v1, float haut) => Rond(Mathf.PI + Al(-e, e), Al(v0, v1), haut);
        Semis("Feu", "MAT_FX_Feu_Sort", 5, 306, i => new() { p = new(Al(-.2f, .2f), Al(.05f, .2f), Al(-.2f, .2f)), v = Gerbe(.9f, .5f, 3, Al(.6f, 2.2f)), axe = new(0, 1, 0), ne = Al(0, 9), vie = Al(.22f, .5f), taille = Al(.35f, .75f), tour = Al(-.35f, .35f) }, -1.2f, 3, turbulence: .5f, carte: true);
        Semis("Traits", "MAT_FX_Etincelle", 34, 331, i => new() { p = new(Al(-.18f, .18f), .04f, Al(-.2f, .2f)), v = Gerbe(i % 3 > 0 ? .55f : 1.25f, 3, 13, Al(.5f, 1) * Al(.6f, 6)), ne = Al(0, 1.5f), vie = Al(.25f, .8f), taille = Al(.006f, .014f) }, 9.8f, 1.8f, .62f, turbulence: .3f, c: Val("trait", 1));
        Semis("Poussiere", "MAT_FX_Poussiere", 2, 35, i => new() { p = new(Al(-.3f, .3f), .25f, 0), v = new(Al(-2, 2), Al(.2f, .8f), Al(-1, 1)), ne = Al(1, 3), vie = Al(.6f, 1), taille = Al(.7f, 1.3f), tour = Al(0, 6.3f) }, 0, 2, carte: true);
    }
    static void Depart()
    {
        Un Arriere(float e, float v0, float v1) { float a = Mathf.PI + Al(-e, e); return new() { p = Rond(a, .5f, .08f), v = Rond(a, Al(v0, v1), Al(.4f, 4)), ne = Al(0, 2) }; }
        Copier("FX_C3_Onde", "Onde", 0, 15, 21, Pos(0, .04f, 0), Val("graine", 51), Val("vie", 14), Val("t0", -.5f), Val("rayon", 4.4f), Val("force", 1.1f), Ech(.8f)); Copier("FX_C3_Halo", "Halo", 0, 5, 350, Pos(0, .4f, -.8f), Ech(1.2f), Cles("force", 0, .6f, 5, 0));
        Etincelles("Etincelles", 170, 332, i => { var g = Arriere(1.1f, 4, 17); g.vie = Al(.3f, .9f); g.taille = Taille(); return g; }); Semis("Feu", "MAT_FX_Feu_Sort", 34, 317, i => { var g = Arriere(1, 3, 11); g.axe = g.v.normalized; g.vie = Al(.2f, .5f); g.taille = Al(.4f, 1); g.tour = Al(-.3f, .3f); return g; }, -1, 3, turbulence: .3f, carte: true);
        Semis("Poussiere", "MAT_FX_Poussiere", 16, 40, i => { var g = Arriere(1.3f, 3, 10); g.p.y = .3f; g.vie = Al(.6f, 1.2f); g.taille = Al(.8f, 1.6f); g.tour = Al(0, 6.3f); return g; }, 0, 3, carte: true); Lampe("Lumiere", FEU, Pos(0, .7f, -.8f), Cles("energie", -1, 0, 0, 2400, 5, 900, 14, 0));
    }

    // ------------------------------------------------------------------ 2. armour of basalt
    /// All the blocks in one mesh, one bone each. uv: atlas, which block, chance; then the place in the pose they were cut on, and the way out of the body.
    static void Colosser(Donnees D, Object boite)
    {
        var F = JsonUtility.FromJson<J>(System.IO.File.ReadAllText(R + "Effets/colosse.json")).formes; List<Vector3> v = new(), n = new(); var u = new List<Vector4>(); var q = new List<Vector4>(); var t = new List<int>(); var w = new List<BoneWeight>(); var h = new System.Random(3);
        for (int i = 0; i < F.Length; i++) { var f = F[i]; int b0 = v.Count, nb = f.sommets.Length / 3; float x = (float)h.NextDouble(); Vector3 c = V3(f.centre); for (int k = 0; k < nb; k++) { var p = V3(f.sommets, k); v.Add(p); n.Add(V3(f.normales, k)); u.Add(new(f.uv[2 * k], f.uv[2 * k + 1], i, x)); p += c; q.Add(new(p.x, p.y, p.z, f.fond[k])); w.Add(new() { boneIndex0 = i, weight0 = 1 }); } t.AddRange(f.tris.Select(k => b0 + k)); }
        var m = new Mesh { name = "Colosse", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, u); m.SetUVs(1, q); m.SetTriangles(t, 0); m.boneWeights = w.ToArray(); m.bindposes = Enumerable.Repeat(Matrix4x4.identity, F.Length).ToArray(); m.RecalculateBounds(); AssetDatabase.AddObjectToAsset(m, boite);
        D.colosse = m; D.colosseOs = F.Select(f => f.nom).ToArray(); D.colosseCentres = F.Select(f => V3(f.centre)).ToArray(); D.colosseDehors = F.Select(f => V3(f.dehors)).ToArray();
    }
    /// The floor gives way under him: dust, gravel sucked in with the slabs, sparks where they slam.
    static void Armer()
    {
        Semis("Plaques", "MAT_Pierre", 110, 0, i => { var p = Rond(Al(0, 6.3f), Al(.9f, 2.4f), .05f); var b = Rond(Al(0, 6.3f), Al(.1f, .3f), Al(.5f, 1.9f)); float vie = Al(.18f, .36f); return new() { p = p, v = (b - p) / vie + Vector3.up * 1.5f, axe = Random3(), ne = Al(-2, 11), vie = vie, taille = Al(.03f, .10f) }; }, 9, .01f, 0, .03f, c: Val("chaude", 0));
        Semis("Pierres", "MAT_Pierre", 70, 0, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(.9f, 2.3f), .03f), v = Rond(a, Al(.5f, 3), Al(2, 6)), axe = Random3(), ne = Al(0, 9), vie = Al(.5f, 1), taille = Al(.02f, .08f) }; }, 12, .5f, 0, .03f, c: Val("chaude", 0));
        Semis("Poussiere", "MAT_FX_Poussiere", 26, 40, i => { float a = i * 2.39996f; return new() { p = Rond(a, Al(.9f, 2), .25f), v = Rond(a, Al(1, 4), Al(.4f, 1.8f)), ne = Al(0, 9), vie = Al(.7f, 1.4f), taille = Al(.8f, 1.7f), tour = Al(0, 6.3f) }; }, 0, 2.6f, carte: true);
        Copier("FX_C3_Halo", "Halo", 13, 20, 350, Pos(0, 1.4f, .2f), Taille3(13, 1.6f, 20, 2.6f), Cles("force", 13, .18f, 15, .12f, 20, 0));
        Etincelles("Etincelles", 210, 332, i => { float a = Al(0, 6.3f), t = Al(0, 1); return new() { p = Rond(a, .45f, Mathf.Lerp(.1f, 2, t)), v = Rond(a, Al(1, 7), Al(0, 5)), ne = 7 + 9 * t + Al(-1, 1), vie = Al(.3f, .9f), taille = Taille() }; });
    }
    /// One heavy step.
    static void Fouler()
    {
        Semis("Pierres", "MAT_Pierre", 26, 0, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(.1f, .35f), .03f), v = Rond(a, Al(.6f, 2.8f), Al(1.2f, 3.8f)), axe = Random3(), ne = Al(0, 1), vie = Al(.35f, .7f), taille = Al(.015f, .05f) }; }, 11, .6f, 0, .02f, c: Val("chaude", 0));
        Semis("Poussiere", "MAT_FX_Poussiere", 8, 36, i => { float a = i * 2.39996f; return new() { p = Rond(a, .3f, .15f), v = Rond(a, Al(1.5f, 3.2f), Al(.1f, .7f)), ne = Al(0, 1), vie = Al(.45f, .85f), taille = Al(.45f, .95f), tour = Al(0, 6.3f) }; }, 0, 3, carte: true);
        Etincelles("Etincelles", 24, 331, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, .2f, .05f), v = Rond(a, Al(.6f, 3), Al(.6f, 3.2f)), ne = Al(0, 1), vie = Al(.25f, .6f), taille = Taille() }; });
        Semis("Miettes", "MAT_Pierre", 24, 0, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(.45f, .75f), Al(.5f, 1.8f)), v = Rond(a, Al(.2f, 1), Al(-.2f, .5f)), axe = Random3(), ne = Al(0, 3), vie = Al(.45f, .8f), taille = Al(.010f, .032f) }; }, 11, .4f, 0, .02f, c: Val("chaude", 0));      // shaken off the armour
    }
    /// The armour bursts: what is seen of the blast; the blocks themselves are moved by Colosse.cs.
    static void Eclater()
    {
        Copier("FX_C3_Couronne_Sombre", "Sombre", 0, 26, 20, Pos(0, .03f, 0), Val("graine", 19), Val("vie", 24), Val("t0", -.5f), Ech(1.2f)); Copier("FX_C3_Onde", "Onde", 0, 23, 22, Pos(0, .05f, 0), Val("graine", 61), Val("vie", 22), Val("t0", -.3f), Val("rayon", 5), Val("force", 1.3f), Ech(1.7f));
        Copier("FX_C3_Halo", "Halo", 0, 8, 350, Pos(0, 1.3f, 0), Taille3(0, 2.2f, 8, 3.6f), Cles("force", 0, .65f, 2, .36f, 8, 0)); Copier("FX_C2_Etoile", "Etoile", 0, 4, 353, Pos(0, 1.3f, 0), Ech(4.5f), Cles("force", 0, 1, 4, 0));
        Etincelles("Etincelles", 420, 332, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, .4f, Al(.2f, 2)), v = Rond(a, Al(4, 19), Al(-1, 9)), ne = Al(0, 2), vie = Al(.4f, 1.3f), taille = Taille() }; });
        Semis("Feu", "MAT_FX_Feu_Sort", 60, 317, i => { float a = i * 2.39996f; var g = new Un() { p = Rond(a, Al(.3f, .8f), Al(.3f, 1.9f)), v = Rond(a, Al(5, 14), Al(-.5f, 5)), ne = Al(0, 2.5f), vie = Al(.18f, .45f), taille = Al(.5f, 1.25f), tour = Al(-.3f, .3f) }; g.axe = g.v.normalized; return g; }, -1, 3.2f, turbulence: .4f, carte: true);
        Semis("Pierres", "MAT_Pierre", 150, 0, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(.3f, .7f), Al(.2f, 2)), v = Rond(a, Al(4, 15), Al(0, 7)), axe = Random3(), ne = Al(0, 1), vie = Al(.8f, 1.7f), taille = Al(.03f, .10f) }; }, 13, .5f, 0, .03f, c: Val("chaude", 1.2f));
        Semis("Poussiere", "MAT_FX_Poussiere", 30, 40, i => { float a = i * 2.39996f; return new() { p = Rond(a, Al(.6f, 1.6f), Al(.2f, .7f)), v = Rond(a, Al(8, 18), Al(.2f, 1.6f)), ne = Al(0, 2), vie = Al(.8f, 1.7f), taille = Al(1, 2.3f), tour = Al(0, 6.3f) }; }, 0, 3, carte: true);
        Lampe("Lumiere", FEU, Pos(0, 1.4f, 0), Cles("energie", -1, 0, 0, 2400, 5, 900, 18, 0));
    }
    /// The claw that touched him: +Z is the monster.
    static void Griller()
    {
        Copier("FX_C2_Halo", "Halo", 0, 7, 352, Pos(0, 0, 0), Ech(1.6f), Cles("force", 0, 1, 6, 0)); Copier("FX_C2_Etoile", "Etoile", 0, 4, 353, Pos(0, 0, 0), Ech(3), Cles("force", 0, 1.4f, 4, 0));
        Semis("Eclats", "MAT_Pierre", 46, 0, i => new() { p = Random3() * .12f, v = Random3() * 3.5f + new Vector3(0, Al(1, 4), Al(1, 6)), axe = Random3(), ne = Al(0, 1), vie = Al(.6f, 1.2f), taille = Al(.02f, .08f) }, 12, .5f, 0, .03f, c: Val("chaude", 1.2f));
        Semis("Feu", "MAT_FX_Feu_Sort", 20, 317, i => { float a = Al(0, 6.3f), r = Al(0, .35f); return new() { p = new(Mathf.Sin(a) * r, Mathf.Cos(a) * r, Al(-.2f, .3f)), v = new(Mathf.Sin(a) * Al(.5f, 3), Al(.5f, 4.5f), Al(0, 6)), axe = new(0, 1, 0), ne = Al(-1, 9), vie = Al(.25f, .7f), taille = Al(.4f, .95f), tour = Al(-.6f, .6f) }; }, -1.5f, 2.6f, turbulence: .4f, carte: true);
        Etincelles("Etincelles", 150, 333, i => new() { p = Random3() * .1f, v = Random3() * 5 + new Vector3(0, Al(0, 4), Al(1, 10)), ne = Al(0, 1), vie = Al(.3f, 1), taille = Taille() }); Lampe("Lumiere", FEU, Pos(0, .2f, 0), Cles("energie", -1, 0, 0, 2600, 6, 900, 20, 0));
    }
    static Vector3 Random3() => new(Al(-1, 1), Al(-1, 1), Al(-1, 1));

    // ------------------------------------------------------------------ 3. the magic of a husk breaks: the same layers in cold light
    static void Briser()
    {
        Copier("FX_C2_Halo", "Halo", 0, 8, 352, Pos(0, 0, 0), Taille3(0, 1.3f, 8, 2.2f), Cles("force", 0, .62f, 2, .36f, 7, 0)); Copier("FX_C2_Etoile", "Etoile", 0, 3, 353, Pos(0, 0, 0), Ech(2), Cles("force", 0, .8f, 3, 0));
        Semis("Feu", "MAT_FX_Feu", 34, 317, i => { var d = Random3().normalized; return new() { p = d * .15f, v = d * Al(1.5f, 6.5f), axe = d, ne = Al(-1, 2), vie = Al(.2f, .55f), taille = Al(.35f, .85f), tour = Al(-.3f, .3f) }; }, 0, 3.2f, turbulence: .4f, carte: true);
        Semis("Volutes", "MAT_FX_Feu", 20, 316, i => { var d = Random3().normalized; return new() { p = d * .25f, v = d * Al(.6f, 2.6f), axe = d, ne = Al(1, 5), vie = Al(.4f, .95f), taille = Al(.28f, .62f), tour = Al(-1.2f, 1.2f) }; }, 2.6f, 2.2f, turbulence: .8f, carte: true);
        Etincelles("Etincelles", 170, 333, i => { var d = Random3().normalized; return new() { p = d * .1f, v = d * Al(2, 11), ne = Al(0, 1), vie = Al(.35f, 1.1f), taille = Taille() }; }, 6); foreach (var o in O.Where(o => o.coup == groupe)) o.mat += "_Froid";
        Lampe("Lumiere", new Color(.10f, .95f, .78f), Pos(0, 0, 0), Cles("energie", -1, 0, 0, 2400, 5, 900, 16, 0));
    }

    // ------------------------------------------------------------------ 4. the tornado. He turns towards the smaller angles: what the blade throws leaves that way
    static Vector3 Vent(float a, float tour, float dehors, float haut) => Rond(a - 1.571f, tour) + Rond(a, dehors, haut);
    /// Every half turn: dust and gravel swept by the blade. Nothing burns yet.
    static void Balayage()
    {
        Semis("Poussiere", "MAT_FX_Poussiere", 9, 36, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(1.3f, 2.6f), Al(.15f, .4f)), v = Vent(a, Al(2, 5), Al(.6f, 2), Al(.1f, .8f)), ne = Al(0, 6), vie = Al(.5f, 1), taille = Al(.6f, 1.3f), tour = Al(0, 6.3f) }; }, 0, 2, carte: true);
        Semis("Gravier", "MAT_Pierre", 20, 0, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(1, 3), .03f), v = Vent(a, Al(2, 7), Al(.5f, 3), Al(1, 3.6f)), axe = Random3(), ne = Al(0, 6), vie = Al(.35f, .8f), taille = Al(.02f, .06f) }; }, 9.8f, .8f, 0, .02f, c: Val("chaude", 0));
    }
    /// The whirlwind becomes a tornado: the floor bursts, everything goes up in a spiral.
    static void Dechainer()
    {
        Copier("FX_C3_Onde", "Onde", 0, 25, 22, Pos(0, .05f, 0), Val("graine", 41), Val("vie", 24), Val("t0", -.3f), Val("rayon", 5), Val("force", 1.2f), Ech(1.9f));
        Copier("FX_C3_Halo", "Halo", 0, 7, 350, Pos(0, 1.6f, 0), Taille3(0, 2.4f, 7, 3.4f), Cles("force", 0, .5f, 2, .30f, 7, 0));
        Semis("Traits", "MAT_FX_Etincelle", 320, 330, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(.8f, 3), Al(.05f, 1.6f)), v = Vent(a, Al(5, 16), Al(-1, 4), Al(2, 17)), ne = Al(0, 5), vie = Al(.4f, 1.2f), taille = Taille() }; }, 5, 1.6f, .7f, turbulence: .5f, c: Val("trait", 1));
        Semis("Pierres", "MAT_Pierre", 90, 0, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(.8f, 3.6f), .03f), v = Vent(a, Al(2, 7), Al(0, 3), Al(3, 10)), axe = Random3(), ne = Al(0, 3), vie = Al(.7f, 1.4f), taille = Al(.03f, .09f) }; }, 9.8f, .5f, 0, .03f, c: Val("chaude", .8f));
        Semis("Poussiere", "MAT_FX_Poussiere", 20, 40, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(1.5f, 3), .3f), v = Vent(a, Al(3, 7), Al(4, 10), Al(.2f, 1)), ne = Al(0, 3), vie = Al(.7f, 1.4f), taille = Al(1, 2.2f), tour = Al(0, 6.3f) }; }, 0, 2.6f, carte: true);
        Lampe("Lumiere", FEU, Pos(0, 1.2f, 2.6f), Cles("energie", -1, 0, 0, 3000, 5, 1400, 18, 0));
    }
    /// He lets go: what was turning leaves straight ahead.
    static void Disperser()
    {
        Copier("FX_C3_Onde", "Onde", 0, 31, 22, Pos(0, .05f, 0), Val("graine", 53), Val("vie", 30), Val("t0", -.3f), Val("rayon", 5), Val("force", 1.3f), Ech(3)); Copier("FX_C3_Halo", "Halo", 0, 9, 350, Pos(0, 1.4f, 0), Taille3(0, 3, 9, 4), Cles("force", 0, .7f, 2, .40f, 9, 0));
        Semis("Traits", "MAT_FX_Etincelle", 420, 330, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(.8f, 3), Al(.1f, 4)), v = Vent(a, Al(4, 13), Al(6, 24), Al(-1, 11)), ne = Al(0, 2.5f), vie = Al(.4f, 1.4f), taille = Taille() }; }, 8, 1.7f, .75f, turbulence: .4f, c: Val("trait", 1));
        Semis("Pierres", "MAT_Pierre", 130, 0, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(1, 3.4f), Al(.05f, 4)), v = Vent(a, Al(2, 7), Al(4, 13), Al(0, 7)), axe = Random3(), ne = Al(0, 2), vie = Al(.8f, 1.7f), taille = Al(.03f, .09f) }; }, 11, .5f, 0, .03f, c: Val("chaude", .8f));
        Semis("Poussiere", "MAT_FX_Poussiere", 30, 40, i => { float a = Al(0, 6.3f); return new() { p = Rond(a, Al(1, 3), Al(.2f, .7f)), v = Vent(a, Al(2, 6), Al(8, 22), Al(.2f, 1.6f)), ne = Al(0, 2), vie = Al(.8f, 1.7f), taille = Al(1.1f, 2.5f), tour = Al(0, 6.3f) }; }, 0, 3, carte: true);
        Lampe("Lumiere", FEU, Pos(0, 1, 2.8f), Cles("energie", -1, 0, 0, 3600, 5, 1700, 20, 0));
    }
}
