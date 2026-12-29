using System;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// Every setting of the player: its name, what it may be, what it does. Kept from one launch to the next, like the keys of the spells; the sound is not: every launch starts silent. OptionsVue shows them and stops the game meanwhile.
/// The best level of the picture changes nothing to what was drawn before there were any options. The rest of the game reads the plain values below, each in one place.
public static class Options
{
    public enum Genre { Curseur, Case, Fleches, Action }
    public class Reglage
    {
        public string id, nom, aide; public string[] choix; public Genre genre; public int origine, v; public bool garde = true;
        /// For the lines of the picture only: what each of the four levels sets.
        public int[] niveaux;
        public int Max => Mathf.Max(0, choix.Length - 1);
    }
    static Reglage R(Genre g, string id, string nom, int origine, string aide, params string[] choix) => new() { genre = g, id = id, nom = nom, origine = origine, v = origine, aide = aide, choix = choix };
    static Reglage Coche(string id, string nom, bool origine, string aide) => R(Genre.Case, id, nom, origine ? 1 : 0, aide, "Non", "Oui");
    static Reglage Force(string id, string nom, string aide) => R(Genre.Curseur, id, nom, 10, aide, Enumerable.Range(0, 11).Select(i => $"{i * 10} %").ToArray());
    static Reglage Image(string id, string nom, string aide, int[] niveaux, params string[] choix) { var r = R(Genre.Curseur, id, nom, niveaux[3], aide, choix); r.niveaux = niveaux; return r; }
    static readonly int[] TOUS = { 0, 1, 2, 3 }; static readonly string[] MASC = { "Faible", "Moyen", "Élevé", "Très élevé" }, FEM = { "Faible", "Moyenne", "Élevée", "Très élevée" }, FEMS = { "Faibles", "Moyennes", "Élevées", "Très élevées" }, MASCS = { "Faibles", "Moyens", "Élevés", "Très élevés" };
    public static readonly string[] NIVEAUX = MASC;

