using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

/// The lake and the ash forest of act 1, and their small pieces for the ways between two places: Modele/Acte1_Lac and Acte1_Cendre (shapes in the fbx, places in the json), both written by blender/acte1_lac/scripts/lac.py; the shard and its two textures by eclat.py beside it.
public static partial class Construire
{
    [Serializable] class L_Piece { public string forme; public float x, y, z, qx, qy, qz, qw, e; public bool haut; }
    [Serializable] class L_Rond { public float x, y, z; }
    [Serializable] class L_Rayon { public string forme; public float r; }
    [Serializable] class L_Plan { public L_Piece[] pieces; public L_Rond[] obstacles; public L_Rayon[] rayons; }

    [MenuItem("Orc/13 Acte 1, lac et cendre")] public static void LacEtCendre()
    {
        AssetDatabase.Refresh(); foreach (var d in new[] { "Resources/Acte1", "Materiaux/Acte1" }) if (!AssetDatabase.IsValidFolder(R + d)) AssetDatabase.CreateFolder(R + d[..d.LastIndexOf('/')], "Acte1");
        var ti = (TextureImporter)AssetImporter.GetAtPath(R + "Textures/T_Acte1_Ecorce.png"); ti.sRGBTexture = false; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.anisoLevel = 8; ti.maxTextureSize = 2048; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.SaveAndReimport();
        foreach (var n in new[] { "", "_Lueur" }) { ti = (TextureImporter)AssetImporter.GetAtPath(R + $"Textures/T_Acte1_Eclat{n}.png"); ti.sRGBTexture = false; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.anisoLevel = 8; ti.maxTextureSize = 2048; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.alphaIsTransparency = false; ti.SaveAndReimport(); }
        var bruit = Mat("MAT_Ecorce").GetTexture("_Bruit"); Texture2D T(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{n}.png"); const string ROCHE = "T_Colosse_Grain", BOIS = "T_Acte1_Ecorce";
        Material N(string nom, string shader, string c1, string c2, string grain, params string[] cles) { string f = R + $"Materiaux/Acte1/{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(Shader.Find(shader)); AssetDatabase.CreateAsset(m, f); } m.shader = Shader.Find(shader); m.shaderKeywords = cles; m.SetTexture("_Bruit", bruit); if (grain != null) m.SetTexture("_Grain", T(grain)); m.SetVector("_C1", Hex(c1)); m.SetVector("_C2", Hex(c2)); if (m.HasProperty("_Cull")) m.SetFloat("_Cull", cles.Contains("_L_HERBE") ? 0 : 2); EditorUtility.SetDirty(m); return m; }
        const string LAC = "Orc/Acte1_Lac"; var M = new Dictionary<string, Material> {
            ["Noye"] = N("Lac_Noye", LAC, "0E0E11", "57534D", BOIS), ["Dalle"] = N("Lac_Dalle", LAC, "15171B", "4A4F57", ROCHE, "_L_PIERRE"), ["Os"] = N("Lac_Os", "Orc/Porte", "3A3334", "B3A79F", null, "_P_OS"), ["Herbe"] = N("Lac_Herbe", LAC, "17140F", "7C7363", null, "_L_HERBE"),
            ["Brule"] = N("Cendre_Brule", LAC, "030304", "1D1D20", BOIS, "_L_BRULE"), ["Pierre"] = N("Cendre_Pierre", LAC, "1B1D21", "565A61", ROCHE, "_L_PIERRE"), ["Eclat"] = N("Cendre_Eclat", LAC, "4A4D55", "D2D4DA", ROCHE, "_L_ECLAT") };
        M["Dalle"].SetFloat("_Opacite", 0); M["Eclat"].SetTexture("_Relief", T("T_Acte1_Eclat")); M["Eclat"].SetTexture("_Braise", T("T_Acte1_Eclat_Lueur"));
        foreach (var lieu in new[] { "Lac", "Cendre" })
        {
            string f = R + $"Modele/Acte1_{lieu}.fbx"; var im = (ModelImporter)AssetImporter.GetAtPath(f); im.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription; im.materialLocation = ModelImporterMaterialLocation.InPrefab; im.bakeAxisConversion = false; im.animationType = ModelImporterAnimationType.None; im.importNormals = ModelImporterNormals.Import; im.importTangents = ModelImporterTangents.None; im.meshCompression = ModelImporterMeshCompression.Off; im.indexFormat = ModelImporterIndexFormat.Auto; im.importCameras = im.importLights = im.importBlendShapes = false; im.generateMeshLods = true; im.SaveAndReimport();
            var F = AssetDatabase.LoadAssetAtPath<GameObject>(f).GetComponentsInChildren<MeshFilter>().ToDictionary(x => x.sharedMesh.name, x => (x.sharedMesh, x.GetComponent<MeshRenderer>().sharedMaterials.Select(m => M[m.name.Split('.')[0]]).ToArray()));
            MeshRenderer Poser(string forme, Transform sous) { var g = new GameObject(forme); g.transform.SetParent(sous); var (m, x) = F[forme]; g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterials = x; r.reflectionProbeUsage = ReflectionProbeUsage.Off; if (forme.StartsWith("Herbe")) r.forceMeshLod = 0; r.lightProbeUsage = LightProbeUsage.Off; bool ombre = forme.StartsWith("Tronc") || forme.StartsWith("Pieu") || forme.StartsWith("Racine") || forme.StartsWith("Levee") || forme.StartsWith("Socle") || forme.StartsWith("Semis_S") || forme.StartsWith("Semis_Pieu"); r.shadowCastingMode = ombre ? ShadowCastingMode.On : ShadowCastingMode.Off; return r; }      // the shard throws none: it would put the whole fight in the dark
            void Garder(GameObject g, string nom) { PrefabUtility.SaveAsPrefabAsset(g, R + $"Resources/Acte1/{nom}.prefab"); Object.DestroyImmediate(g); }
            var plan = JsonUtility.FromJson<L_Plan>(File.ReadAllText(R + $"Modele/Acte1_{lieu}.json")); var racine = new GameObject(lieu); var l = racine.AddComponent<Lieu>(); var hauts = new List<MeshRenderer>(); int tri = 0;
            foreach (var p in plan.pieces) { var r = Poser(p.forme, racine.transform); r.transform.localPosition = new(p.x, p.y, p.z); r.transform.localRotation = new Quaternion(p.qx, p.qy, p.qz, p.qw).normalized; r.transform.localScale = Vector3.one * p.e; if (p.haut) hauts.Add(r); if (p.forme == "Eclat") r.gameObject.AddComponent<Acte1_Eclat>(); var m = r.GetComponent<MeshFilter>().sharedMesh; for (int i = 0; i < m.subMeshCount; i++) tri += (int)m.GetIndexCount(i) / 3; }
            l.obstacles = plan.obstacles.Select(o => new Vector3(o.x, o.y, o.z)).ToArray(); l.hauts = hauts.ToArray(); Garder(racine, lieu);
            var semis = new GameObject("Semis_" + lieu); foreach (var y in plan.rayons) { var r = Poser(y.forme, semis.transform); var t = new GameObject("Rayon").transform; t.SetParent(r.transform); t.localPosition = Vector3.zero; t.localScale = new(y.r, 1, 1); } Garder(semis, "Semis_" + lieu);
            Debug.Log($"{lieu} : {plan.pieces.Length} pieces, {tri} triangles, {l.obstacles?.Length} obstacles, {hauts.Count} hauts | " + string.Join(", ", F.Values.Select(m => $"{m.sharedMesh.name} {m.sharedMesh.GetIndexCount(0) / 3} lod {m.sharedMesh.lodCount}")));
        }
        AssetDatabase.SaveAssets();
    }
}
