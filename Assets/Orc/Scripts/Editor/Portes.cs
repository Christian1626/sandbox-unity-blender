using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

/// Gate of act 1: Modele/Porte.fbx (blender/porte_ramures/scripts/porte.py), its four materials and the prefab the arena loads. To take it out of the game: delete Resources/Porte.prefab.
public static partial class Construire
{
    [MenuItem("Orc/12 Porte")] public static void Portes()
    {
        AssetDatabase.Refresh(); var im = (ModelImporter)AssetImporter.GetAtPath(R + "Modele/Porte.fbx"); im.materialImportMode = ModelImporterMaterialImportMode.None; im.animationType = ModelImporterAnimationType.None; im.importNormals = ModelImporterNormals.Import; im.importTangents = ModelImporterTangents.None; im.meshCompression = ModelImporterMeshCompression.Off; im.indexFormat = ModelImporterIndexFormat.Auto; im.importCameras = im.importLights = im.importBlendShapes = false; im.isReadable = im.generateMeshLods = true; im.SaveAndReimport();
        var ti = (TextureImporter)AssetImporter.GetAtPath(R + "Textures/T_Porte_Grain.png"); ti.sRGBTexture = false; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.anisoLevel = 8; ti.maxTextureSize = 2048; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.SaveAndReimport();
        var bruit = Mat("MAT_Ecorce").GetTexture("_Bruit"); Texture2D T(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{n}.png");
        Material N(string nom, string c1, string c2, string grain, params string[] cles) { string f = R + $"Materiaux/MAT_Porte_{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(Shader.Find("Orc/Porte")); AssetDatabase.CreateAsset(m, f); } m.shaderKeywords = cles; m.SetTexture("_Bruit", bruit); if (grain != null) m.SetTexture("_Grain", T(grain)); m.SetVector("_C1", Hex(c1)); m.SetVector("_C2", Hex(c2)); EditorUtility.SetDirty(m); return m; }
        Material pierre = N("Pierre", "17191E", "555A62", "T_Colosse_Grain"), chene = N("Chene", "090808", "362D29", "T_Porte_Grain", "_P_CHENE"), fer = N("Fer", "0E0E10", "56585E", "T_Colosse_Grain", "_P_FER"), os = N("Os", "3A3130", "BDB1A6", null, "_P_OS");
        var formes = AssetDatabase.LoadAllAssetsAtPath(R + "Modele/Porte.fbx").OfType<Mesh>().ToDictionary(m => m.name); var g = new GameObject("Porte"); var p = g.AddComponent<Porte>();
        MeshRenderer Poser(string nom, Transform sous, Vector3 ou, ShadowCastingMode ombre, params Material[] x) { var o = new GameObject(nom); o.transform.SetParent(sous); o.transform.localPosition = ou; o.AddComponent<MeshFilter>().sharedMesh = formes[nom]; var r = o.AddComponent<MeshRenderer>(); r.sharedMaterials = x; r.shadowCastingMode = ombre; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.lightProbeUsage = LightProbeUsage.Off; return r; }
        // no shadow from the gate nor from the wall: the moon is behind them and would leave the whole forecourt in the dark
        var fixe = new GameObject("Fixe").transform; fixe.SetParent(g.transform); const ShadowCastingMode SANS = ShadowCastingMode.Off; Poser("Cadre", fixe, Vector3.zero, SANS, pierre); Poser("Donjon", fixe, Vector3.zero, SANS, pierre);
        MeshRenderer Fond(Transform sous, float l, float h, float z) { var r = Poser("Fond", sous, new(0, 0, -z), SANS, pierre); r.transform.localScale = new(l, h, 1); return r; } Fond(fixe, 19, 18.2f, 1.26f);      // the levels of detail lose the backing of the meshes
        Poser("Vantail_G", fixe, new(4.9f, 0, -.65f), SANS, chene, fer, os); Poser("Vantail_D", fixe, new(-4.9f, 0, -.65f), SANS, chene, fer, os); Poser("Heurtoir", fixe, new(0, 5.07f, -.39f), SANS, fer);
        foreach (var r in fixe.GetComponentsInChildren<MeshRenderer>()) if (r.name.StartsWith("V")) r.meshLodSelectionBias = -2;                                        // or the skulls melt into threads from afar
        p.remparts = Enumerable.Range(0, 15).Select(i => Poser(i % 2 == 0 ? "Rempart_A" : "Rempart_B", g.transform, Vector3.zero, SANS, pierre).transform).ToArray(); foreach (var r in p.remparts) r.GetComponent<MeshRenderer>().meshLodSelectionBias = 1; p.fonds = p.remparts.Select(r => Fond(r, 12, 10.2f, .39f)).ToArray();
        // two rows of five, in line with the towers: 16 m free in the middle
        string forme = "ABAABBACAB"; p.piliers = Enumerable.Range(0, 10).Select(i => { int k = i / 2, c = i % 2 * 2 - 1; var r = Poser("Pilier_" + forme[i], g.transform, new(c * 9.2f, 0, 9 + 6.4f * k), ShadowCastingMode.On, pierre); r.transform.localRotation = Quaternion.Euler(0, i * 90 % 360, 0); var b = r.gameObject.AddComponent<BoxCollider>(); b.size = new(1.95f, 7, 1.95f); b.center = Vector3.up * 3.4f; return r; }).ToArray();
        p.fixes = fixe.GetComponentsInChildren<MeshRenderer>(); p.mur = g.AddComponent<BoxCollider>(); p.mur.size = new(60, 14, 4); p.mur.center = new(0, 6, -.3f); var seuil = g.AddComponent<BoxCollider>(); seuil.size = new(10, 20, 4); seuil.center = new(0, 9, -1.4f); foreach (int c in new[] { 1, -1 }) { var b = g.AddComponent<BoxCollider>(); b.size = new(5.1f, 20, 4); b.center = new(c * 7.15f, 10, .4f); } p.pierres = g.GetComponents<BoxCollider>();
        PrefabUtility.SaveAsPrefabAsset(g, R + "Resources/Porte.prefab"); Object.DestroyImmediate(g); AssetDatabase.SaveAssets(); Debug.Log("Porte : " + string.Join(", ", formes.Values.Select(m => $"{m.name} {m.triangles.Length / 3} {m.bounds.min:0.0} {m.bounds.max:0.0} lod {m.lodCount}")));
    }
}
