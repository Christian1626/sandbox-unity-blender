using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

/// The pale roots that close the way out of the lake, the seal of moonstone they hold and the broken ring of the elites, out of blender/acte1_bois/scripts/barrage.py.
public static partial class Construire
{
    [MenuItem("Orc/Acte 1/Barrage")] public static void Acte1Barrage()
    {
        AssetDatabase.Refresh(); string f = R + "Modele/Acte1_Barrage.fbx"; var im = (ModelImporter)AssetImporter.GetAtPath(f); im.materialImportMode = ModelImporterMaterialImportMode.None; im.animationType = ModelImporterAnimationType.None; im.importNormals = ModelImporterNormals.Import; im.importTangents = ModelImporterTangents.CalculateMikk; im.meshCompression = ModelImporterMeshCompression.Off; im.indexFormat = ModelImporterIndexFormat.Auto; im.importCameras = im.importLights = im.importBlendShapes = im.bakeAxisConversion = false; im.isReadable = false; im.generateMeshLods = true; im.SaveAndReimport();
        Material M(string nom, string nuanceur, string grain, params string[] cles) { string c = R + $"Materiaux/Acte1/{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(c); if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find(nuanceur)), c); m.shader = Shader.Find(nuanceur); m.shaderKeywords = cles; m.SetTexture("_Bruit", Mat("MAT_Ecorce").GetTexture("_Bruit")); m.SetTexture("_Grain", AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{grain}.png")); EditorUtility.SetDirty(m); return m; }
        Material Bois(string nom, string cle) { var m = M(nom, "Orc/Acte1_Bois", "T_Acte1_Ecorce_Grain", cle); m.SetVector("_C1", Hex("35373D")); m.SetVector("_C2", Hex("C4C6CC")); return m; }
        Material pale = Bois("MAT_Acte1_Barrage", "_B_PALE"), tranche = Bois("MAT_Acte1_Barrage_Tranche", "_B_TRANCHE"), sceau = M("MAT_Acte1_Sceau", "Orc/Sceau", "T_Colosse_Grain"), anneau = M("MAT_Acte1_Anneau", "Orc/Sceau", "T_Colosse_Grain", "_S_ANNEAU"); foreach (var m in new[] { sceau, anneau }) m.SetTexture("_Globe", AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Rayon_Globe.png"));
        var fbx = AssetDatabase.LoadAssetAtPath<GameObject>(f); MeshRenderer Poser(Transform sous, string mesh, string nom, Material m) { var mf = System.Array.Find(fbx.GetComponentsInChildren<MeshFilter>(), x => x.name == mesh); var o = new GameObject(nom); o.transform.SetParent(sous, false); o.AddComponent<MeshFilter>().sharedMesh = mf.sharedMesh; var r = o.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.lightProbeUsage = LightProbeUsage.Off; Debug.Log($"{nom} {mf.sharedMesh.triangles.Length / 3} {mf.sharedMesh.bounds.min:0.00} {mf.sharedMesh.bounds.max:0.00} lod {mf.sharedMesh.lodCount} rot {mf.transform.localEulerAngles}"); return r; }
        var g = new GameObject("Barrage"); var c0 = g.AddComponent<Racines>(); c0.bois = Poser(g.transform, "Barrage", "Bois", pale); c0.coupe = Poser(g.transform, "Barrage", "Bois_Coupe", tranche); c0.sceau = Poser(g.transform, "Sceau", "Sceau", sceau); c0.coupe.enabled = false;
        var l = new GameObject("Lueur").AddComponent<Light>(); l.transform.SetParent(g.transform, false); l.transform.localPosition = new(0, 2.2f, -1.5f); l.type = LightType.Point; l.color = new Color(.72f, .82f, 1); l.range = 9; l.shadows = LightShadows.None; l.enabled = false; c0.lueur = l; PrefabUtility.SaveAsPrefabAsset(g, R + "Resources/Acte1/Barrage.prefab"); Object.DestroyImmediate(g);
        g = new GameObject("Anneau"); g.AddComponent<Anneau>().r = Poser(g.transform, "Anneau", "Pierres", anneau); PrefabUtility.SaveAsPrefabAsset(g, R + "Resources/Acte1/Anneau.prefab"); Object.DestroyImmediate(g); AssetDatabase.SaveAssets();
    }
}
