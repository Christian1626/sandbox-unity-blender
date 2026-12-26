using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

/// Act 1: the ossuary, the river of wood and their two kits of small pieces, out of Modele/Acte1_*.fbx and .json (blender/acte1_os/scripts). Four prefabs in Resources/Acte1.
public static partial class Construire
{
    [System.Serializable] class OsDonnees { public float[] obstacles = { }; public string[] hauts = { }, pieces = { }; public float[] rayons = { }; }       // obstacles: x, z, radius, one after the other
    /// Axis of the river of wood in its own space: x for a z from -28 to 28. Free on 4.5 m each side. Same as axe() in riviere.py.
    public static float AxeRiviere(float z) { if (Mathf.Abs(z) >= 28) return 0; float c = Mathf.Cos(Mathf.PI * z / 56); return 6 * Mathf.Sin(2 * Mathf.PI * z / 56) * c * c; }

    [MenuItem("Orc/13 Acte 1/Os : ossuaire et riviere")] public static void Acte1Os()
    {
        AssetDatabase.Refresh(); foreach (var d in new[] { "Resources/Acte1", "Materiaux/Acte1" }) if (!AssetDatabase.IsValidFolder(R + d)) AssetDatabase.CreateFolder(R + d.Split('/')[0], "Acte1");
        foreach (var n in new[] { "T_Acte1_Os", "T_Acte1_Lit" }) { var ti = (TextureImporter)AssetImporter.GetAtPath(R + $"Textures/{n}.png"); if (ti.sRGBTexture || ti.anisoLevel != 8) { ti.sRGBTexture = false; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.anisoLevel = 8; ti.maxTextureSize = 2048; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.SaveAndReimport(); } }
        var bruit = Mat("MAT_Ecorce").GetTexture("_Bruit"); Texture2D T(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{n}.png");
        Material N(string nom, string c1, string c2, string grain, float mousse, params string[] cles) { string f = R + $"Materiaux/Acte1/MAT_{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(Shader.Find("Orc/Acte1 Os")); AssetDatabase.CreateAsset(m, f); } m.shaderKeywords = cles; m.SetTexture("_Bruit", bruit); m.SetTexture("_Grain", T(grain)); m.SetVector("_C1", Hex(c1)); m.SetVector("_C2", Hex(c2)); m.SetFloat("_Mousse", mousse); m.SetFloat("_Cull", cles.Contains("_O_PEAU") ? 0 : 2); EditorUtility.SetDirty(m); return m; }
        // one tone darker than the bone of the gate (4C4344, DDD0C8), found too white
        var M = new Dictionary<string, Material> { ["Os"] = N("Os", "3A3130", "BDB1A6", "T_Acte1_Os", 1), ["Bloc"] = N("Os_Bloc", "3A3130", "BDB1A6", "T_Acte1_Os", 1, "_O_BLOC"), ["Bois"] = N("Os_Bois", "40352F", "C6B9AB", "T_Acte1_Os", .35f), ["Peau"] = N("Os_Peau", "17100D", "4A372C", "T_Acte1_Os", 0, "_O_PEAU"), ["Lit"] = N("Os_Lit", "1C1816", "4A443E", "T_Acte1_Lit", 0), ["Terre"] = N("Os_Terre", "17191D", "4B5057", "T_Colosse_Grain", 1, "_O_TERRE") };
        M["Lit"].SetFloat("_Fin", 0); OsLieu("Ossuaire", M); OsLieu("Riviere", new(M) { ["Terre"] = N("Os_Rive", "0C0E11", "23282E", "T_Colosse_Grain", 1, "_O_TERRE") }, N("Os_Ramures", "231C17", "C2B6A6", "T_Acte1_Os", .12f, "_O_RAMURE")); OsSemis("Ossuaire", M); OsSemis("Riviere", M); AssetDatabase.SaveAssets();
    }
    static (GameObject, OsDonnees) OsModele(string nom, bool lods = true)
    {
        string f = R + $"Modele/Acte1_{nom}.fbx"; var im = (ModelImporter)AssetImporter.GetAtPath(f); im.importNormals = ModelImporterNormals.Import; im.materialImportMode = ModelImporterMaterialImportMode.ImportStandard; im.materialLocation = ModelImporterMaterialLocation.InPrefab; im.animationType = ModelImporterAnimationType.None; im.importTangents = ModelImporterTangents.None; im.meshCompression = ModelImporterMeshCompression.Off; im.indexFormat = ModelImporterIndexFormat.Auto; im.importCameras = im.importLights = im.importBlendShapes = im.bakeAxisConversion = false; im.isReadable = im.generateMeshLods = lods; im.SaveAndReimport();
        return (AssetDatabase.LoadAssetAtPath<GameObject>(f), lods ? JsonUtility.FromJson<OsDonnees>(System.IO.File.ReadAllText(R + $"Modele/Acte1_{nom}.json")) : null);
    }
    /// The model's own places and meshes, our materials by their name.
    static MeshRenderer OsPoser(MeshFilter f, Transform sous, Dictionary<string, Material> M, bool ombre)
    {
        var o = new GameObject(f.name); o.transform.SetParent(sous, false); var (p, q) = (f.transform.position, f.transform.rotation); o.transform.SetLocalPositionAndRotation(p, q); o.transform.localScale = f.transform.lossyScale; o.AddComponent<MeshFilter>().sharedMesh = f.sharedMesh; var r = o.AddComponent<MeshRenderer>();
        r.sharedMaterials = f.GetComponent<MeshRenderer>().sharedMaterials.Select(m => M[m.name]).ToArray(); r.shadowCastingMode = ombre ? ShadowCastingMode.On : ShadowCastingMode.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.lightProbeUsage = LightProbeUsage.Off; return r;
    }
    static void OsLieu(string nom, Dictionary<string, Material> M, Material ramures = null)
    {
        var (modele, d) = OsModele(nom); var g = new GameObject(nom); var l = g.AddComponent<Lieu>(); var tous = modele.GetComponentsInChildren<MeshFilter>().Select(f => OsPoser(f, g.transform, M, !f.name.StartsWith("Sol_"))).ToArray();
        l.hauts = tous.Where(r => d.hauts.Contains(r.name)).ToArray(); l.obstacles = Enumerable.Range(0, d.obstacles.Length / 3).Select(i => new Vector3(d.obstacles[3 * i], d.obstacles[3 * i + 1], d.obstacles[3 * i + 2])).ToArray();
        Debug.Log($"{nom} : {tous.Length} objets, {tous.Sum(r => r.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3)} triangles, {l.obstacles.Length} obstacles, {l.hauts.Length} hauts, " + string.Join(", ", tous.Take(3).Select(r => $"{r.name} {r.bounds.min:0.0} {r.bounds.max:0.0} lod {r.GetComponent<MeshFilter>().sharedMesh.lodCount}")));
        if (ramures)                                                                             // the antlers of the bed: shapes here, places in the .bytes file
        {
            var x = g.AddComponent<Acte1_Ramures>(); x.matiere = ramures; x.places = AssetDatabase.LoadAssetAtPath<TextAsset>(R + "Modele/Acte1_Ramures.bytes"); var fs = OsModele("Ramures", false).Item1.GetComponentsInChildren<MeshFilter>(); x.formes = Enumerable.Range(0, fs.Length).Select(i => fs.First(f => f.name == $"Ramure_{i / 4}_{i % 4}").sharedMesh).ToArray();
            if (fs.Any(f => Quaternion.Angle(f.transform.rotation, Quaternion.identity) > .1f || (f.transform.lossyScale - Vector3.one).magnitude > .001f)) Debug.LogError("Ramures : une forme est tournee ou agrandie dans le fichier"); Debug.Log($"Ramures : {x.places.bytes.Length / 48} bois, {fs.Length} maillages");
        }
        PrefabUtility.SaveAsPrefabAsset(g, R + $"Resources/Acte1/{nom}.prefab"); Object.DestroyImmediate(g);
    }
    static void OsSemis(string nom, Dictionary<string, Material> M)
    {
        var (modele, d) = OsModele("Semis_" + nom); var g = new GameObject("Semis_" + nom); foreach (var f in modele.GetComponentsInChildren<MeshFilter>()) { var r = OsPoser(f, g.transform, M, true); var y = new GameObject("Rayon").transform; y.SetParent(r.transform, false); y.localScale = new(d.rayons[System.Array.IndexOf(d.pieces, r.name)], 1, 1); }
        Debug.Log($"Semis_{nom} : " + string.Join(", ", g.GetComponentsInChildren<MeshFilter>().Select(f => $"{f.name} {f.sharedMesh.triangles.Length / 3}"))); PrefabUtility.SaveAsPrefabAsset(g, R + $"Resources/Acte1/Semis_{nom}.prefab"); Object.DestroyImmediate(g);
    }
}
