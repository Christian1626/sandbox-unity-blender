using UnityEditor;
using UnityEngine;

/// Materials of the trees, rocks, grass, leaves, dust and souls, and the moon of the sky. Their shapes are made at launch by Nature.cs.
public static partial class Construire
{
    [MenuItem("Orc/11 Nature")] public static void Natures()
    {
        const string D = R + "Resources/Nature"; if (!AssetDatabase.IsValidFolder(D)) AssetDatabase.CreateFolder(R + "Resources", "Nature"); var b = Mat("MAT_Ecorce").GetTexture("_Bruit");
        Material N(string nom, string shader, params string[] cles) { string f = $"{D}/{nom}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(f); if (!m) { m = new Material(Shader.Find(shader)); AssetDatabase.CreateAsset(m, f); } m.shader = Shader.Find(shader); m.shaderKeywords = cles; m.renderQueue = -1; m.SetTexture("_Bruit", b); EditorUtility.SetDirty(m); return m; }
        foreach (var m in new[] { N("Arbre", "Orc/Nature", "_N_ARBRE"), N("ArbreFondu", "Orc/Nature", "_N_ARBRE", "_N_FONDU") }) { m.SetVector("_C1", Hex("0E0C0B")); m.SetVector("_C2", Hex("5A5149")); }
        var r = N("Rocher", "Orc/Nature"); r.SetVector("_C1", Hex("1E2126")); r.SetVector("_C2", Hex("62666C")); r.SetTexture("_Grain", AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/T_Colosse_Grain.png"));
        var sol = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/T_Sol_Couleur.png"); N("Herbe", "Orc/Herbe").SetTexture("_BaseMap", sol); N("Feuille", "Orc/Herbe", "_H_FEUILLE"); N("Poussiere", "Orc/Poussiere"); N("Corbeau", "Orc/Nature", "_N_OISEAU"); N("Regard", "Orc/Poussiere", "_P_REGARD"); var gr = N("Gravier", "Orc/Nature", "_N_GRAVIER"); gr.SetVector("_C1", Hex("23262B")); gr.SetVector("_C2", Hex("5C5E62")); N("Braise", "Orc/Poussiere", "_P_BRAISE"); N("Ame", "Orc/Poussiere", "_P_AME"); var ciel = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/MAT_Ciel.mat"); ciel.SetTexture("_Globe", AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Rayon_Globe.png")); EditorUtility.SetDirty(ciel); AssetDatabase.SaveAssets();
    }
}
