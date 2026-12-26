using UnityEditor;
using UnityEngine;

public static partial class Construire
{
    /// Castle and cracked Moon of the sky, grain of the paving: see Ciel.shader, Sol.shader and blender/acte1_ciel/scripts.
    [MenuItem("Orc/13 Acte 1, ciel et sols")] public static void Acte1Ciel()
    {
        Texture2D Lire(string n, bool mips) { string p = R + "Textures/" + n + ".png"; var i = (TextureImporter)AssetImporter.GetAtPath(p); i.sRGBTexture = false; i.wrapMode = TextureWrapMode.Clamp; i.mipmapEnabled = mips; i.anisoLevel = 1; i.textureCompression = TextureImporterCompression.CompressedHQ; i.alphaSource = TextureImporterAlphaSource.None; i.SaveAndReimport(); return AssetDatabase.LoadAssetAtPath<Texture2D>(p); }
        var ciel = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/MAT_Ciel.mat"); ciel.SetTexture("_Fissure", Lire("T_Acte1_Fissure", true)); ciel.SetTexture("_Chateau", Lire("T_Acte1_Chateau", true));
        string l = R + "Textures/T_Lune.png"; var il = (TextureImporter)AssetImporter.GetAtPath(l); il.sRGBTexture = false; il.wrapMode = TextureWrapMode.Clamp; il.filterMode = FilterMode.Trilinear; il.mipmapEnabled = true; il.anisoLevel = 1; il.textureCompression = TextureImporterCompression.CompressedHQ; il.alphaSource = TextureImporterAlphaSource.FromInput; il.alphaIsTransparency = false; il.SaveAndReimport(); ciel.SetTexture("_Photo", AssetDatabase.LoadAssetAtPath<Texture2D>(l));      // the moon seen from very far, blender/acte1_ciel/scripts/lune.py: four pictures, one per channel
        var sol = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/MAT_Sol.mat"); sol.SetTexture("_Grain", AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/T_Colosse_Grain.png")); EditorUtility.SetDirty(ciel); EditorUtility.SetDirty(sol); AssetDatabase.SaveAssetIfDirty(ciel); AssetDatabase.SaveAssetIfDirty(sol);
    }
}
