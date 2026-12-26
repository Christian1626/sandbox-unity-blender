#if UNITY_EDITOR_WIN
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;

/// Windows game, 64 bits. "Livrer" is the one to play; "Livrer pour mesurer" also counts the time of the graphics card, for unity-blademaster.exe -mesure result.txt (see Mesure.cs); "Livrer pour essayer" can test its own options, for -options folder (see EssaiOptions.cs).
public static class LivrerWindows
{
    [MenuItem("Orc/Livrer Windows/Livrer")] public static void Jeu() => Faire("Builds/Windows", false);
    [MenuItem("Orc/Livrer Windows/Livrer pour mesurer")] public static void Mesurer() => Faire("Builds/Mesure", true);
    [MenuItem("Orc/Livrer Windows/Livrer pour essayer")] public static void Essayer() => Faire("Builds/Essai", false, BuildOptions.Development);
    static void Faire(string dossier, bool temps, BuildOptions options = BuildOptions.None)
    {
        bool avant = PlayerSettings.enableFrameTimingStats; PlayerSettings.enableFrameTimingStats = temps;
        try
        {
            var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { "Assets/Orc/Arene.unity" }, locationPathName = dossier + "/unity-blademaster.exe", target = BuildTarget.StandaloneWindows64, options = options });
            var s = $"LIVRER {r.summary.result} erreurs {r.summary.totalErrors} taille {r.summary.totalSize / 1048576} Mo en {r.summary.totalTime}"; UnityEngine.Debug.Log(s); File.WriteAllText(dossier + "/livraison.txt", s);
        }
        finally { PlayerSettings.enableFrameTimingStats = avant; }
    }
}
#endif
