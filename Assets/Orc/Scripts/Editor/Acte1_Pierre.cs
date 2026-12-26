using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

/// Act 1, the field of the vanquished and the avenue of the guards: Modele/Acte1_Vaincus.fbx, Acte1_Allee.fbx and Acte1_Pont.fbx, the bridge that carries it (blender/acte1_pierre/scripts), their materials, their two prefabs and the two kits that announce them.
/// Where everything stands is not here but in blender/acte1_pierre/scripts/plan.txt, written by plan.py: the same file is read by the previews in Blender.
public static partial class Construire
{
    [MenuItem("Orc/13 Vaincus et allee")] public static void PierreEtFer()
    {
        AssetDatabase.Refresh(); string src = Path.Combine(Application.dataPath, "../blender/acte1_pierre/scripts/"), M1 = R + "Materiaux/Acte1/"; Directory.CreateDirectory(M1); Directory.CreateDirectory(R + "Resources/Acte1"); AssetDatabase.Refresh(); var formes = new Dictionary<string, Mesh>(); var mats = new Dictionary<string, Material[]>(); Texture2D T(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{n}.png");
        foreach (var n in new[] { "Fer", "Garde_A", "Garde_B", "Garde_C" }) { var ti = (TextureImporter)AssetImporter.GetAtPath(R + $"Textures/T_Acte1_{n}.png"); ti.sRGBTexture = false; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.anisoLevel = 8; ti.maxTextureSize = 2048; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.alphaIsTransparency = false; ti.SaveAndReimport(); }
        // w of the first colour: lichen; of the second one: how rough the coarse grain is, less where the relief is baked. The stone is the one of the gate
        var bruit = Mat("MAT_Ecorce").GetTexture("_Bruit"); Vector4 C(string h, float w) { Vector4 v = Hex(h); v.w = w; return v; }
        Material N(string nom, string shader, string c1, string c2, float w1, float w2, string grain, string relief, params string[] cles) { string f = M1 + $"MAT_Acte1_{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(Shader.Find(shader)); AssetDatabase.CreateAsset(m, f); } m.shader = Shader.Find(shader); m.shaderKeywords = cles; m.SetTexture("_Bruit", bruit); m.SetTexture("_Grain", T(grain)); if (relief != null) m.SetTexture("_Relief", T(relief)); m.SetVector("_C1", C(c1, w1)); m.SetVector("_C2", C(c2, w2)); EditorUtility.SetDirty(m); return m; }
        const string P = "Orc/Acte1_Pierre"; var lot = new Dictionary<string, Material> { ["Pierre"] = N("Pierre", P, "17191E", "555A62", .55f, 1.05f, "T_Colosse_Grain", null), ["Bois"] = N("Bois", P, "0B0909", "514740", 0, 1, "T_Porte_Grain", null, "_R_BOIS"), ["Fer"] = N("Fer", P, "1C1F26", "8C93A0", 0, 1, "T_Colosse_Grain", "T_Acte1_Fer", "_R_FER", "_R_TAILLE"), ["Toile"] = N("Toile", "Orc/Acte1_Toile", "2A2B2E", "77787A", 0, 1, "T_Colosse_Grain", null) };
        foreach (var g in "ABC") lot["Garde_" + g] = N("Garde_" + g, P, "17191E", "555A62", 1, .60f, "T_Colosse_Grain", "T_Acte1_Garde_" + g, "_R_TAILLE");
        foreach (var l in new[] { "Vaincus", "Allee", "Pont" })
        {
            string f = R + $"Modele/Acte1_{l}.fbx"; var im = (ModelImporter)AssetImporter.GetAtPath(f); im.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription; im.animationType = ModelImporterAnimationType.None; im.importNormals = ModelImporterNormals.Import; im.importTangents = ModelImporterTangents.None; im.meshCompression = ModelImporterMeshCompression.Off; im.indexFormat = ModelImporterIndexFormat.Auto; im.importCameras = im.importLights = im.importBlendShapes = im.bakeAxisConversion = im.swapUVChannels = im.generateSecondaryUV = false; im.isReadable = im.generateMeshLods = true; im.SaveAndReimport();
            // by name: the order of the slots is the one of the first faces met, not the one of Blender
            foreach (var r in AssetDatabase.LoadAssetAtPath<GameObject>(f).GetComponentsInChildren<MeshRenderer>()) { formes[r.name] = r.GetComponent<MeshFilter>().sharedMesh; mats[r.name] = r.sharedMaterials.Select(k => lot[k.name]).ToArray(); }
        }
        var vides = new Dictionary<string, List<Vector2>>(); var racines = new Dictionary<string, GameObject>(); var obst = new Dictionary<string, List<Vector3>>(); var hauts = new Dictionary<string, List<MeshRenderer>>(); float F(string s) => float.Parse(s, CultureInfo.InvariantCulture); int tris = 0; var bilan = new Dictionary<string, int>();
        GameObject Racine(string n) { if (!racines.TryGetValue(n, out var g)) { racines[n] = g = new GameObject(n); obst[n] = new(); vides[n] = new(); hauts[n] = new(); bilan[n] = 0; } return g; }
        MeshRenderer Poser(string lieu, string nom, bool ombre) { var o = new GameObject(nom); o.transform.SetParent(Racine(lieu).transform, false); o.AddComponent<MeshFilter>().sharedMesh = formes[nom]; var r = o.AddComponent<MeshRenderer>(); r.sharedMaterials = mats[nom]; r.shadowCastingMode = ombre ? ShadowCastingMode.On : ShadowCastingMode.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.lightProbeUsage = LightProbeUsage.Off; tris = Enumerable.Range(0, formes[nom].subMeshCount).Sum(i => (int)formes[nom].GetIndexCount(i) / 3); bilan[lieu] += tris; return r; }
        foreach (var x in File.ReadAllLines(src + "plan.txt"))
        {
            var p = x.Split(' ', System.StringSplitOptions.RemoveEmptyEntries); if (p.Length < 4) continue;
            if (p[0] == "obst") obst[p[1]].Add(new(F(p[2]), F(p[3]), F(p[4])));
            else if (p[0] == "vide") vides[p[1]].Add(new(F(p[2]), F(p[3])));
            else if (p[0] == "semis") { var r = Poser("Semis_" + p[1], p[2], p[4].Contains('o')); var c = new GameObject("Rayon").transform; c.SetParent(r.transform, false); c.localScale = new(F(p[3]), 1, 1); }
            else { var r = Poser(p[1], p[2], p[12].Contains('o')); r.transform.SetLocalPositionAndRotation(new(F(p[3]), F(p[4]), F(p[5])), Quaternion.Euler(F(p[6]), F(p[7]), F(p[8]))); r.transform.localScale = new(F(p[9]), F(p[10]), F(p[11])); if (p[12].Contains('h')) hauts[p[1]].Add(r); }
        }
        foreach (var (n, g) in racines) { if (!n.StartsWith("Semis")) { var l = g.AddComponent<Lieu>(); l.obstacles = obst[n].ToArray(); l.hauts = hauts[n].ToArray(); l.vide = vides[n].ToArray(); if (l.vide.Length > 0) l.sol = formes["Pont_Sol"]; } PrefabUtility.SaveAsPrefabAsset(g, R + $"Resources/Acte1/{n}.prefab"); Object.DestroyImmediate(g); }
        AssetDatabase.SaveAssets(); Debug.Log("PierreEtFer : " + string.Join(", ", bilan.Select(b => $"{b.Key} {b.Value} triangles, {obst[b.Key].Count} obstacles")));
    }
}