    public static readonly (string nom, Reglage[] lignes)[] PAGES =
    {
        ("Image", new[] {
            Image("echelle", "Échelle de rendu", "Part de l'écran vraiment calculée. Sous 100 %, la carte graphique agrandit l'image.", new[] { 1, 2, 3, 3 }, "59 %", "67 %", "77 %", "100 %"),
            Image("msaa", "Anticrénelage", "Adoucit les bords en escalier de la lame, des bois et des cheveux.", new[] { 0, 1, 1, 2 }, "Non", "2×", "4×", "8×"),
            Image("ombres", "Ombres", "Finesse et portée des ombres de la lune.", TOUS, FEMS),
            Image("brume", "Brume", "Finesse de la brume et de ses rayons de lune.", TOUS, FEM),
            Image("reflets", "Reflets du lac", "Finesse du miroir de l'eau noire, qui redessine toute la scène.", TOUS, MASCS),
            Image("lumieres", "Lumières des sorts", "Combien de coups et de sorts éclairent le décor en même temps.", TOUS, FEMS),
            Image("vegetation", "Herbe et feuilles", "Quantité d'herbe, de feuilles et de poussière dans l'air.", TOUS, FEM),
            Image("monstres", "Détail des monstres", "Finesse des monstres quand ils sont loin ou nombreux.", TOUS, MASC) }),
        ("Écran", new[] {
            R(Genre.Fleches, "mode", "Affichage", 0, "Sans bordure, on passe à une autre fenêtre sans attendre.", "Plein écran", "Sans bordure", "Fenêtre"),
            R(Genre.Fleches, "res", "Résolution", 0, "Un changement se confirme en 15 secondes, sinon il s'annule.", "–"),
            Coche("vsync", "Synchro verticale", false, "Supprime les images déchirées, au prix d'un léger retard."),
            R(Genre.Curseur, "limite", "Limite d'images", 2, "Au-delà de la fréquence de l'écran, la carte travaille pour des images qu'on ne voit pas.", "60", "120", "Écran", "Sans"),
            R(Genre.Curseur, "lum", "Luminosité", 2, "Pour un écran trop sombre ou une pièce trop claire.", "80 %", "90 %", "100 %", "110 %", "120 %"),
            Coche("fps", "Afficher les FPS", false, "En haut à gauche pendant le jeu. Dans ce menu, ils se voient toujours.") }),
        ("Son", new[] {
            Coche("son", "Son du jeu (L)", false, "Coupé à chaque lancement : c'est toi qui le remets."),
            Force("general", "Général", "Tout le son du jeu."), Force("musique", "Musique de combat", "Les tambours, qui montent avec les morts."),
            Force("effets", "Coups et sorts", "Lame, sorts, impacts, voix et pas."), Force("ambiance", "Ambiance des lieux", "Eau, vent, bois : un fond par lieu.") }),
        ("Confort", new[] {
            R(Genre.Curseur, "secousses", "Secousses de caméra", 2, "Force du tremblement sur les gros coups.", "Non", "Faibles", "Normales"),
            R(Genre.Fleches, "boss", "Caméra du gardien (C)", 0, "Libre : la même que partout. Reculée : de loin, tout son corps dans l'image.", "Libre", "Reculée"),
            Coche("flashs", "Flashs réduits", false, "Retire l'éclair blanc qui remplit l'écran au troisième coup."),
            Coche("ralentis", "Ralentis des coups", true, "Le temps qui se retient un instant à l'impact."),
            R(Genre.Curseur, "texte", "Taille des textes", 1, "Menu, touches, vie et sorts.", "Petite", "Normale", "Grande"),
            Coche("rappel", "Rappel des touches", false, "La liste des touches, en haut à droite.") }),
        ("Touches", new[] {
            R(Genre.Curseur, "souris", "Vitesse de la souris", 1, "Pour tourner la vue.", "Lente", "Normale", "Rapide"),
            Coche("inverse", "Axe vertical inversé", false, "Pousser la souris fait descendre la vue."),
            R(Genre.Action, "sorts", "Touches des sorts (K)", 0, "Souris sur un sort, puis sa nouvelle touche.", "Changer") }),
    };
    static readonly Reglage[] LISTE = PAGES.SelectMany(p => p.lignes).ToArray(), IMAGE = PAGES[0].lignes;

    // ------------------------------------------------------------------ what the game reads
    /// Flashs: true when they are held back.
    public static bool Fps { get; private set; } public static bool Rappel { get; private set; } public static bool Flashs { get; private set; } public static bool Ralentis { get; private set; } = true; public static bool Inverse { get; private set; } public static bool Reculee { get; private set; }
    public static float Secousses { get; private set; } = 1; public static float Souris { get; private set; } = 1; public static float Texte { get; private set; } = 1; public static float Musique { get; private set; } = 1; public static float Effets { get; private set; } = 1; public static float Ambiance { get; private set; } = 1;
    /// Share of the grass, leaves and dust; how much sooner the husks lose triangles; how many copies of the same effect may shed light at once.
    public static float Vegetation { get; private set; } = 1; public static float Monstres { get; private set; } public static int Lumieres { get; private set; } = 999;
    /// Height of the screen in the units of what is written on it: 1080, less when the texts are larger.
    public static float Haut => 1080 / Texte;
    public static bool Son { get => Lire("son") > 0; set => Regler("son", value ? 1 : 0); }

