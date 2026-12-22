using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// Rebuilds materials, effect prefabs, dummy, orc and scene from the files exported by orc_blademaster_opus_unity/scripts (Blender side). Menu: Orc.
public static class Construire
{
    const string R = "Assets/Orc/", SCENE = R + "Arene.unity";
    [Serializable] class JProp { public string n; public float v; }
    [Serializable] class JObjet { public string nom, coup, mat, forme, genre; public float v0, v1, avance, prof; public JProp[] props; public Canal[] canaux; public float[] points, sommets, normales, uv, tv; public int[] tris; public int nb; }
    [Serializable] class JLum { public string nom, coup; public float[] couleur; public float rayon; public Canal[] canaux; }
    [Serializable] class JStudio { public string nom; public float[] dir, couleur, energie; }
    [Serializable] class JAura { public string nom, mat; public Canal[] canaux; }
    [Serializable] class JContact { public float v; public float[] p, d, n, pied; }
    [Serializable] class JMann { public float[] sommets, normales; public int[] tris, mats; }
    [Serializable] class JForme { public string nom; public float[] sommets, normales, uv; public int[] tris; }
    [Serializable] class JCam { public float[] pos, vise; public float focale, capteur; }
    [Serializable] class J { public JObjet[] objets; public JLum[] lumieres; public JStudio[] studio; public JAura[] aura; public Canal[] globaux; public float[] racine, lame, impact; public Coup[] coups; public JContact[] contacts; public JCam camera; public JMann mannequin; public JForme[] formes; }
    static J j; static Texture3D bruit; static readonly Dictionary<string, Material> mats = new();
    static Vector3 V3(float[] a, int i = 0) => new(a[i * 3], a[i * 3 + 1], a[i * 3 + 2]);
    static Vector3[] VV(float[] a) { var r = new Vector3[a.Length / 3]; for (int i = 0; i < r.Length; i++) r[i] = V3(a, i); return r; }
    static Canal C(Canal[] l, string n) => l?.FirstOrDefault(c => c.n == n) ?? new Canal { n = n, l = 1, d = new float[0] };
    static Color Coul(float[] a) => new(a[0], a[1], a[2]);
    static T Sauver<T>(T o, string chemin) where T : UnityEngine.Object { AssetDatabase.DeleteAsset(chemin); AssetDatabase.CreateAsset(o, chemin); return o; }

    [MenuItem("Orc/Tout reconstruire")] public static void Tout() { Importer(); Matieres(); Prefabs(); Scene(); }
    /// Runs steps and writes the result to a new file, so that a remote caller can time out without losing it.
    public static void Lancer(string etapes, string rapport)
    {
        string r = ""; try { foreach (var e in etapes.Split(',')) { var t = DateTime.Now; typeof(Construire).GetMethod(e, System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public).Invoke(null, null); r += $"{e} ok {(DateTime.Now - t).TotalSeconds:0.0}s\n"; } r += "FINI"; } catch (Exception x) { r += "ERREUR " + (x.InnerException ?? x); }
        File.WriteAllText(rapport, r);
    }

