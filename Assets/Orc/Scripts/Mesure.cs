using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using static System.FormattableString;

/// Speed test played by the game itself, so that two versions can be compared on a real build: unity-blademaster.exe -mesure result.txt [-foules 10,50,100,100c] [-qualite 0 to 3]. See savoir-faire/performances.md.
/// For each crowd the husks close in on an orc who does nothing, always from the same places; with a "c" he fights without a pause and casts all his spells: look at the worst pictures there. Drawn in 2560 x 1440 whatever the window. Times of the graphics card need "Frame Timing Stats" in the player settings.
[DefaultExecutionOrder(-1000)]
public class Mesure : MonoBehaviour
{
    const float ATTENTE = 5, DUREE = 4, COMBAT = 24; string fichier; string[] foules; bool Combat => foules[k].EndsWith("c"); float sort; int k = -1; float t; bool compte; RenderTexture image; int gc0, tour; readonly FrameTiming[] ft = new FrameTiming[1]; readonly List<double> images = new(), carte = new(), fil = new(), dessin = new(); readonly List<string> notes = new();

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Demander() { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, "-mesure"), j = Array.IndexOf(a, "-foules"), q = Array.IndexOf(a, "-qualite"); if (!Application.isEditor && i >= 0 && i + 1 < a.Length) Lancer(a[i + 1], j >= 0 ? a[j + 1] : "10,50,100,100c", q >= 0 ? int.Parse(a[q + 1]) : 3); }
    public static void Lancer(string fichier, string foules = "10,50,100,100c", int qualite = 3)
    {
        Options.Essai(qualite); var m = new GameObject("Mesure").AddComponent<Mesure>(); m.fichier = fichier; m.foules = foules.Split(','); m.image = new RenderTexture(2560, 1440, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = UniversalRenderPipeline.asset.msaaSampleCount };
        Application.runInBackground = true; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; AudioListener.volume = 0; Orc.I.pilote = true; Arene.I.cam.targetTexture = m.image; m.Suivante();
    }
    void Suivante()
    {
        t = 0; compte = false; if (++k >= foules.Length) { Finir(); return; } UnityEngine.Random.InitState(7); Arene.I.Peupler(int.Parse(foules[k].TrimEnd('c')));
        for (int i = 0; i < Ecorce.Tous.Count; i++) Ecorce.Tous[i].Placer(Orc.I.transform.position + Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * (4 + i * .17f));
    }
    void Update()
    {
        if (k >= foules.Length) return; if (Combat) { Orc.I.tenuPilote = true; if ((sort += Time.deltaTime) > 1.6f) { sort = 0; Orc.I.sorts.touche = tour++ % 8 + 1; } } t += Time.unscaledDeltaTime; FrameTimingManager.CaptureFrameTimings();
        if (!compte) { if (t < ATTENTE) return; compte = true; t = 0; gc0 = GC.CollectionCount(0); images.Clear(); carte.Clear(); fil.Clear(); dessin.Clear(); return; }
        images.Add(Time.unscaledDeltaTime * 1000); if (FrameTimingManager.GetLatestTimings(1, ft) > 0) { if (ft[0].gpuFrameTime > 0) carte.Add(ft[0].gpuFrameTime); fil.Add(ft[0].cpuMainThreadFrameTime); dessin.Add(ft[0].cpuRenderThreadFrameTime); } if (t < (Combat ? COMBAT : DUREE)) return;
        static double Q(List<double> l, double p) { if (l.Count == 0) return 0; var o = l.OrderBy(x => x).ToList(); return o[(int)(p * (o.Count - 1))]; }
        notes.Add(Invariant($"{foules[k],4} monstres | {images.Count / t,4:0} fps | image {Q(images, .5):0.00} ms, 99 % sous {Q(images, .99):0.00}, pire {Q(images, 1):0.0}, {images.Count(x => x > 25)} au-dela de 25 ms | carte {Q(carte, .5):0.00} | processeur {Q(fil, .5):0.00} | fil de dessin {Q(dessin, .5):0.00} | memoire nettoyee {GC.CollectionCount(0) - gc0} fois")); Orc.I.tenuPilote = false; Suivante();
    }
    void Finir()
    {
        notes.Insert(0, $"{(Application.isEditor ? "editeur" : Debug.isDebugBuild ? "build de developpement" : "build")}, {(IL2CPP ? "IL2CPP" : "Mono")}, {SystemInfo.graphicsDeviceName} ({SystemInfo.graphicsDeviceType}), {SystemInfo.processorType}, 2560 x 1440, qualite {Options.Niveau}"); File.WriteAllLines(fichier, notes);
        Arene.I.cam.targetTexture = null; Orc.I.pilote = false; Destroy(gameObject); if (!Application.isEditor) Application.Quit();
    }
#if ENABLE_IL2CPP
    const bool IL2CPP = true;
#else
    const bool IL2CPP = false;
#endif
}
