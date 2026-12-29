using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// Rebuilds materials, effect prefabs, husks, orc and scene from the files exported by orc_blademaster_opus_unity/scripts and ecorce_concept/v2/scripts/jeu.py (Blender side). Menu: Orc.
public static partial class Construire
{
    const string R = "Assets/Orc/", SCENE = R + "Arene.unity";
    [Serializable] class JProp { public string n; public float v; }
    [Serializable] class JObjet { public string nom, coup, mat, forme, genre; public float v0, v1, avance, prof; public JProp[] props; public Canal[] canaux; public float[] points, sommets, normales, uv, tv; public int[] tris; public int nb; }
    [Serializable] class JLum { public string nom, coup; public float[] couleur; public float rayon; public Canal[] canaux; }
    [Serializable] class JStudio { public string nom; public float[] dir, couleur, energie; }
    [Serializable] class JAura { public string nom, mat; public Canal[] canaux; }
    [Serializable] class JContact { public float v; public float[] p, d, n, pied; }
    [Serializable] class JForme { public string nom; public float[] centre, dehors, sommets, normales, uv, fond; public int[] tris; }
    [Serializable] class JCam { public float[] pos, vise; public float focale, capteur; }
    [Serializable] class J { public JObjet[] objets; public JLum[] lumieres; public JStudio[] studio; public JAura[] aura; public Canal[] globaux; public float[] racine, lame, impact; public Coup[] coups; public JContact[] contacts; public JCam camera; public JForme[] formes; }
    static J j; static Texture3D bruit; static readonly Dictionary<string, Material> mats = new();
    static Vector3 V3(float[] a, int i = 0) => new(a[i * 3], a[i * 3 + 1], a[i * 3 + 2]);
    static Vector3[] VV(float[] a) { var r = new Vector3[a.Length / 3]; for (int i = 0; i < r.Length; i++) r[i] = V3(a, i); return r; }
    static Canal C(Canal[] l, string n) => l?.FirstOrDefault(c => c.n == n) ?? new Canal { n = n, l = 1, d = new float[0] };
    static Color Coul(float[] a) => new(a[0], a[1], a[2]);
    static T Sauver<T>(T o, string chemin) where T : UnityEngine.Object { AssetDatabase.DeleteAsset(chemin); AssetDatabase.CreateAsset(o, chemin); return o; }

    [MenuItem("Orc/Tout reconstruire")] public static void Tout() { Importer(); Matieres(); Prefabs(); Demesure(); Ecorces(); Rodeurs(); Gardiens(); Sortileges(); Scene(); }
    /// Runs steps and writes the result to a new file, so that a remote caller can time out without losing it.
    public static void Lancer(string etapes, string rapport)
    {
        string r = ""; try { foreach (var e in etapes.Split(',')) { var t = DateTime.Now; typeof(Construire).GetMethod(e, System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public).Invoke(null, null); r += $"{e} ok {(DateTime.Now - t).TotalSeconds:0.0}s\n"; } r += "FINI"; } catch (Exception x) { r += "ERREUR " + (x.InnerException ?? x); }
        File.WriteAllText(rapport, r);
    }

    // ------------------------------------------------------------------ textures and model
    [MenuItem("Orc/1 Importer")] public static void Importer()
    {
        AssetDatabase.Refresh(); Fusion("T_Sol_Rugosite", "T_Sol_Spec"); AssetDatabase.Refresh();
        foreach (var f in Directory.GetFiles(R + "Textures", "*.png")) Regler(f);
        Modele();
    }
    static void Regler(string f)
    {
            var t = (TextureImporter)AssetImporter.GetAtPath(f); bool n = f.Contains("Normale"), coul = f.Contains("Couleur"); t.textureType = n ? TextureImporterType.NormalMap : TextureImporterType.Default; t.sRGBTexture = coul; t.maxTextureSize = 8192; t.mipmapEnabled = true; t.anisoLevel = 8; t.wrapMode = f.Contains("Grain") ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
            t.textureCompression = f.Contains("Orc") || f.Contains("Colosse") ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Compressed; t.alphaSource = TextureImporterAlphaSource.FromInput;
            if (f.Contains("Meches")) { t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = .45f; }                                             // single hairs do not vanish with distance
            if (f.Contains("Matieres")) { var s = new TextureImporterSettings(); t.ReadTextureSettings(s); s.textureShape = TextureImporterShape.Texture2DArray; s.flipbookColumns = 1; s.flipbookRows = 8; s.wrapMode = TextureWrapMode.Repeat; t.SetTextureSettings(s); }
            t.SaveAndReimport();
    }
    /// Alone after a new export: the clips are read again, their lengths may have changed.
    [MenuItem("Orc/1 bis Modele")] public static void Modele() { AssetDatabase.Refresh(); foreach (var nom in new[] { "Orc", "Ecorce", "Rodeur", "Gardien" }) Modele(nom); }
    static void Modele(string nom)
    {
        var m = (ModelImporter)AssetImporter.GetAtPath(R + $"Modele/{nom}.fbx"); m.materialImportMode = ModelImporterMaterialImportMode.None; m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.CalculateMikk; m.meshCompression = ModelImporterMeshCompression.Off;
        m.indexFormat = ModelImporterIndexFormat.Auto; m.animationCompression = ModelImporterAnimationCompression.Off; if (nom.StartsWith("Gardien")) { m.animationCompression = ModelImporterAnimationCompression.Optimal; m.animationRotationError = m.animationPositionError = m.animationScaleError = .05f; } m.importCameras = m.importLights = false; m.importBlendShapes = false; m.isReadable = m.generateMeshLods = nom != "Orc"; m.globalScale = nom == "Rodeur" ? Ecorce.HAUT / Ecorce.GRAND : 1; m.optimizeGameObjects = false; m.preserveHierarchy = nom == "Gardien_Sorts"; m.resampleCurves = false; m.maxBonesPerVertex = 4; m.skinWeights = ModelImporterSkinWeights.Standard;
        var cl = m.defaultClipAnimations; foreach (var c in cl) { c.name = c.takeName.Split('|').Last(); c.loopTime = c.name is not ("Combo" or "Attaque" or "Surf" or "Pietinement" or "Fleau" or "Mort" or "Moulinet" or "Herse" or "Cage" or "Chute"); c.wrapMode = WrapMode.Default; } m.clipAnimations = cl; m.SaveAndReimport();
    }
    /// URP reads smoothness in alpha. Blender baked the roughness of the floor.
    static void Fusion(string src, string dst)
    {
        if (!File.Exists(R + $"Textures/{src}.png")) return;
        var a = new Texture2D(2, 2, TextureFormat.RGBA32, false, true); a.LoadImage(File.ReadAllBytes(R + $"Textures/{src}.png")); int w = a.width, k = 2, n = w / k; var p = a.GetPixels32(); var q = new Color32[n * n];
        for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
        {
            var c = p[y * k * w + x * k];
            float d = new Vector2(x - n / 2, y - n / 2).magnitude / n * 32, f = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(8, 15, d)); byte s = (byte)Mathf.RoundToInt(10.2f * f); q[y * n + x] = new Color32(s, s, s, (byte)(255 - c.r));
        }
        var b = new Texture2D(n, n, TextureFormat.RGBA32, false, true); b.SetPixels32(q); File.WriteAllBytes(R + $"Textures/{dst}.png", b.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(a); UnityEngine.Object.DestroyImmediate(b);
        AssetDatabase.DeleteAsset(R + $"Textures/{src}.png");
    }