    // ------------------------------------------------------------------ values
    const string CASE = "options"; static bool essai;
    public static Reglage Trouver(string id) => Array.Find(LISTE, r => r.id == id);
    public static int Lire(string id) => Trouver(id).v;
    public static void Regler(string id, int v) { var r = Trouver(id); v = Mathf.Clamp(v, 0, r.Max); if (r.v == v) return; r.v = v; Appliquer(); Garder(); }
    /// The level that the lines of the picture make up, -1 when they match none.
    public static int Niveau { get { for (int k = 3; k >= 0; k--) if (IMAGE.All(r => r.v == r.niveaux[k])) return k; return -1; } }
    /// The same between two levels, from 0 to 3: for the gauge.
    public static float Moyenne => Niveau >= 0 ? Niveau : (float)IMAGE.Average(r => Mathf.Min(3, r.v));
    public static void Prendre(int niveau) { foreach (var r in IMAGE) r.v = r.niveaux[niveau]; Appliquer(); Garder(); }
    /// Back to the first settings; the window and the sound stay as they are.
    public static void Origine() { foreach (var r in LISTE) if (r.garde) r.v = r.origine; Appliquer(); Garder(); }
    /// For the benches: the first settings, or one level of the picture, without frame limit and without touching what the player has saved.
    public static void Essai(int niveau = 3) { essai = true; foreach (var r in LISTE) r.v = r.origine; Trouver("limite").v = 3; Prendre(niveau); }

    /// Only what differs from the first settings is written: the others follow if those change one day.
    public static string Ecrire() => string.Join(",", LISTE.Where(r => r.garde && r.v != r.origine).Select(r => $"{r.id}:{r.v}"));
    /// What makes no sense is left out: another version, a damaged text.
    public static void Relire(string s) { foreach (var r in LISTE) r.v = r.origine; foreach (var m in s.Split(',')) { var x = m.Split(':'); if (x.Length == 2 && Trouver(x[0]) is { garde: true } r && int.TryParse(x[1], out int v) && v >= 0 && v <= r.Max) r.v = v; } }
    static void Garder() { if (essai) return; PlayerPrefs.SetString(CASE, Ecrire()); PlayerPrefs.Save(); }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Lancer()
    {
        essai = false; asset = null; clarte = null; foreach (var id in new[] { "mode", "res", "son", "sorts" }) Trouver(id).garde = false; Relire(PlayerPrefs.GetString(CASE)); Application.quitting -= Rendre; Application.quitting += Rendre; Appliquer();
    }

    // ------------------------------------------------------------------ what they do
    static readonly float[] ECHELLES = { .59f, .67f, .77f, 1 }; static readonly (int carte, float portee)[] OMBRES = { (1024, 16), (2048, 20), (4096, 22), (4096, 24) };
    static UniversalRenderPipelineAsset asset; static int msaa0, carte0; static float portee0; static Volume clarte; static ColorAdjustments teinte; static float expo0;
    static bool Apple => SystemInfo.graphicsDeviceType == GraphicsDeviceType.Metal;
    /// The picture is drawn smaller, then enlarged: by MetalFX on Apple cards, by FSR 1 on all the others; what is written on it keeps every pixel. F goes from one to the other.
    public static bool Allege => UniversalRenderPipeline.asset.renderScale < 1;
    public static string Agrandisseur => Apple ? "MetalFX" : "FSR";
    public static void Alleger() => Regler("echelle", Lire("echelle") < 3 ? 3 : 2);

