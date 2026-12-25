using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

/// Wood of act 1, out of blender/acte1_bois/scripts: the gorge of roots, the kit for the edge of the road, the roots sown around the gorge.
public static partial class Construire
{
    [MenuItem("Orc/Acte 1/Bois")] public static void Acte1Bois()
    {
        AssetDatabase.Refresh(); foreach (var d in new[] { "Materiaux", "Resources" }) if (!AssetDatabase.IsValidFolder(R + d + "/Acte1")) AssetDatabase.CreateFolder(R + d, "Acte1");
        var ti = (TextureImporter)AssetImporter.GetAtPath(R + "Textures/T_Acte1_Ecorce_Grain.png"); ti.sRGBTexture = false; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.anisoLevel = 8; ti.maxTextureSize = 2048; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.SaveAndReimport();
        Material N(string nom, string c1, string c2, string grain, params string[] cles) { string f = R + $"Materiaux/Acte1/MAT_Acte1_{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(Shader.Find("Orc/Acte1_Bois")); AssetDatabase.CreateAsset(m, f); } m.shaderKeywords = cles; m.SetTexture("_Bruit", Mat("MAT_Ecorce").GetTexture("_Bruit")); m.SetTexture("_Grain", AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{grain}.png")); m.SetVector("_C1", Hex(c1)); m.SetVector("_C2", Hex(c2)); EditorUtility.SetDirty(m); return m; }
        Material ecorce = N("Ecorce", "14110F", "665B50", "T_Acte1_Ecorce_Grain"), pierre = N("Roche", "1E2126", "62666C", "T_Colosse_Grain", "_P_PIERRE");
        foreach (var lot in new[] { "Lisiere", "Semis_Gorge", "Gorge" })
        {
            string f = R + $"Modele/Acte1_{lot}.fbx"; if (!File.Exists(f)) continue; var im = (ModelImporter)AssetImporter.GetAtPath(f); im.materialImportMode = ModelImporterMaterialImportMode.None; im.animationType = ModelImporterAnimationType.None; im.importNormals = ModelImporterNormals.Import; im.importTangents = ModelImporterTangents.CalculateMikk; im.meshCompression = ModelImporterMeshCompression.Off; im.indexFormat = ModelImporterIndexFormat.Auto; im.importCameras = im.importLights = im.importBlendShapes = im.bakeAxisConversion = false; im.isReadable = im.generateMeshLods = true; im.SaveAndReimport();
            var g = new GameObject(lot); var fbx = AssetDatabase.LoadAssetAtPath<GameObject>(f); var hauts = new List<MeshRenderer>(); var obstacles = new List<Vector3>(); var dit = new List<string>();
            foreach (var mf in fbx.GetComponentsInChildren<MeshFilter>().OrderBy(x => x.name))
            {
                var m = mf.sharedMesh; var nom = mf.name.Split('#');                       // name#radius, or for the gorge name#h when it can stand in front of the camera
                if (nom[0] == "Obstacles") { var v = m.vertices; var t = m.triangles; var place = mf.transform.localPosition; for (int i = 0; i < t.Length; i += 3) { var c = (v[t[i]] + v[t[i + 1]] + v[t[i + 2]]) / 3; float r = Vector3.Distance(c, v[t[i]]); c += place; obstacles.Add(new(c.x, c.z, r)); } continue; }
                var o = new GameObject(nom[0]); o.transform.SetParent(g.transform, false); o.transform.localPosition = lot == "Gorge" ? Quaternion.Inverse(mf.transform.localRotation) * mf.transform.localPosition : Vector3.zero; o.AddComponent<MeshFilter>().sharedMesh = m; var x = o.AddComponent<MeshRenderer>(); x.sharedMaterials = mf.GetComponent<MeshRenderer>().sharedMaterials.Select((_, i) => MatieresBois(mf, i, ecorce, pierre)).ToArray(); x.reflectionProbeUsage = ReflectionProbeUsage.Off; x.lightProbeUsage = LightProbeUsage.Off;
                if (lot == "Gorge") { if (nom.Contains("h")) hauts.Add(x); } else { var r = new GameObject("Rayon"); r.transform.SetParent(o.transform, false); r.transform.localScale = new(float.Parse(nom[1], CultureInfo.InvariantCulture), 1, 1); }
                dit.Add($"{nom[0]} {m.triangles.Length / 3} {m.bounds.min:0.0} {m.bounds.max:0.0} lod {m.lodCount}");
            }
            if (lot == "Gorge") { var l = g.AddComponent<Lieu>(); l.obstacles = obstacles.ToArray(); l.hauts = hauts.ToArray(); }
            PrefabUtility.SaveAsPrefabAsset(g, R + $"Resources/Acte1/{lot}.prefab"); Object.DestroyImmediate(g); Debug.Log($"Bois {lot} : " + string.Join(", ", dit) + $" | obstacles {obstacles.Count}, hauts {hauts.Count}");
        }
        AssetDatabase.SaveAssets();
    }
    /// The mesh says which of the two materials each of its parts wears, in its name: the import throws the materials away.
    static Material MatieresBois(MeshFilter mf, int i, Material ecorce, Material pierre) { var n = mf.name.Split('#'); return n[^1] == "p" || i == 1 ? pierre : ecorce; }
}