    // ------------------------------------------------------------------ noise and materials
    /// Four tiling Perlin fields with Blender's gradients and range.
    static Texture3D Bruit()
    {
        const int N = 128, P = 16; var px = new Color[N * N * N]; var al = new System.Random(7); var canaux = new float[4][];
        for (int c = 0; c < 4; c++)
        {
            var h = new int[P * P * P]; for (int i = 0; i < h.Length; i++) h[i] = al.Next(16); var o = canaux[c] = new float[N * N * N];
            float G(int x, int y, int z, float fx, float fy, float fz) { int k = h[(x & 15) + P * ((y & 15) + P * (z & 15))]; float u = k < 8 ? fx : fy, vt = k == 12 || k == 14 ? fx : fz, v = k < 4 ? fy : vt; return ((k & 1) != 0 ? -u : u) + ((k & 2) != 0 ? -v : v); }
            static float F(float t) => t * t * t * (t * (t * 6 - 15) + 10);
            System.Threading.Tasks.Parallel.For(0, N, z => { for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)
            {
                float X = (x + .5f) * P / N, Y = (y + .5f) * P / N, Z = (z + .5f) * P / N; int a = (int)X, b = (int)Y, d = (int)Z; float fx = X - a, fy = Y - b, fz = Z - d, u = F(fx), v = F(fy), w = F(fz); float L(float p, float q, float t) => p + (q - p) * t;
                o[x + N * (y + N * z)] = .982f * L(L(L(G(a, b, d, fx, fy, fz), G(a + 1, b, d, fx - 1, fy, fz), u), L(G(a, b + 1, d, fx, fy - 1, fz), G(a + 1, b + 1, d, fx - 1, fy - 1, fz), u), v), L(L(G(a, b, d + 1, fx, fy, fz - 1), G(a + 1, b, d + 1, fx - 1, fy, fz - 1), u), L(G(a, b + 1, d + 1, fx, fy - 1, fz - 1), G(a + 1, b + 1, d + 1, fx - 1, fy - 1, fz - 1), u), v), w);
            } });
        }
        for (int i = 0; i < px.Length; i++) px[i] = new Color(canaux[0][i], canaux[1][i], canaux[2][i], canaux[3][i]);
        var fin = new Texture3D(N, N, N, TextureFormat.RGBAHalf, true); fin.SetPixels(px); fin.Apply(true, false);
        // 8 bits per channel: AMD cards read 16 bits far slower, and almost every shader reads this noise. 1.2 ms in a big fight, 0.2 ms in a calm one, no difference to the eye
        var t3 = new Texture3D(N, N, N, UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_SNorm, UnityEngine.Experimental.Rendering.TextureCreationFlags.MipChain) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, name = "Bruit" };
        for (int l = 0; l < fin.mipmapCount; l++) { var c = fin.GetPixels(l); var o = new sbyte[c.Length * 4]; for (int i = 0; i < o.Length; i++) o[i] = (sbyte)Mathf.RoundToInt(Mathf.Clamp(c[i / 4][i % 4], -1, 1) * 127); t3.SetPixelData(o, l); }
        UnityEngine.Object.DestroyImmediate(fin); t3.Apply(false, false); return t3;
    }
    static Vector4 Hex(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c.linear; }
    static void Entier(Material m) => Ecorce.Entier(m);
    /// Burns, and its depth is drawn first: only for renderers that carry ProfondeurHorde.COUCHE, any other would not show. See Ronger too.
    static void Devant(Material m) { m.EnableKeyword("_DEVANT"); m.SetFloat("_ZTest", (float)CompareFunction.Equal); m.SetFloat("_ZWrite", 0); }
    [MenuItem("Orc/2 Matieres")] public static void Matieres()
    {
        bruit = Sauver(Bruit(), R + "Effets/Bruit.asset"); mats.Clear(); Shader fx = Shader.Find("Orc/FX"), so = Shader.Find("Orc/Solide");
        Material M(string nom, Shader s, params string[] cles) { var m = new Material(s) { name = nom }; foreach (var k in cles) if (k != null) m.EnableKeyword(k); m.SetTexture("_Bruit", bruit); mats[nom] = Sauver(m, R + $"Materiaux/{nom}.mat"); return m; }
        void F(string nom, string g, string v = null) => M("MAT_FX_" + nom, fx, "_G_" + g, v);
        F("Arc", "ARC"); F("Arc_Sombre", "ARC_SOMBRE"); F("Fil", "FIL"); F("Feu", "FEU", "_V_GRAIN"); F("Halo", "HALO", "_V_CARTE"); F("Etoile", "ETOILE", "_V_CARTE"); F("Couronne", "COURONNE"); F("Couronne_Sombre", "COURONNE_SOMBRE"); F("Onde", "ONDE"); F("Suie", "SUIE"); F("Lave", "LAVE"); F("Fissure", "FISSURE"); F("Colonne", "COLONNE");
        F("Eclair", "ECLAIR", "_V_RUBAN"); F("Eclair_Froid", "ECLAIR_FROID", "_V_RUBAN"); F("Aura", "AURA"); F("Etincelle", "ETINCELLE", "_V_GRAIN"); F("Plat", "PLAT"); F("Plat_Sombre", "PLAT_SOMBRE", "_V_CARTE");
        foreach (var (n, c, s, op, l) in new[] { ("Fumee", "6A6468", "09080B", .80f, 1f), ("Poussiere", "7C7F88", "2B2E36", .42f, .8f), ("Brume", "4A5A72", "1A222E", .10f, .5f) }) { F(n, "FUMEE", "_V_GRAIN"); var m = mats["MAT_FX_" + n]; m.SetVector("_FumC", Hex(c)); m.SetVector("_FumS", Hex(s)); m.SetFloat("_OpFum", op); m.SetFloat("_LueurFum", l); }
        void S(string nom, string a, string b, float chaude, Vector4 e, bool bois, bool grain, bool coupe = false) { var m = M(nom, so, bois ? "_S_BOIS" : null, grain ? "_V_GRAIN" : null); m.SetVector("_C1", Hex(a)); m.SetVector("_C2", Hex(b)); m.SetFloat("_Chaude", chaude); m.SetVector("_Etire", e); m.SetFloat("_Coupe", coupe ? 1 : 0); }
        S("MAT_Dalle", "2A2C32", "62656C", 1, Vector4.one * 4, false, false); S("MAT_Rocher", "22262C", "565B62", 1, Vector4.one * 4, false, false); S("MAT_Pierre", "2A2A30", "5A5C64", 2, Vector4.one * 4, false, true);
        S("MAT_Paille_Brins", "24130C", "8A5533", 0, new(22, 22, 2.4f), true, true); S("MAT_FX_Coupe", "3E2712", "8A6232", 0, new(9, 9, 9), true, false, true);
        var lit = Shader.Find("Universal Render Pipeline/Lit"); Texture2D T(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{n}.png");
        foreach (var g in new[] { "Corps", "Tenue", "Sabre" }) { var m = M("MAT_Orc_" + g, so, "_S_ORC"); m.SetTexture("_Couleur", T($"T_Orc_{g}_Couleur")); m.SetTexture("_Metal", T($"T_Orc_{g}_Metal")); m.SetTexture("_Matieres", AssetDatabase.LoadAssetAtPath<Texture2DArray>(R + "Textures/T_Orc_Matieres.png")); }
        var ec = M("MAT_Ecorce", so, "_S_ECORCE"); ec.SetTexture("_Couleur", T("T_Ecorce_Couleur")); ec.SetTexture("_Metal", T("T_Ecorce_Masque")); ec.SetTexture("_Normale", T("T_Ecorce_Normale")); var vif = M("MAT_Ecorce_Vif", so, "_S_ECORCE"); vif.CopyPropertiesFromMaterial(ec); Entier(vif);      // the living; its pieces, which burn, keep the other one
        M("MAT_Orc_Cheveux", Shader.Find("Orc/Cheveux")).SetTexture("_Meches", T("T_Orc_Meches"));
        var sol = M("MAT_Sol", Shader.Find("Orc/Sol")); sol.SetTexture("_BaseMap", T("T_Sol_Couleur")); sol.SetTexture("_SpecGlossMap", T("T_Sol_Spec")); sol.SetTexture("_BumpMap", T("T_Sol_Normale"));
        S("MAT_Racine", "241B13", "75614B", 0, new(9, 9, 9), true, false); var os = M("MAT_Os", so, "_S_ECORCE"); os.CopyPropertiesFromMaterial(ec); os.SetFloat("_Coeur", 0); Entier(mats["MAT_Racine"]); Entier(os); Devant(ec); Devant(mats["MAT_FX_Coupe"]);
        M("MAT_Ciel", Shader.Find("Orc/Ciel")); M("MAT_Brume", Shader.Find("Orc/Brume")); M("MAT_Lueur", Shader.Find("Orc/Lueur")); M("MAT_Braise", Shader.Find("Orc/Lueur")).SetFloat("_Force", 7); M("MAT_Traine", Shader.Find("Orc/Traine")); M("MAT_Traine_Poudre", Shader.Find("Orc/Traine")).SetFloat("_Poudre", 1); var gr = new Material(lit); gr.SetColor("_BaseColor", new Color(.17f, .18f, .21f)); gr.SetFloat("_Smoothness", .15f); mats["Gravier"] = Sauver(gr, R + "Materiaux/MAT_Gravier.mat");
        var choc = new Material(Shader.Find("Orc/Choc")); mats["Choc"] = Sauver(choc, R + "Materiaux/MAT_Choc.mat"); AssetDatabase.SaveAssets();
    }
    static Material Mat(string n) => mats.TryGetValue(n, out var m) && m ? m : mats[n] = AssetDatabase.LoadAssetAtPath<Material>(R + $"Materiaux/{(n.StartsWith("MAT_") ? n : "MAT_" + n)}.mat");
    static void Lire() { j = JsonUtility.FromJson<J>(File.ReadAllText(R + "Effets/fx.json")); }

    // ------------------------------------------------------------------ effect prefabs
    /// Distance from the camera of the video to a grain a quarter of a second after its birth: Blender sorts every grain on its own.
    static float Prof(float[] P, int k) { Vector3 cp = V3(j.camera.pos), av = (V3(j.camera.vise) - cp).normalized; const float t = .25f; return Vector3.Dot(new Vector3(-P[k] - P[k + 3] * t, P[k + 2] + P[k + 5] * t, -P[k + 1] - P[k + 4] * t) - cp, av); }
    static Mesh Maille(JObjet o, UnityEngine.Object boite)
    {
        var m = new Mesh { name = o.nom };
        if (o.genre == "particules")
        {
            var f = j.formes.First(x => x.nom == o.forme); int nf = f.sommets.Length / 3, S = 14; if (o.points.Length != o.nb * S) throw new Exception("points " + o.nom); List<Vector3> v = new(), n = new(); List<Vector4> a = new(), b = new(), c = new(), d = new(); var t = new List<int>(); var P = o.points;
            foreach (int i in Enumerable.Range(0, o.nb).OrderByDescending(i => Prof(P, i * S))) { int k = i * S, b0 = v.Count; for (int q = 0; q < nf; q++) { var s = V3(f.sommets, q); v.Add(new(-P[k], P[k + 2], -P[k + 1])); n.Add(V3(f.normales, q)); a.Add(s); b.Add(new(P[k + 3], P[k + 4], P[k + 5], P[k + 6])); c.Add(new(P[k + 7], P[k + 8], P[k + 12], P[k + 13])); d.Add(new(P[k + 9], P[k + 10], P[k + 11])); } foreach (int q in f.tris) t.Add(b0 + q); }
            m.indexFormat = IndexFormat.UInt32; m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, a); m.SetUVs(1, b); m.SetUVs(2, c); m.SetUVs(3, d); m.SetTriangles(t, 0);
        }
        else
        {
            var v = VV(o.sommets); m.vertices = v; m.normals = VV(o.normales); var a = new Vector4[v.Length]; int cu = o.uv.Length / v.Length; for (int i = 0; i < v.Length; i++) if (cu > 0) a[i] = new(o.uv[i * cu], o.uv[i * cu + 1], 0, cu > 3 ? o.uv[i * cu + 3] : 0); m.SetUVs(0, a); if (o.tv.Length > 0) m.SetUVs(1, o.tv.Select(x => new Vector4(x, 0, 0, 0)).ToArray()); m.triangles = o.tris;
        }
        if (!o.mat.StartsWith("MAT_Rocher") || o.coup != "Decor") m.bounds = new Bounds(Vector3.zero, Vector3.one * (o.coup[0] == 'X' ? 48 : 24)); AssetDatabase.AddObjectToAsset(m, boite); return m;
    }
    static Effet Groupe(string coup, UnityEngine.Object boite, Dictionary<string, int> rang, Canal lueur)
    {
        var g = new GameObject("FX_" + coup); var e = g.AddComponent<Effet>(); var P = new List<Effet.Piste>(); e.impact = V3(j.impact); Canal vide = new() { l = 1, d = new float[0] };
        foreach (var o in j.objets.Where(o => o.coup == coup && !(coup == "Decor" && o.genre == "maille")))
        {
            var x = new GameObject(o.nom); x.transform.SetParent(g.transform, false); x.AddComponent<MeshFilter>().sharedMesh = Maille(o, boite); var r = x.AddComponent<MeshRenderer>(); bool solide = !o.mat.StartsWith("MAT_FX"); r.sharedMaterial = Mat(o.mat == "MAT_Paille" ? "MAT_Paille_Brins" : o.mat); r.shadowCastingMode = solide && o.mat != "MAT_Paille" ? ShadowCastingMode.On : ShadowCastingMode.Off; r.receiveShadows = solide; r.sortingOrder = solide ? 0 : rang[o.nom]; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.enabled = false;
            var val = o.props.Select(p => new Canal { n = p.n, l = 1, d = new[] { p.v } }).Concat(o.canaux.Where(c => c.n is not ("pos" or "rot" or "ech") && c.n != "queue")).ToList(); if (o.avance != 0) val.Add(new Canal { n = "avance", l = 1, d = new[] { o.avance } }); if (coup == "Decor") val.Add(new Canal { n = "boucle", l = 1, d = new[] { 1f } });
            P.Add(new() { rendu = r, v0 = o.v0, v1 = o.v1, solide = solide && o.genre == "maille", pos = C(o.canaux, "pos"), rot = C(o.canaux, "rot"), ech = C(o.canaux, "ech"), lueur = coup == "C3" ? lueur : vide, valeurs = val.ToArray() });
        }
        foreach (var l in j.lumieres.Where(l => l.coup == coup))
        {
            var x = new GameObject(l.nom); x.transform.SetParent(g.transform, false); var L = x.AddComponent<Light>(); L.type = LightType.Point; L.color = Coul(l.couleur).gamma; L.range = coup[0] == 'X' ? 18 : coup == "C3" ? 14 : 8; L.intensity = 0; L.shadows = LightShadows.None; L.enabled = false;
            P.Add(new() { lumiere = L, v0 = -999, v1 = 9999, pos = C(l.canaux, "pos"), rot = vide, ech = vide, lueur = vide, valeurs = new[] { C(l.canaux, "energie") } });
        }
        e.pistes = P.ToArray(); e.fin = coup switch { "C3" or "X4" or "X5" => 165, "X6" or "X_Sillage" => 45, "Decor" => 1e9f, _ => 80 }; e.enBoucle = coup == "Decor"; if (coup is "C3" or "X4" or "X5") { e.fondu0 = 122; e.fondu1 = 160; }
        var pf = PrefabUtility.SaveAsPrefabAsset(g, R + $"Effets/FX_{coup}.prefab"); UnityEngine.Object.DestroyImmediate(g); return pf.GetComponent<Effet>();
    }
    [MenuItem("Orc/3 Prefabs")] public static void Prefabs()
    {
        Lire(); var boite = Sauver(ScriptableObject.CreateInstance<Donnees>(), R + "Effets/Combo.asset"); var D = boite;
        D.racine = new Canal { n = "racine", l = 4, d = j.racine }; D.lame = new Canal { n = "lame", l = 6, d = j.lame }; D.coups = j.coups; D.contacts = j.contacts.Select(c => new Contact { v = c.v, p = V3(c.p), d = V3(c.d) }).ToArray(); D.impact = V3(j.impact);
        D.auraOpacite = C(j.aura[0].canaux, "opacite"); D.auraTeinte = C(j.aura[0].canaux, "teinte"); D.secx = C(j.globaux, "secx"); D.secy = C(j.globaux, "secy"); D.focale = C(j.globaux, "focale"); D.studio = j.studio.Select(s => new Canal { n = s.nom, l = 1, d = s.energie }).ToArray();
        var ll = j.lumieres.Where(l => l.coup == "Lame").ToArray(); D.lamePos = C(ll[0].canaux, "pos"); var en = C(ll[0].canaux, "energie"); D.lameEnergie = new Canal { n = "energie", l = 1, d = en.d.Select(x => x * ll.Length).ToArray() };
        // transparent layers are drawn from the farthest origin to the nearest, as EEVEE does
        static float Rang(JObjet o) => o.mat is "MAT_FX_Suie" or "MAT_FX_Lave" or "MAT_FX_Fissure" ? 100 + o.prof : o.genre == "particules" ? Enumerable.Range(0, o.nb).Average(i => Prof(o.points, i * 14)) : o.prof - o.avance;
        var rang = j.objets.Select((o, i) => (o, i)).OrderByDescending(x => Mathf.Round(Rang(x.o) * 1000)).ThenBy(x => x.i).Select((x, k) => (x.o.nom, k)).ToDictionary(x => x.nom, x => x.k + 1); var lueur = C(j.globaux, "lueur"); foreach (var c in new[] { "C1", "C2", "C3", "C1c", "C2c", "Decor" }) Groupe(c, boite, rang, lueur);
        Joncher(D); EditorUtility.SetDirty(D); AssetDatabase.SaveAssets();
    }

    // ------------------------------------------------------------------ what lies on the floor
    /// Roots that crawl out of the stone and dive back into it, never higher than a hand: the blade is dragged there.
    static Mesh Racine(int graine)
    {
        var h = new System.Random(graine); float Alea(float a, float b) => a + (b - a) * (float)h.NextDouble(); var v = new List<Vector3>(); var t = new List<int>(); const int C = 7; const float PAS = .11f;
        void Branche(Vector3 p, float cap, float r, float l, int rang)
        {
            int k = Mathf.CeilToInt(l / PAS), b = v.Count; float ph = Alea(0, 6), vire = 0; var suite = new List<Action>();
            for (int i = 0; i <= k; i++)
            {
                float q = i / (float)k, g = r * Mathf.Lerp(1, .25f, q) * (1 + .16f * Mathf.Sin(i * 1.9f + ph)), bout = Mathf.Min(i, k - i) / 4f; vire = Mathf.Lerp(vire, Alea(-34, 34), .35f); cap += vire; var d = Quaternion.Euler(0, cap, 0); p += d * Vector3.forward * PAS; float y = g * (.10f + .35f * Mathf.Sin(i * .42f + ph)) - 1.7f * r * Mathf.Pow(1 - Mathf.Clamp01(bout), 2);
                for (int c = 0; c < C; c++) { float a = c * Mathf.PI * 2 / C + i * .12f, n = g * (1 + .20f * Mathf.Sin(3 * a + i * .7f + ph) + Alea(-.07f, .07f)); v.Add(p + d * new Vector3(Mathf.Cos(a) * n, y + Mathf.Sin(a) * n * .9f, 0)); if (i < k) { int x = b + i * C + c, z = b + i * C + (c + 1) % C; t.AddRange(new[] { x, z, x + C, z, z + C, x + C }); } }
                if (rang < 2 && i > 2 && i < k - 5 && h.NextDouble() < .17) { Vector3 o = p; float cc = cap + Alea(28, 62) * (h.Next(2) * 2 - 1), gg = g * .74f, ll = (l - i * PAS) * Alea(.5f, .85f); suite.Add(() => Branche(o, cc, gg, ll, rang + 1)); }
            }
            foreach (var s in suite) s();
        }
        int nb = 2 + h.Next(3); float c0 = Alea(0, 360); for (int i = 0; i < nb; i++) Branche(Vector3.zero, c0 + i * 360f / nb + Alea(-30, 30), Alea(.045f, .068f), Alea(1.8f, 3.6f), 0);
        var m = new Mesh { name = "Racine_" + graine }; m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m;
    }
    /// The skull of a husk, cut off its rest pose and centred.
    static Mesh Crane()
    {
        var s = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Modele/Ecorce.fbx").GetComponentInChildren<SkinnedMeshRenderer>(); var o = s.sharedMesh; var M = s.transform.localToWorldMatrix; var os = s.bones.Select(b => b.name is "tete" or "machoire").ToArray(); var garde = o.boneWeights.Select(w => os[w.boneIndex0]).ToArray();
        var tris = o.triangles; var t = new List<int>(); for (int i = 0; i < tris.Length; i += 3) if (garde[tris[i]] && garde[tris[i + 1]] && garde[tris[i + 2]]) t.AddRange(new[] { tris[i], tris[i + 1], tris[i + 2] });
        var ids = t.Distinct().ToArray(); var nv = ids.Select((x, i) => (x, i)).ToDictionary(x => x.x, x => x.i); var P = o.vertices; var N = o.normals; var T = o.tangents; var U = o.uv; var p = ids.Select(i => M.MultiplyPoint3x4(P[i])).ToArray(); var c = new Bounds(p[0], Vector3.zero); foreach (var x in p) c.Encapsulate(x);
        var m = new Mesh { name = "Crane" }; m.SetVertices(p.Select(x => x - c.center).ToArray()); m.SetNormals(ids.Select(i => M.MultiplyVector(N[i]).normalized).ToArray()); m.SetTangents(ids.Select(i => { Vector3 x = M.MultiplyVector(T[i]).normalized; return new Vector4(x.x, x.y, x.z, T[i].w); }).ToArray()); m.SetUVs(0, ids.Select(i => U[i]).ToArray()); m.SetTriangles(t.Select(i => nv[i]).ToArray(), 0); m.RecalculateBounds(); Debug.Log($"Crane : {t.Count / 3} triangles, {m.bounds.size}"); return m;
    }
    static void Joncher(Donnees D)
    {
        foreach (var m in AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Combo.asset").OfType<Mesh>().Where(m => m.name.StartsWith("Racine_") || m.name == "Crane").ToArray()) UnityEngine.Object.DestroyImmediate(m, true);
        D.racines = Enumerable.Range(1, 5).Select(Racine).ToArray(); D.crane = Crane(); D.bois = Mat("MAT_Racine"); D.os = Mat("MAT_Os"); foreach (var m in D.racines.Append(D.crane)) AssetDatabase.AddObjectToAsset(m, D);
    }

    /// Skinned husk with its three clips, its heart and its breath.
    [MenuItem("Orc/3 bis Ecorce")] public static void Ecorces()
    {
        var g = new GameObject("Ecorce"); var cc = g.AddComponent<CapsuleCollider>(); cc.radius = .30f; cc.height = 1.9f; cc.center = Vector3.up * .95f; var E = g.AddComponent<Ecorce>(); var fbx = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(R + "Modele/Ecorce.fbx")); fbx.transform.SetParent(g.transform, false);
        E.animator = fbx.GetComponent<Animator>(); if (!E.animator) E.animator = fbx.AddComponent<Animator>(); E.animator.applyRootMotion = false; E.animator.cullingMode = AnimatorCullingMode.AlwaysAnimate; E.matieres = new[] { Mat("MAT_Ecorce"), Mat("MAT_FX_Coupe") }; E.peau = fbx.GetComponentInChildren<SkinnedMeshRenderer>(); E.peau.sharedMaterial = Mat("MAT_Ecorce_Vif"); E.peau.updateWhenOffscreen = true; E.peau.reflectionProbeUsage = ReflectionProbeUsage.Off;
        var clips = AssetDatabase.LoadAllAssetsAtPath(R + "Modele/Ecorce.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToDictionary(c => c.name); E.repos = clips["Repos"]; E.marche = clips["Marche"]; E.attaque = clips["Attaque"];
        var x = new GameObject("Lueur"); x.transform.SetParent(E.peau.bones.First(b => b.name == "coeur"), false); var L = E.lueur = x.AddComponent<Light>(); L.type = LightType.Point; L.range = 3.2f; L.color = new Color(.10f, .95f, .78f); L.shadows = LightShadows.None;
        var tete = E.peau.bones.First(b => b.name == "tete"); var car = AssetDatabase.LoadAssetAtPath<Mesh>(R + "Effets/Oeil.asset"); if (!car) { car = new Mesh { name = "Oeil", vertices = new Vector3[] { new(-.5f, -.5f), new(.5f, -.5f), new(.5f, .5f), new(-.5f, .5f) }, uv = new Vector2[] { new(0, 0), new(1, 0), new(1, 1), new(0, 1) }, colors = Enumerable.Repeat(new Color(.12f, 1, .82f, 1), 4).ToArray(), triangles = new[] { 0, 2, 1, 0, 3, 2 } }; AssetDatabase.CreateAsset(car, R + "Effets/Oeil.asset"); }
        E.yeux = new[] { new Vector3(.091f, 1.588f, .497f), new(-.115f, 1.599f, .497f) }.Select(p =>                                     // sockets of the skull in the rest pose
        {
            var o = new GameObject("Orbite").transform; o.position = p; o.SetParent(tete, true); var q = new GameObject("Oeil"); q.transform.SetParent(o, false); q.AddComponent<MeshFilter>().sharedMesh = car; var r = q.AddComponent<MeshRenderer>(); r.sharedMaterial = Mat("Lueur"); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; return r;
        }).ToArray();
        var s = E.souffle = g.AddComponent<AudioSource>(); s.clip = AssetDatabase.LoadAssetAtPath<AudioClip>(R + "Sons/06-Lame-Revers.wav"); s.playOnAwake = false; s.pitch = .62f; s.volume = .55f; s.spatialBlend = .7f; s.minDistance = 4;
        PrefabUtility.SaveAsPrefabAsset(g, R + "Effets/Ecorce.prefab"); UnityEngine.Object.DestroyImmediate(g); AssetDatabase.SaveAssets();
    }

    // ------------------------------------------------------------------ scene
    /// The baked ground, 32 m wide, repeated 5 x 5 times: one square out of two is mirrored, so no seam shows.
    static void Dalles(Mesh ms)
    {
        var v = new List<Vector3>(); var u = new List<Vector2>(); var t = new List<int>();
        for (int i = -2; i <= 2; i++) for (int k = -2; k <= 2; k++)
        {
            int n = v.Count; t.AddRange(new[] { n, n + 2, n + 1, n, n + 3, n + 2 }); foreach (var (x, z) in new[] { (1, 1), (-1, 1), (-1, -1), (1, -1) }) { v.Add(new(32 * i + 16 * x, 0, 32 * k + 16 * z)); u.Add(new(i % 2 == 0 == x > 0 ? 0 : 1, k % 2 == 0 == z > 0 ? 0 : 1)); }
        }
        ms.Clear(); ms.SetVertices(v); ms.SetUVs(0, u); ms.SetTriangles(t, 0); ms.RecalculateNormals(); ms.RecalculateTangents(); ms.RecalculateBounds();
    }
    static void Peupler() { var pf = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Effets/Ecorce.prefab"); var g = new GameObject("Ecorces"); for (int i = 0; i < 4; i++) ((GameObject)PrefabUtility.InstantiatePrefab(pf)).transform.SetParent(g.transform); }
    [MenuItem("Orc/4 Scene")] public static void Scene()
    {
        Lire(); var sc = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); T A<T>(string p) where T : UnityEngine.Object => AssetDatabase.LoadAssetAtPath<T>(R + p); var D = A<Donnees>("Effets/Combo.asset"); var boite = D;
        RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = new Color(.0012f, .0015f, .0028f).gamma; RenderSettings.skybox = Mat("Ciel"); RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom; RenderSettings.reflectionIntensity = 0; RenderSettings.fog = false;
        // floor
        Mesh ms = AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Combo.asset").OfType<Mesh>().FirstOrDefault(m => m.name == "Sol"); if (!ms) { ms = new Mesh { name = "Sol" }; AssetDatabase.AddObjectToAsset(ms, boite); }
        Dalles(ms); var racine = new GameObject("Arene"); var decor = new List<Renderer>();
        var s0 = new GameObject("Sol"); s0.transform.SetParent(racine.transform); s0.AddComponent<MeshFilter>().sharedMesh = ms; var sr = s0.AddComponent<MeshRenderer>(); sr.sharedMaterial = Mat("Sol"); sr.shadowCastingMode = ShadowCastingMode.Off; decor.Add(sr);
        // wisps and dust in the moonlight. The mist itself is a render pass: see Rendu
        ParticleSystem Grains(string nom, Transform parent, float taux, float vieMin, float vieMax, float tMin, float tMax, Color c, float vit, float bruit, ParticleSystemShapeType forme, Vector3 taille, AnimationCurve courbe)
        {
            var x = new GameObject(nom); x.transform.SetParent(parent, false); var ps = x.AddComponent<ParticleSystem>(); var m = ps.main; m.simulationSpace = ParticleSystemSimulationSpace.World; m.startLifetime = new(vieMin, vieMax); m.startSize = new(tMin, tMax); m.startSpeed = vit; m.startColor = c; m.maxParticles = 1200; m.prewarm = true; m.gravityModifier = 0;
            var e = ps.emission; e.rateOverTime = taux; var f = ps.shape; f.shapeType = forme; f.scale = taille; f.radius = .05f; var n = ps.noise; n.enabled = true; n.strength = bruit; n.frequency = .45f; n.scrollSpeed = .25f; var z = ps.sizeOverLifetime; z.enabled = true; z.size = new(1, courbe);
            var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .18f), new GradientAlphaKey(.8f, .6f), new GradientAlphaKey(0, 1) }); var k = ps.colorOverLifetime; k.enabled = true; k.color = g;
            var r = x.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Mat("Lueur"); r.minParticleSize = .0011f; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.sortingOrder = -5; return ps;
        }
        var plat = AnimationCurve.Constant(0, 1, 1); var fg = new GameObject("Follets"); fg.transform.SetParent(racine.transform); var fo = fg.AddComponent<Follets>(); fo.lampes = Enumerable.Range(0, 6).Select(i =>
        {
            var x = new GameObject("Follet_" + i); x.transform.SetParent(fg.transform); var L = x.AddComponent<Light>(); L.type = LightType.Point; L.range = 8; L.color = fo.couleur; L.shadows = LightShadows.None;
            Grains("Coeur", x.transform, 26, .5f, 1.1f, .26f, .46f, new Color(.35f, 1, .9f, .6f), .05f, .12f, ParticleSystemShapeType.Sphere, Vector3.one, AnimationCurve.EaseInOut(0, 1, 1, .1f)); Grains("Etincelles", x.transform, 9, 1.4f, 3.2f, .025f, .06f, new Color(.45f, 1, .9f, 1), .25f, .55f, ParticleSystemShapeType.Sphere, Vector3.one, plat); return L;
        }).ToArray();
        var poussieres = Grains("Poussieres", racine.transform, 130, 6, 12, .014f, .04f, new Color(.62f, .78f, 1, .55f), .06f, .22f, ParticleSystemShapeType.Box, new Vector3(26, 4.5f, 26), plat);
        poussieres.transform.position = Vector3.up * 2.3f;
        foreach (var o in j.objets.Where(o => o.coup == "Decor" && o.genre == "maille"))
        {
            var m = AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Combo.asset").OfType<Mesh>().FirstOrDefault(x => x.name == o.nom) ?? Maille(o, boite); var x = new GameObject(o.nom); x.transform.SetParent(racine.transform); var p = V3(C(o.canaux, "pos").d); x.transform.position = new(p.x * 1.4f, p.y, p.z * 1.4f); var q = C(o.canaux, "rot").d; x.transform.rotation = new(q[0], q[1], q[2], q[3]); x.transform.localScale = V3(C(o.canaux, "ech").d);
            x.AddComponent<MeshFilter>().sharedMesh = m; var r = x.AddComponent<MeshRenderer>(); r.sharedMaterial = Mat("MAT_Rocher"); decor.Add(r); var c = x.AddComponent<MeshCollider>(); c.sharedMesh = m; c.convex = true;
        }
        ((GameObject)PrefabUtility.InstantiatePrefab(A<GameObject>("Effets/FX_Decor.prefab"))).transform.SetParent(racine.transform);
        // lights: a Blender sun of strength E gives E / pi here
        var studio = new List<Light>(); foreach (var s in j.studio) { var x = new GameObject(s.nom); x.transform.SetParent(racine.transform); x.transform.rotation = Quaternion.LookRotation(V3(s.dir)); var L = x.AddComponent<Light>(); L.type = LightType.Directional; L.color = Coul(s.couleur).gamma; L.intensity = s.energie[0] / Mathf.PI; L.shadows = s.nom == "LGT_Key" ? LightShadows.Soft : LightShadows.None; L.shadowStrength = 1; studio.Add(L); if (s.nom == "LGT_Key") RenderSettings.sun = L; }
        // camera and post
        var cg = new GameObject("Camera") { tag = "MainCamera" }; var cam = cg.AddComponent<Camera>(); cg.AddComponent<AudioListener>(); cam.clearFlags = CameraClearFlags.Skybox; cam.backgroundColor = new Color(.0012f, .0015f, .0028f).gamma; cam.fieldOfView = 2 * Mathf.Atan(j.camera.capteur / 2 / j.camera.focale * 9 / 16) * Mathf.Rad2Deg; cam.nearClipPlane = .3f; cam.farClipPlane = 60; cam.allowHDR = true; cam.allowMSAA = true; var u = cam.GetUniversalAdditionalCameraData(); u.renderPostProcessing = true;
        var pr = Sauver(ScriptableObject.CreateInstance<VolumeProfile>(), R + "Effets/Post.asset"); Etalonner(pr); var vg = new GameObject("Post"); vg.transform.SetParent(racine.transform); var vo = vg.AddComponent<Volume>(); vo.isGlobal = true; vo.priority = 10; vo.sharedProfile = pr;
        // orc
        var og = new GameObject("Orc") { tag = "Player" }; var ch = og.AddComponent<CharacterController>(); ch.radius = .38f; ch.height = 2.1f; ch.center = Vector3.up * 1.07f; ch.skinWidth = .02f; ch.stepOffset = .05f; var or = og.AddComponent<Orc>(); var fbx = (GameObject)PrefabUtility.InstantiatePrefab(A<GameObject>("Modele/Orc.fbx")); fbx.transform.SetParent(og.transform, false); var an = fbx.GetComponent<Animator>(); if (!an) an = fbx.AddComponent<Animator>(); an.applyRootMotion = false; an.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        foreach (var r in fbx.GetComponentsInChildren<SkinnedMeshRenderer>()) { r.updateWhenOffscreen = true; r.reflectionProbeUsage = ReflectionProbeUsage.Off; if (r.name.StartsWith("FX_Lame_Aura")) { r.sharedMaterials = new[] { Mat("MAT_FX_Aura"), Mat("MAT_FX_Plat") }; r.shadowCastingMode = ShadowCastingMode.Off; r.sortingOrder = 0; or.aura = r; } else r.sharedMaterial = Mat(r.name.Split('.')[0]); }
        var clips = AssetDatabase.LoadAllAssetsAtPath(R + "Modele/Orc.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToDictionary(c => c.name); or.repos = clips["Repos"]; or.marche = clips["Marche"]; or.course = clips["Course"]; or.combo = clips["Combo"]; or.animator = an; or.donnees = D;
        AudioClip Son(string nom) => A<AudioClip>($"Sons/{nom}.wav") ?? throw new FileNotFoundException($"Son manquant : {nom}.wav");
        or.sons = new Sons
        {
            ambiance = Son("15-Bois-mort"), marche = Son("02-Pas-Marche"), course = Son("03-Pas-Course"), frottement = Son("04-Lame-Frottement"),
            lames = new[] { Son("16-Acier-Taille"), Son("17-Acier-Revers"), Son("18-Acier-Descente") },
            bois = Son("08-Impact-Bois"), dalles = Son("11-Impact-Dalles"), guerrier = Son("09-Voix-A-Guerrier"), ogre = Son("10-Voix-B-Ogre")
        };
        Effet E(string n) => A<GameObject>($"Effets/FX_{n}.prefab").GetComponent<Effet>(); or.elans = new[] { E("C1"), E("C2"), E("C3") }; or.contacts = new[] { E("C1c"), E("C2c") }; var lg = new GameObject("Lumiere_Lame"); lg.transform.SetParent(og.transform, false); var ll = lg.AddComponent<Light>(); ll.type = LightType.Point; ll.range = 8; ll.color = Coul(j.lumieres.First(l => l.coup == "Lame").couleur).gamma; ll.enabled = false; or.lumiereLame = ll;
        Trainer(racine.transform, fbx, Grains);
        Peupler();
        var ar = racine.AddComponent<Arene>(); ar.cam = cam; ar.donnees = D; ar.cible = og.transform; ar.studio = studio.ToArray(); ar.decor = decor.ToArray(); ar.recul = (V3(j.camera.pos) - V3(j.camera.vise)).normalized; cg.transform.rotation = Quaternion.Euler(ar.inclinaison, 0, 0); cg.transform.position = Vector3.up * 1.75f - cg.transform.forward * ar.distance;
        ar.poussieres = poussieres;
        Rendu(); EditorSceneManager.SaveScene(sc, SCENE); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(SCENE, true) }; AssetDatabase.SaveAssets();
    }
    delegate ParticleSystem Semer(string nom, Transform parent, float taux, float vieMin, float vieMax, float tMin, float tMax, Color c, float vit, float bruit, ParticleSystemShapeType forme, Vector3 taille, AnimationCurve courbe);
    /// Effects of the blade dragged on the floor: see Traine.
    static void Trainer(Transform racine, GameObject fbx, Semer Grains)
    {
        var rs = fbx.GetComponentsInChildren<SkinnedMeshRenderer>().First(r => r.name.StartsWith("Orc_Sabre")); int k = Array.FindIndex(rs.bones, b => b.name == "R_hand"); var main = rs.bones[k]; var bp = rs.sharedMesh.bindposes[k]; var g = new GameObject("Traine"); g.transform.SetParent(racine); var t = g.AddComponent<Traine>(); t.main = main;
        t.bords = rs.sharedMesh.vertices.Select(v => bp.MultiplyPoint3x4(v)).Where(v => main.TransformVector(v).magnitude > .75f).Where((_, i) => i % 8 == 0).ToArray(); Debug.Log($"Traine : {t.bords.Length} points de lame, le plus loin a {t.bords.Max(v => main.TransformVector(v).magnitude):0.00} m");
        static Gradient Deg(params (float t, Color c)[] l) { var d = new Gradient(); d.SetKeys(l.Select(x => new GradientColorKey(x.c, x.t)).ToArray(), l.Select(x => new GradientAlphaKey(x.c.a, x.t)).ToArray()); return d; }
        var sg = new GameObject("Sillon"); sg.transform.SetParent(racine); t.sillon = sg.AddComponent<MeshFilter>(); var s = sg.AddComponent<MeshRenderer>(); s.sharedMaterial = Mat("Traine"); s.shadowCastingMode = ShadowCastingMode.Off; s.receiveShadows = false; s.sortingOrder = -8;
        var plat = AnimationCurve.Constant(0, 1, 1); var fin = AnimationCurve.Linear(0, 1, 1, .25f); void Rebond(ParticleSystem p, float b, float a) { var c = p.collision; c.enabled = true; c.type = ParticleSystemCollisionType.Planes; c.AddPlane(racine); c.bounce = b; c.dampen = a; c.radiusScale = .3f; }
        ParticleSystemRenderer Vue(ParticleSystem p, string m, int ordre) { var q = p.main; q.prewarm = false; q.maxParticles = 1500; var r = p.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Mat(m); r.sortingOrder = ordre; return r; }
        t.coeur = Grains("Coeur", g.transform, 0, .06f, .13f, .28f, .75f, new Color(1, .50f, .16f, .30f), 0, 0, ParticleSystemShapeType.Sphere, Vector3.one, fin); Vue(t.coeur, "Braise", 6);
        var e = t.etincelles = Grains("Etincelles", g.transform, 0, .22f, .85f, .016f, .042f, Color.white, 1, .35f, ParticleSystemShapeType.Cone, Vector3.one, fin); var re = Vue(e, "Braise", 7); re.renderMode = ParticleSystemRenderMode.Stretch; re.velocityScale = .055f; re.lengthScale = 1.6f; var m = e.main; m.startSpeed = new(1.4f, 6.8f); m.gravityModifier = 1.15f; var f = e.shape; f.angle = 36; f.radius = .07f; var ke = e.colorOverLifetime; ke.color = Deg((0, new Color(1, .88f, .62f, 1)), (.3f, new Color(1, .55f, .18f, 1)), (.75f, new Color(1, .22f, .05f, .9f)), (1, new Color(.6f, .06f, .02f, 0))); Rebond(e, .45f, .35f);
        var c = t.gravier = Grains("Gravier", g.transform, 0, .5f, 1.1f, .018f, .06f, Color.white, 1, 0, ParticleSystemShapeType.Hemisphere, Vector3.one, plat); var rc = Vue(c, "Gravier", 0); rc.renderMode = ParticleSystemRenderMode.Mesh; rc.shadowCastingMode = ShadowCastingMode.On; rc.receiveShadows = true; rc.minParticleSize = 0; var pi = j.formes.First(x => x.nom == "FX_Forme_Pierre"); var mp = new Mesh { name = "Gravier" }; mp.vertices = VV(pi.sommets); mp.normals = VV(pi.normales); mp.triangles = pi.tris.Reverse().ToArray(); rc.mesh = Sauver(mp, R + "Effets/Gravier.asset");
        m = c.main; m.startSpeed = new(1.2f, 3.6f); m.gravityModifier = 1.5f; m.startRotation3D = true; m.startRotationX = m.startRotationY = m.startRotationZ = new(0, 6.28f); var ro = c.rotationOverLifetime; ro.enabled = true; ro.z = new(-9, 9); var kc = c.colorOverLifetime; kc.enabled = false; c.transform.localRotation = Quaternion.identity; Rebond(c, .35f, .4f);
        var d = t.poudre = Grains("Poudre", g.transform, 0, .9f, 2.2f, .34f, .80f, new Color(.46f, .50f, .58f, .27f), .7f, .25f, ParticleSystemShapeType.Hemisphere, Vector3.one, AnimationCurve.EaseInOut(0, .5f, 1, 2.6f)); Vue(d, "Traine_Poudre", 3); m = d.main; m.startRotation = new(0, 6.28f); m.gravityModifier = -.02f; var fr = d.limitVelocityOverLifetime; fr.enabled = true; fr.drag = 1.6f; fr.limit = 99;
        var x = new GameObject("Lampe"); x.transform.SetParent(g.transform, false); x.transform.localPosition = Vector3.forward * .28f; var L = t.lampe = x.AddComponent<Light>(); L.type = LightType.Point; L.range = 4.5f; L.color = new Color(1, .48f, .19f); L.shadows = LightShadows.None; L.enabled = false;
    }
    /// Bloom, and the grading of the night: deep cold shadows, corners a little darker.
    static void Etalonner(VolumeProfile pr)
    {
        T Avec<T>() where T : VolumeComponent { if (pr.TryGet(out T c)) return c; c = pr.Add<T>(); AssetDatabase.AddObjectToAsset(c, pr); return c; }
        var bl = Avec<Bloom>(); bl.SetAllOverridesTo(true); bl.threshold.value = .95f; bl.intensity.value = .55f; bl.scatter.value = .62f; bl.clamp.value = 6; bl.highQualityFiltering.value = true; var tm = Avec<Tonemapping>(); tm.SetAllOverridesTo(true); tm.mode.value = TonemappingMode.None;
        var co = Avec<ColorAdjustments>(); co.postExposure.Override(.45f); co.contrast.Override(26); co.saturation.Override(0); var om = Avec<ShadowsMidtonesHighlights>(); om.shadows.Override(new(.90f, .98f, 1.08f, 0)); om.highlights.Override(new(1.03f, 1, .96f, 0));
        var vi = Avec<Vignette>(); vi.color.Override(new Color(.004f, .006f, .012f)); vi.intensity.Override(.30f); vi.smoothness.Override(.55f); foreach (var c in pr.components) EditorUtility.SetDirty(c); EditorUtility.SetDirty(pr);
    }
    /// Brings the look of the arena up to date without touching the scene: floor, what lies on it, grading.
    [MenuItem("Orc/5 Ambiance")] public static void Ambiance()
    {
        var so = Shader.Find("Orc/Solide"); var ec = Mat("MAT_Ecorce"); var bruit = ec.GetTexture("_Bruit"); Material Neuf(string n) { var m = Mat(n); if (m) return m; m = new Material(so) { name = n }; AssetDatabase.CreateAsset(m, R + $"Materiaux/{n}.mat"); return mats[n] = m; }
        var sol = Mat("MAT_Sol"); var (c, s, b) = (sol.GetTexture("_BaseMap"), sol.GetTexture("_SpecGlossMap"), sol.GetTexture("_BumpMap")); sol.shader = Shader.Find("Orc/Sol"); sol.shaderKeywords = new string[0]; sol.renderQueue = -1; sol.SetTexture("_Bruit", bruit); sol.SetTexture("_BaseMap", c); sol.SetTexture("_SpecGlossMap", s); sol.SetTexture("_BumpMap", b);
        var ra = Neuf("MAT_Racine"); ra.shaderKeywords = new[] { "_S_BOIS" }; ra.SetTexture("_Bruit", bruit); ra.SetVector("_C1", Hex("241B13")); ra.SetVector("_C2", Hex("75614B")); ra.SetVector("_Etire", new(9, 9, 9)); var os = Neuf("MAT_Os"); os.CopyPropertiesFromMaterial(ec); os.SetFloat("_Coeur", 0);
        Entier(ra); Entier(os); var D = AssetDatabase.LoadAssetAtPath<Donnees>(R + "Effets/Combo.asset"); Joncher(D); EditorUtility.SetDirty(D); Etalonner(AssetDatabase.LoadAssetAtPath<VolumeProfile>(R + "Effets/Post.asset")); foreach (var m in new[] { sol, ra, os }) EditorUtility.SetDirty(m); AssetDatabase.SaveAssets();
    }
    static void Rendu()
    {
        var rp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset"); rp.msaaSampleCount = 4; rp.shadowDistance = 24; rp.shadowCascadeCount = 1; rp.mainLightShadowmapResolution = 4096; EditorUtility.SetDirty(rp);
        var rd = AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Settings/PC_Renderer.asset"); foreach (var f in rd.rendererFeatures) if (f && f.name == "ScreenSpaceAmbientOcclusion") { f.SetActive(false); EditorUtility.SetDirty(f); }
        T Ajouter<T>(string nom) where T : ScriptableRendererFeature
        {
            var f = rd.rendererFeatures.OfType<T>().FirstOrDefault(); if (f) return f; f = ScriptableObject.CreateInstance<T>(); f.name = nom; AssetDatabase.AddObjectToAsset(f, rd); AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out _, out long id);
            var so = new SerializedObject(rd); var l = so.FindProperty("m_RendererFeatures"); l.arraySize++; l.GetArrayElementAtIndex(l.arraySize - 1).objectReferenceValue = f; var mp = so.FindProperty("m_RendererFeatureMap"); mp.arraySize++; mp.GetArrayElementAtIndex(mp.arraySize - 1).longValue = id; so.ApplyModifiedProperties(); return f;
        }
        var choc = Ajouter<ChocEcran>("Choc"); choc.matiere = Mat("Choc"); EditorUtility.SetDirty(choc);
        var brume = Ajouter<BrumeVolume>("Brume"); brume.matiere = Mat("Brume"); EditorUtility.SetDirty(brume); Ajouter<ProfondeurHorde>("Profondeur");
        EditorUtility.SetDirty(rd);
    }
}