    /// Every value goes where it is used. Called again once the scene is there, for what lives in it.
    public static void Appliquer()
    {
        bool B(string id) => Lire(id) > 0; float Dose(string id) { float x = Lire(id) / 10f; return x * x; }      // the ear hears half of it at a quarter
        Fps = B("fps"); Rappel = B("rappel"); Flashs = B("flashs"); Ralentis = B("ralentis"); Inverse = B("inverse"); Reculee = B("boss"); Secousses = Lire("secousses") / 2f; Souris = new[] { .6f, 1, 1.6f }[Lire("souris")]; Texte = new[] { .85f, 1, 1.2f }[Lire("texte")];
        Musique = Dose("musique"); Effets = Dose("effets"); Ambiance = Dose("ambiance"); AudioListener.volume = Son ? Dose("general") : 0;
        Vegetation = new[] { .35f, .6f, .8f, 1 }[Lire("vegetation")]; Monstres = new[] { .9f, .6f, .3f, 0 }[Lire("monstres")]; Lumieres = new[] { 1, 2, 4, 999 }[Lire("lumieres")]; if (Arene.I) Arene.I.Affiner();
        BrumeVolume.finesse = new[] { .5f, 2 / 3f, 5 / 6f, 1 }[Lire("brume")]; Reflet.lignes = new[] { 240, 360, 540, 720 }[Lire("reflets")];
        QualitySettings.vSyncCount = B("vsync") ? 1 : 0; Application.targetFrameRate = Lire("limite") switch { 0 => 60, 1 => 120, 2 => Frequence, _ => -1 }; Trouver("limite").choix[2] = $"{Frequence} (écran)";
        if (!asset) { asset = UniversalRenderPipeline.asset; if (!asset) return; msaa0 = asset.msaaSampleCount; carte0 = asset.mainLightShadowmapResolution; portee0 = asset.shadowDistance; }
        asset.msaaSampleCount = 1 << Lire("msaa"); var o = OMBRES[Lire("ombres")]; asset.mainLightShadowmapResolution = o.carte; asset.shadowDistance = o.portee; Agrandir(ECHELLES[Lire("echelle")]); Eclaircir(Lire("lum") * .1f + .8f);
    }
    static int Frequence => Mathf.Max(30, Mathf.RoundToInt((float)Screen.currentResolution.refreshRateRatio.value));
    /// The asset alone is not enough: the upscaler is chosen once, when the pipeline is made. Before the first picture there is none, and this waits for the next call.
    static void Agrandir(float e)
    {
        if (asset.renderScale == e || RenderPipelineManager.currentPipeline is not UniversalRenderPipeline u) return; asset.renderScale = u.SetUpscaler(e >= 1 ? "unity.auto" : Apple ? "apple.metalfx-spatial" : "amd.fsr1") ? e : 1;
    }
    /// Over the exposure of the scene, only when it is asked for.
    static void Eclaircir(float x)
    {
        bool neutre = Mathf.Abs(x - 1) < .01f; if (!clarte) { if (neutre || !Arene.I) return; foreach (var s in UnityEngine.Object.FindObjectsByType<Volume>()) if (s.sharedProfile && s.sharedProfile.TryGet<ColorAdjustments>(out var c)) expo0 = c.postExposure.value; clarte = new GameObject("Luminosite").AddComponent<Volume>(); clarte.isGlobal = true; clarte.priority = 100; clarte.sharedProfile = ScriptableObject.CreateInstance<VolumeProfile>(); teinte = clarte.sharedProfile.Add<ColorAdjustments>(); }
        clarte.enabled = !neutre; teinte.postExposure.Override(expo0 + 2.2f * Mathf.Log(x, 2));
    }
    /// The render asset outlives the game in the editor.
    public static void Rendre() { if (!asset) return; asset.msaaSampleCount = msaa0; asset.mainLightShadowmapResolution = carte0; asset.shadowDistance = portee0; Agrandir(1); asset = null; }

    // ------------------------------------------------------------------ the window, which Unity itself remembers
    static readonly FullScreenMode[] MODES = { FullScreenMode.ExclusiveFullScreen, FullScreenMode.FullScreenWindow, FullScreenMode.Windowed }; static (int l, int h)[] tailles = Array.Empty<(int, int)>();
    public static (int l, int h, FullScreenMode mode) Fenetre => (Screen.width, Screen.height, Screen.fullScreenMode);
    /// What the window is now, in the two lines that show it.
    public static void RelireEcran()
    {
        var ici = (Screen.width, Screen.height); tailles = Screen.resolutions.Select(r => (r.width, r.height)).Where(t => t.width >= 1024).Append(ici).Distinct().OrderBy(t => t.Item1).ThenBy(t => t.Item2).ToArray(); var r = Trouver("res"); r.choix = tailles.Select(t => $"{t.l} × {t.h}").ToArray(); r.v = Array.IndexOf(tailles, ici); Trouver("mode").v = Mathf.Max(0, Array.IndexOf(MODES, Screen.fullScreenMode));
    }
    /// Makes the window what the two lines say.
    public static void Afficher() { var t = tailles[Lire("res")]; Remettre((t.l, t.h, MODES[Lire("mode")])); }
    public static void Remettre((int l, int h, FullScreenMode mode) f) => Screen.SetResolution(f.l, f.h, f.mode);
}
