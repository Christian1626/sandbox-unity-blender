using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

/// The prowler, out of blender/monstres_acte1/rodeur: an Ecorce with another body. The model is imported as tall as a husk (see Modele), Ecorce.Surgir brings it back to its size.
public static partial class Construire
{
    [MenuItem("Orc/3 ter Rodeur")] public static void Rodeurs()
    {
        foreach (var n in new[] { "Couleur", "Normale", "Masque" }) Regler(R + $"Textures/T_Rodeur_{n}.png"); Texture2D T(string t) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/T_Rodeur_{t}.png"); Material M(string nom, string modele) { string f = R + $"Materiaux/{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Orc/Solide")), f); m.CopyPropertiesFromMaterial(Mat(modele)); m.SetTexture("_Couleur", T("Couleur")); m.SetTexture("_Metal", T("Masque")); m.SetTexture("_Normale", T("Normale")); EditorUtility.SetDirty(m); return m; }
        string fb = R + "Modele/Rodeur.fbx"; var g = new GameObject("Rodeur"); var cc = g.AddComponent<CapsuleCollider>(); cc.radius = .5f; cc.height = 2; cc.center = Vector3.up; var E = g.AddComponent<Ecorce>(); E.rodeur = true; var fbx = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(fb)); fbx.transform.SetParent(g.transform, false);
        E.animator = fbx.TryGetComponent<Animator>(out var a) ? a : fbx.AddComponent<Animator>(); E.animator.applyRootMotion = false; E.animator.cullingMode = AnimatorCullingMode.AlwaysAnimate; E.matieres = new[] { M("MAT_Rodeur", "MAT_Ecorce"), Mat("MAT_FX_Coupe") }; E.peau = fbx.GetComponentInChildren<SkinnedMeshRenderer>(); E.peau.sharedMaterial = M("MAT_Rodeur_Vif", "MAT_Ecorce_Vif"); E.peau.updateWhenOffscreen = true; E.peau.reflectionProbeUsage = ReflectionProbeUsage.Off;
        var clips = AssetDatabase.LoadAllAssetsAtPath(fb).OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToDictionary(c => c.name); E.repos = clips["Repos"]; E.marche = clips["Course"]; E.attaque = clips["Attaque"]; E.vMarche = 6.5f * Ecorce.HAUT / Ecorce.GRAND;      // the speed its run was animated at
        Transform Os(string n) => fbx.GetComponentsInChildren<Transform>().First(t => t.name == n); var x = new GameObject("Lueur"); x.transform.SetParent(Os("coeur"), false); var L = E.lueur = x.AddComponent<Light>(); L.type = LightType.Point; L.range = 2.4f * Ecorce.HAUT / Ecorce.GRAND; L.color = new Color(.10f, .95f, .78f); L.shadows = LightShadows.None;
        E.yeux = new[] { "oeil_L", "oeil_R" }.Select(n => { var o = new GameObject("Orbite").transform; o.position = Os(n).position; o.SetParent(Os("tete"), true); var q = new GameObject("Oeil"); q.transform.SetParent(o, false); q.AddComponent<MeshFilter>().sharedMesh = AssetDatabase.LoadAssetAtPath<Mesh>(R + "Effets/Oeil.asset"); var r = q.AddComponent<MeshRenderer>(); r.sharedMaterial = Mat("Lueur"); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; return r; }).ToArray();
        var s = E.souffle = g.AddComponent<AudioSource>(); s.clip = AssetDatabase.LoadAssetAtPath<AudioClip>(R + "Sons/06-Lame-Revers.wav"); s.playOnAwake = false; s.pitch = .8f; s.volume = .45f; s.spatialBlend = .7f; s.minDistance = 4;
        PrefabUtility.SaveAsPrefabAsset(g, R + "Resources/Acte1/Rodeur.prefab"); Object.DestroyImmediate(g); AssetDatabase.SaveAssets(); var b = E ? null : AssetDatabase.LoadAssetAtPath<GameObject>(R + "Resources/Acte1/Rodeur.prefab").GetComponent<Ecorce>(); Debug.Log($"Rodeur : {b.peau.sharedMesh.triangles.Length / 3} triangles, {b.peau.bones.Length} os, haut {b.peau.sharedMesh.bounds.size.y:0.00}, " + string.Join(", ", clips.Values.Select(c => $"{c.name} {c.length:0.00} s")));
    }
}