    // ------------------------------------------------------------------ textures and model
    [MenuItem("Orc/1 Importer")] public static void Importer()
    {
        AssetDatabase.Refresh(); Fusion("T_Sol_Rugosite", "T_Sol_Spec", true); foreach (var g in new[] { "Corps", "Tenue", "Sabre" }) Fusion($"T_Orc_{g}_Masque", $"T_Orc_{g}_Metal", false); AssetDatabase.Refresh();
        foreach (var f in Directory.GetFiles(R + "Textures", "*.png"))
        {
            var t = (TextureImporter)AssetImporter.GetAtPath(f); bool n = f.Contains("Normale"), coul = f.Contains("Couleur"); t.textureType = n ? TextureImporterType.NormalMap : TextureImporterType.Default; t.sRGBTexture = coul; t.maxTextureSize = 8192; t.mipmapEnabled = true; t.anisoLevel = 8; t.wrapMode = TextureWrapMode.Clamp;
            t.textureCompression = f.Contains("Orc") ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Compressed; t.alphaSource = TextureImporterAlphaSource.FromInput; t.SaveAndReimport();
        }
        var m = (ModelImporter)AssetImporter.GetAtPath(R + "Modele/Orc.fbx"); m.materialImportMode = ModelImporterMaterialImportMode.None; m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.None; m.meshCompression = ModelImporterMeshCompression.Off;
        m.indexFormat = ModelImporterIndexFormat.Auto; m.animationCompression = ModelImporterAnimationCompression.Off; m.importCameras = m.importLights = false; m.importBlendShapes = false; m.isReadable = false; m.optimizeGameObjects = false; m.resampleCurves = false; m.maxBonesPerVertex = 4; m.skinWeights = ModelImporterSkinWeights.Standard;
        var cl = m.defaultClipAnimations; foreach (var c in cl) { c.name = c.takeName.Split('|').Last(); c.loopTime = c.name != "Combo"; c.wrapMode = WrapMode.Default; } m.clipAnimations = cl; m.SaveAndReimport();
    }
    /// URP reads smoothness in alpha. Blender baked (metal, smoothness, specular) or the roughness of the floor.
    static void Fusion(string src, string dst, bool sol)
    {
        if (!File.Exists(R + $"Textures/{src}.png")) return;
        var a = new Texture2D(2, 2, TextureFormat.RGBA32, false, true); a.LoadImage(File.ReadAllBytes(R + $"Textures/{src}.png")); int w = a.width, k = sol ? 2 : 1, n = w / k; var p = a.GetPixels32(); var q = new Color32[n * n];
        for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
        {
            var c = p[y * k * w + x * k];
            if (sol) { float d = new Vector2(x - n / 2, y - n / 2).magnitude / n * 32, f = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(8, 15, d)); byte s = (byte)Mathf.RoundToInt(10.2f * f); q[y * n + x] = new Color32(s, s, s, (byte)(255 - c.r)); }
            else q[y * n + x] = new Color32(c.r, c.r, c.r, c.g);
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
        var t3 = new Texture3D(N, N, N, TextureFormat.RGBAHalf, true) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, name = "Bruit" }; t3.SetPixels(px); t3.Apply(true, false); return t3;
    }
    static Vector4 Hex(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c.linear; }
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
        S("MAT_Paille", "7A5522", "E0BC72", 0, new(22, 22, 2.4f), true, false); S("MAT_Paille_Brins", "7A5522", "E0BC72", 0, new(22, 22, 2.4f), true, true); S("MAT_Bois", "3A2516", "7A5636", 0, new(14, 14, 1.6f), true, false); S("MAT_FX_Coupe", "3E2712", "8A6232", 0, new(9, 9, 9), true, false, true);
        var lit = Shader.Find("Universal Render Pipeline/Lit"); Texture2D T(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{n}.png");
        foreach (var g in new[] { "Corps", "Tenue", "Sabre" }) { var m = M("MAT_Orc_" + g, so, "_S_ORC"); m.SetTexture("_Couleur", T($"T_Orc_{g}_Couleur")); m.SetTexture("_Metal", T($"T_Orc_{g}_Metal")); }
        var sol = new Material(lit); sol.SetFloat("_WorkflowMode", 0); sol.EnableKeyword("_SPECULAR_SETUP"); sol.SetTexture("_BaseMap", T("T_Sol_Couleur")); sol.SetTexture("_SpecGlossMap", T("T_Sol_Spec")); sol.EnableKeyword("_METALLICSPECGLOSSMAP"); sol.SetFloat("_Smoothness", 1); sol.SetTexture("_BumpMap", T("T_Sol_Normale")); sol.EnableKeyword("_NORMALMAP"); mats["Sol"] = Sauver(sol, R + "Materiaux/MAT_Sol.mat");
        M("MAT_Ciel", Shader.Find("Orc/Ciel")); M("MAT_Brume", Shader.Find("Orc/Brume"));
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
            var v = VV(o.sommets); m.vertices = v; m.normals = VV(o.normales); var a = new Vector4[v.Length]; for (int i = 0; i < v.Length; i++) if (o.uv.Length > 0) a[i] = new(o.uv[i * 2], o.uv[i * 2 + 1], 0, 0); m.SetUVs(0, a); if (o.tv.Length > 0) m.SetUVs(1, o.tv.Select(x => new Vector4(x, 0, 0, 0)).ToArray()); m.triangles = o.tris;
        }
        if (!o.mat.StartsWith("MAT_Rocher") || o.coup != "Decor") m.bounds = new Bounds(Vector3.zero, Vector3.one * 24); AssetDatabase.AddObjectToAsset(m, boite); return m;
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
            var x = new GameObject(l.nom); x.transform.SetParent(g.transform, false); var L = x.AddComponent<Light>(); L.type = LightType.Point; L.color = Coul(l.couleur).gamma; L.range = coup == "C3" ? 14 : 8; L.intensity = 0; L.shadows = LightShadows.None; L.enabled = false;
            P.Add(new() { lumiere = L, v0 = -999, v1 = 9999, pos = C(l.canaux, "pos"), rot = vide, ech = vide, lueur = vide, valeurs = new[] { C(l.canaux, "energie") } });
        }
        e.pistes = P.ToArray(); e.fin = coup switch { "C3" => 165, "Decor" => 1e9f, _ => 80 }; e.enBoucle = coup == "Decor"; if (coup == "C3") { e.fondu0 = 122; e.fondu1 = 160; }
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
        // dummy
        var mm = new Mesh { name = "Mannequin" }; var v = VV(j.mannequin.sommets); mm.vertices = v; mm.normals = VV(j.mannequin.normales); mm.subMeshCount = 3; for (int s = 0; s < 3; s++) mm.SetTriangles(Enumerable.Range(0, j.mannequin.mats.Length).Where(i => j.mannequin.mats[i] == s).SelectMany(i => new[] { j.mannequin.tris[i * 3], j.mannequin.tris[i * 3 + 1], j.mannequin.tris[i * 3 + 2] }).ToArray(), s); mm.RecalculateBounds(); AssetDatabase.AddObjectToAsset(mm, boite);
        var g = new GameObject("Mannequin"); var cc = g.AddComponent<CapsuleCollider>(); cc.radius = .24f; cc.height = 1.8f; cc.center = Vector3.up * .9f; var M = g.AddComponent<Mannequin>(); M.entier = mm; M.matieres = new[] { Mat("MAT_Paille"), Mat("MAT_Bois"), Mat("MAT_FX_Coupe") }; PrefabUtility.SaveAsPrefabAsset(g, R + "Effets/Mannequin.prefab"); UnityEngine.Object.DestroyImmediate(g);
        EditorUtility.SetDirty(D); AssetDatabase.SaveAssets();
    }

    // ------------------------------------------------------------------ scene
    [MenuItem("Orc/4 Scene")] public static void Scene()
    {
        Lire(); var sc = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); T A<T>(string p) where T : UnityEngine.Object => AssetDatabase.LoadAssetAtPath<T>(R + p); var D = A<Donnees>("Effets/Combo.asset"); var boite = D;
        RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = new Color(.0012f, .0015f, .0028f).gamma; RenderSettings.skybox = Mat("Ciel"); RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom; RenderSettings.reflectionIntensity = 0; RenderSettings.fog = false;
        // floor
        Mesh ms = AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Combo.asset").OfType<Mesh>().FirstOrDefault(m => m.name == "Sol"); if (!ms) { ms = new Mesh { name = "Sol" }; AssetDatabase.AddObjectToAsset(ms, boite); }
        ms.Clear(); ms.vertices = new Vector3[] { new(16, 0, 16), new(-16, 0, 16), new(-16, 0, -16), new(16, 0, -16) }; ms.uv = new Vector2[] { new(0, 0), new(1, 0), new(1, 1), new(0, 1) }; ms.triangles = new[] { 0, 2, 1, 0, 3, 2 }; ms.RecalculateNormals(); ms.RecalculateTangents(); ms.RecalculateBounds(); var racine = new GameObject("Arene"); var decor = new List<Renderer>();
        var s0 = new GameObject("Sol"); s0.transform.SetParent(racine.transform); s0.AddComponent<MeshFilter>().sharedMesh = ms; var sr = s0.AddComponent<MeshRenderer>(); sr.sharedMaterial = Mat("Sol"); sr.shadowCastingMode = ShadowCastingMode.Off; decor.Add(sr);
        // mist: horizontal sheets, drawn from the floor up, before every effect
        const int NB = 5; var mb = AssetDatabase.LoadAllAssetsAtPath(R + "Effets/Combo.asset").OfType<Mesh>().FirstOrDefault(m => m.name == "Brume"); if (!mb) { mb = new Mesh { name = "Brume" }; AssetDatabase.AddObjectToAsset(mb, boite); }
        var cotes = new Vector2[] { new(-60, -60), new(-60, 60), new(60, 60), new(60, -60) }; mb.Clear(); mb.vertices = Enumerable.Range(0, NB * 4).Select(i => new Vector3(cotes[i % 4].x, i < 4 ? .02f : .15f + .27f * (i / 4), cotes[i % 4].y)).ToArray(); mb.uv = Enumerable.Range(0, NB * 4).Select(i => new Vector2(i / 4 / (float)NB, 0)).ToArray(); mb.triangles = Enumerable.Range(0, NB).SelectMany(i => new[] { 0, 1, 2, 0, 2, 3 }.Select(k => i * 4 + k)).ToArray(); mb.RecalculateBounds();
        var b0 = new GameObject("Brume"); b0.transform.SetParent(racine.transform); b0.AddComponent<MeshFilter>().sharedMesh = mb; var br = b0.AddComponent<MeshRenderer>(); br.sharedMaterial = Mat("Brume"); br.shadowCastingMode = ShadowCastingMode.Off; br.receiveShadows = false; br.sortingOrder = -10; decor.Add(br);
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
        var pr = Sauver(ScriptableObject.CreateInstance<VolumeProfile>(), R + "Effets/Post.asset"); var bl = pr.Add<Bloom>(true); bl.threshold.value = .95f; bl.intensity.value = .55f; bl.scatter.value = .62f; bl.clamp.value = 6; bl.highQualityFiltering.value = true; var tm = pr.Add<Tonemapping>(true); tm.mode.value = TonemappingMode.None; foreach (var c in pr.components) AssetDatabase.AddObjectToAsset(c, pr); EditorUtility.SetDirty(pr); var vg = new GameObject("Post"); vg.transform.SetParent(racine.transform); var vo = vg.AddComponent<Volume>(); vo.isGlobal = true; vo.priority = 10; vo.sharedProfile = pr;
        // orc
        var og = new GameObject("Orc") { tag = "Player" }; var ch = og.AddComponent<CharacterController>(); ch.radius = .38f; ch.height = 2.1f; ch.center = Vector3.up * 1.07f; ch.skinWidth = .02f; ch.stepOffset = .05f; var or = og.AddComponent<Orc>(); var fbx = (GameObject)PrefabUtility.InstantiatePrefab(A<GameObject>("Modele/Orc.fbx")); fbx.transform.SetParent(og.transform, false); var an = fbx.GetComponent<Animator>(); if (!an) an = fbx.AddComponent<Animator>(); an.applyRootMotion = false; an.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        foreach (var r in fbx.GetComponentsInChildren<SkinnedMeshRenderer>()) { r.updateWhenOffscreen = true; r.reflectionProbeUsage = ReflectionProbeUsage.Off; if (r.name.StartsWith("FX_Lame_Aura")) { r.sharedMaterials = new[] { Mat("MAT_FX_Aura"), Mat("MAT_FX_Plat") }; r.shadowCastingMode = ShadowCastingMode.Off; r.sortingOrder = 0; or.aura = r; } else r.sharedMaterial = Mat(r.name.Split('.')[0]); }
        var clips = AssetDatabase.LoadAllAssetsAtPath(R + "Modele/Orc.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToDictionary(c => c.name); or.repos = clips["Repos"]; or.marche = clips["Marche"]; or.course = clips["Course"]; or.combo = clips["Combo"]; or.animator = an; or.donnees = D;
        Effet E(string n) => A<GameObject>($"Effets/FX_{n}.prefab").GetComponent<Effet>(); or.elans = new[] { E("C1"), E("C2"), E("C3") }; or.contacts = new[] { E("C1c"), E("C2c") }; var lg = new GameObject("Lumiere_Lame"); lg.transform.SetParent(og.transform, false); var ll = lg.AddComponent<Light>(); ll.type = LightType.Point; ll.range = 8; ll.color = Coul(j.lumieres.First(l => l.coup == "Lame").couleur).gamma; ll.enabled = false; or.lumiereLame = ll;
        // dummies: the three of the video, then a few more around the arena
        var pfM = A<GameObject>("Effets/Mannequin.prefab"); var mg = new GameObject("Mannequins"); foreach (var p in j.contacts.Select(c => V3(c.pied)).Concat(new Vector3[] { new(5.2f, 0, 1.2f), new(5.9f, 0, -.3f), new(-5.4f, 0, -1.6f), new(-6.2f, 0, -.2f), new(1.6f, 0, -6.2f) })) { var x = (GameObject)PrefabUtility.InstantiatePrefab(pfM); x.transform.SetParent(mg.transform); x.transform.position = p; }
        var ar = racine.AddComponent<Arene>(); ar.cam = cam; ar.donnees = D; ar.cible = og.transform; ar.studio = studio.ToArray(); ar.decor = decor.ToArray(); ar.recul = (V3(j.camera.pos) - V3(j.camera.vise)).normalized; cg.transform.rotation = Quaternion.Euler(ar.inclinaison, 0, 0); cg.transform.position = Vector3.up * 1.75f - cg.transform.forward * ar.distance;
        Rendu(); EditorSceneManager.SaveScene(sc, SCENE); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(SCENE, true) }; AssetDatabase.SaveAssets();
    }
    static void Rendu()
    {
        var rp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset"); rp.msaaSampleCount = 4; rp.shadowDistance = 24; rp.shadowCascadeCount = 1; rp.mainLightShadowmapResolution = 4096; EditorUtility.SetDirty(rp);
        var rd = AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Settings/PC_Renderer.asset"); foreach (var f in rd.rendererFeatures) if (f && f.name == "ScreenSpaceAmbientOcclusion") { f.SetActive(false); EditorUtility.SetDirty(f); }
        if (!rd.rendererFeatures.Any(f => f is FullScreenPassRendererFeature))
        {
            var f = ScriptableObject.CreateInstance<FullScreenPassRendererFeature>(); f.name = "Choc"; f.passMaterial = Mat("Choc"); f.injectionPoint = FullScreenPassRendererFeature.InjectionPoint.AfterRenderingPostProcessing; f.fetchColorBuffer = true; AssetDatabase.AddObjectToAsset(f, rd); AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out _, out long id);
            var so = new SerializedObject(rd); var l = so.FindProperty("m_RendererFeatures"); l.arraySize++; l.GetArrayElementAtIndex(l.arraySize - 1).objectReferenceValue = f; var mp = so.FindProperty("m_RendererFeatureMap"); mp.arraySize++; mp.GetArrayElementAtIndex(mp.arraySize - 1).longValue = id; so.ApplyModifiedProperties();
        }
        else foreach (var f in rd.rendererFeatures.OfType<FullScreenPassRendererFeature>()) { f.passMaterial = Mat("Choc"); EditorUtility.SetDirty(f); }
        EditorUtility.SetDirty(rd);
    }
}
