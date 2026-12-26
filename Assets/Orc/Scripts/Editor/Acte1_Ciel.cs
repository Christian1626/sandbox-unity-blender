using UnityEditor;
using UnityEngine;

public static partial class Construire
{
    // proposals of 2026-12-26, to compare while the game runs; goes away with the refused moons
    [MenuItem("Orc/Lune, essai/0 Aujourd'hui")] static void Lune0() => Shader.SetGlobalFloat("_LuneVue", 0);
    [MenuItem("Orc/Lune, essai/A Photographie")] static void Lune1() => Shader.SetGlobalFloat("_LuneVue", 1);
    [MenuItem("Orc/Lune, essai/B Voilee")] static void Lune2() => Shader.SetGlobalFloat("_LuneVue", 2);
    [MenuItem("Orc/Lune, essai/C Brisee")] static void Lune3() => Shader.SetGlobalFloat("_LuneVue", 3);

    /// Castle and cracked Moon of the sky, grain of the paving: see Ciel.shader, Sol.shader and blender/acte1_ciel/scripts.
    [MenuItem("Orc/13 Acte 1, ciel et sols")] public static void Acte1Ciel()
    {
        Texture2D Lire(string n, bool mips) { string p = R + "Textures/" + n + ".png"; var i = (TextureImporter)AssetImporter.GetAtPath(p); i.sRGBTexture = false; i.wrapMode = TextureWrapMode.Clamp; i.mipmapEnabled = mips; i.anisoLevel = 1; i.textureCompression = TextureImporterCompression.CompressedHQ; i.alphaSource = TextureImporterAlphaSource.None; i.SaveAndReimport(); return AssetDatabase.LoadAssetAtPath<Texture2D>(p); }
        var ciel = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/MAT_Ciel.mat"); ciel.SetTexture("_Fissure", Lire("T_Acte1_Fissure", true)); ciel.SetTexture("_Chateau", Lire("T_Acte1_Chateau", true));
        string l = R + "Textures/T_Lune.png"; var il = (TextureImporter)AssetImporter.GetAtPath(l); il.sRGBTexture = false; il.wrapMode = TextureWrapMode.Clamp; il.filterMode = FilterMode.Trilinear; il.mipmapEnabled = true; il.anisoLevel = 1; il.textureCompression = TextureImporterCompression.CompressedHQ; il.alphaSource = TextureImporterAlphaSource.FromInput; il.alphaIsTransparency = false; il.SaveAndReimport(); ciel.SetTexture("_Photo", AssetDatabase.LoadAssetAtPath<Texture2D>(l));      // the moon seen from very far, blender/acte1_ciel/scripts/lune.py: four pictures, one per channel
        var sol = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/MAT_Sol.mat"); sol.SetTexture("_Grain", AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/T_Colosse_Grain.png")); EditorUtility.SetDirty(ciel); EditorUtility.SetDirty(sol); AssetDatabase.SaveAssetIfDirty(ciel); AssetDatabase.SaveAssetIfDirty(sol);
    }
}
