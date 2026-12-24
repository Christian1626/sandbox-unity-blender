using UnityEditor;
using UnityEngine;

/// Builds what the quick heal needs: lace import settings, materials and the prefab loaded by Voile.cs. The scene is not touched.
static class Soins
{
    const string O = "Assets/Orc/", LACE = O + "Textures/Voile_Dentelle.png";
    [MenuItem("Orc/8 Soin")] static void Faire()
    {
        var ti = (TextureImporter)AssetImporter.GetAtPath(LACE); ti.sRGBTexture = false; ti.alphaIsTransparency = false; ti.mipmapEnabled = true; ti.filterMode = FilterMode.Trilinear; ti.anisoLevel = 8; ti.wrapModeU = TextureWrapMode.Repeat; ti.wrapModeV = TextureWrapMode.Clamp; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.SaveAndReimport();
        var bruit = AssetDatabase.LoadAssetAtPath<Texture3D>(O + "Effets/Bruit.asset");
        Material Mat(string nom, string shader) { string c = O + "Materiaux/" + nom + ".mat"; var x = AssetDatabase.LoadAssetAtPath<Material>(c); if (!x) AssetDatabase.CreateAsset(x = new Material(Shader.Find(shader)), c); x.shader = Shader.Find(shader); if (x.HasProperty("_Bruit")) x.SetTexture("_Bruit", bruit); EditorUtility.SetDirty(x); return x; }
        var lace = Mat("MAT_Voile", "Orc/Voile"); lace.SetTexture("_Dentelle", AssetDatabase.LoadAssetAtPath<Texture2D>(LACE)); var peau = Mat("MAT_Voile_Peau", "Orc/VoilePeau"); var grain = Mat("MAT_Voile_Poudre", "Orc/Lueur"); grain.SetFloat("_Force", 1.7f);
        var g = new GameObject("Voile"); g.SetActive(false); var v = g.AddComponent<Voile>(); v.dentelle = lace; v.peau = peau;
        var ps = new GameObject("Poudre").AddComponent<ParticleSystem>(); ps.transform.SetParent(g.transform); v.poudre = ps; var m = ps.main; m.playOnAwake = true; m.loop = true; m.simulationSpace = ParticleSystemSimulationSpace.World; m.maxParticles = 800; m.gravityModifier = -.03f; var em = ps.emission; em.enabled = false; var sh = ps.shape; sh.enabled = false;
        var no = ps.noise; no.enabled = true; no.strength = .45f; no.frequency = 1.3f; no.scrollSpeed = .6f; no.quality = ParticleSystemNoiseQuality.Medium; var lv = ps.limitVelocityOverLifetime; lv.enabled = true; lv.drag = 2.2f; lv.limit = 50; var sz = ps.sizeOverLifetime; sz.enabled = true; sz.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, .3f), new Keyframe(.15f, 1), new Keyframe(1, 0)));
        var r = ps.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = grain; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.sortingOrder = 3; r.minParticleSize = .0005f; r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .03f; r.lengthScale = 1.1f;
        var l = new GameObject("Lampe").AddComponent<Light>(); l.transform.SetParent(g.transform); l.type = LightType.Point; l.range = 3.2f; l.color = new Color(.88f, .90f, 1); l.shadows = LightShadows.None; v.lampe = l;
        if (!AssetDatabase.IsValidFolder("Assets/Orc/Resources")) AssetDatabase.CreateFolder("Assets/Orc", "Resources"); PrefabUtility.SaveAsPrefabAsset(g, O + "Resources/Voile.prefab"); Object.DestroyImmediate(g); AssetDatabase.SaveAssets(); Debug.Log("Soin : fait");
    }
}
