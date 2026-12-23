#if UNITY_EDITOR_OSX                                                     // the Mac build module does not exist in the Windows editor
using System;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.OSXStandalone;

/// Mac app, Intel and Apple Silicon in one. Command line: -executeMethod Livrer.Mac, folder in SORTIE.
public static class Livrer
{
    public static void Mac()
    {
        PlayerSettings.companyName = PlayerSettings.productName = "Blademaster"; PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Standalone, "com.blademaster.jeu");
        UserBuildSettings.architecture = OSArchitecture.x64ARM64;
        var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { "Assets/Orc/Arene.unity" }, locationPathName = Environment.GetEnvironmentVariable("SORTIE") + "/Blademaster.app", target = BuildTarget.StandaloneOSX });
        UnityEngine.Debug.Log($"LIVRER {r.summary.result} erreurs {r.summary.totalErrors} taille {r.summary.totalSize / 1048576} Mo en {r.summary.totalTime}");
        EditorApplication.Exit(r.summary.result == BuildResult.Succeeded ? 0 : 1);
    }
}
#endif
