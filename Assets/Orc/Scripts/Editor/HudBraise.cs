using UnityEditor;
using UnityEngine;

/// The pictures and the two materials of the cards and of the bar of growth, out of blender/hud/cartes.py and gravures.py.
public static partial class Construire
{
    [MenuItem("Orc/Acte 1/Cartes et barre")] public static void HudBraise()
    {
        AssetDatabase.Refresh(); foreach (var n in new[] { "Hud_Cartes", "Hud_Cartes_Braise", "Hud_Gravures" })
        {
            var t = (TextureImporter)AssetImporter.GetAtPath(R + $"Resources/Hud/{n}.png"); t.sRGBTexture = n == "Hud_Cartes"; t.alphaIsTransparency = n == "Hud_Cartes"; t.alphaSource = n == "Hud_Cartes" ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None; t.npotScale = TextureImporterNPOTScale.None; t.mipmapEnabled = n != "Hud_Gravures"; t.wrapMode = TextureWrapMode.Clamp; t.maxTextureSize = 2048; t.textureCompression = n == "Hud_Gravures" ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
            if (n == "Hud_Gravures") { t.textureType = TextureImporterType.SingleChannel; var s = new TextureImporterSettings(); t.ReadTextureSettings(s); s.singleChannelComponent = TextureImporterSingleChannelComponent.Red; t.SetTextureSettings(s); } t.SaveAndReimport();
        }
        foreach (var n in new[] { "Hud_Carte", "Hud_Barre" }) { string c = R + $"Resources/Hud/{n}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(c); if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Orc/HudBraise")), c); if (n == "Hud_Barre") m.EnableKeyword("_H_BARRE"); else foreach (var (p, f) in new[] { ("_MainTex", "Hud_Cartes"), ("_Braise", "Hud_Cartes_Braise"), ("_Gravures", "Hud_Gravures") }) m.SetTexture(p, AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Resources/Hud/{f}.png")); EditorUtility.SetDirty(m); }
        AssetDatabase.SaveAssets();
    }
}
