#if DEVELOPMENT_BUILD
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// Test of the pause and of the options, played by a development build with a mouse and a keyboard of its own: unity-blademaster.exe -options folder. Orc > Livrer Windows > Livrer pour essayer.
/// He fights, Escape stops everything, every line of every page is clicked, the levels of the picture are photographed on the same still frame. resultat.txt says what failed. Nothing is saved, no sound.
/// With -pauses 150: only pauses, as many times. With -garder 1, then -garder 2: what one launch saves, the next one finds.
public class EssaiOptions : MonoBehaviour
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Demander() { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, "-options"), g = Array.IndexOf(a, "-garder"), p = Array.IndexOf(a, "-pauses"); if (i < 0) return; var e = new GameObject("Essai des options").AddComponent<EssaiOptions>(); e.dossier = a[i + 1]; e.StartCoroutine(p >= 0 ? e.Beaucoup(int.Parse(a[p + 1])) : g < 0 ? e.Tout() : e.Garder(a[g + 1] == "1")); }
    string dossier; readonly List<string> notes = new(); int rates; Mouse souris; Keyboard clavier; Vector2 ou;
    void Verifier(bool ok, string quoi) { notes.Add((ok ? "ok    " : "RATE  ") + quoi); if (!ok) rates++; }
    /// Never hangs: after two minutes it says where it was.
    IEnumerator Veiller() { yield return new WaitForSecondsRealtime(110); Verifier(false, $"trop long : ouvert {OptionsVue.Ouvert}, frappe {Orc.I.Frappe}, V {Orc.I.V:0.0}, vitesse du temps {Time.timeScale}, blanc {Arene.I.cam.clearFlags == CameraClearFlags.SolidColor}"); Finir(); }
    void Finir() { notes.Insert(0, $"{rates} rate(s) sur {notes.Count}, {Screen.width} x {Screen.height}, {SystemInfo.graphicsDeviceName}"); File.WriteAllLines(Path.Combine(dossier, "resultat.txt"), notes); Application.Quit(); }

    // ------------------------------------------------------------------ hands
    void Tenir(bool bas, params Key[] touches) { InputSystem.QueueStateEvent(souris, new MouseState { position = ou }.WithButton(MouseButton.Left, bas)); InputSystem.QueueStateEvent(clavier, new KeyboardState(touches)); }
    static IEnumerator Images(int n) { for (int i = 0; i < n; i++) yield return null; }
    IEnumerator Taper(Key t) { Tenir(false, t); yield return Images(3); Tenir(false); yield return Images(3); }
    /// In the units of the veil: 720 high, x from its left edge.
    IEnumerator Cliquer(float x, float y) { float k = Mathf.Min(Screen.height / 720f, Screen.width / 406f); ou = new(Screen.width - (366 - x) * k, Screen.height - y * k); Tenir(false); yield return Images(3); Tenir(true); yield return Images(3); Tenir(false); yield return Images(3); }
    static float Rang(int i) => 193 + 53 * i;
    IEnumerator Photo(string nom) { yield return new WaitForEndOfFrame(); var t = ScreenCapture.CaptureScreenshotAsTexture(); File.WriteAllBytes(Path.Combine(dossier, nom + ".png"), t.EncodeToPNG()); Destroy(t); }
    /// The game alone, 1920 x 1080, on the frame where it stands.
    IEnumerator Vue(string nom, Action<Color32[]> rendre = null)
    {
        var cam = Arene.I.cam; var rt = new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = UniversalRenderPipeline.asset.msaaSampleCount }; cam.targetTexture = rt; yield return Images(4); yield return new WaitForEndOfFrame(); var a = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(1920, 1080, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0); RenderTexture.active = a; cam.targetTexture = null; if (nom != null) File.WriteAllBytes(Path.Combine(dossier, nom + ".png"), t.EncodeToPNG()); rendre?.Invoke(t.GetPixels32()); Destroy(t); rt.Release(); Destroy(rt);
    }
    static (int pire, float moyenne) Ecart(Color32[] a, Color32[] b) { int p = 0; long s = 0; for (int i = 0; i < a.Length; i++) { int e = Mathf.Max(Mathf.Abs(a[i].r - b[i].r), Mathf.Abs(a[i].g - b[i].g), Mathf.Abs(a[i].b - b[i].b)); p = Mathf.Max(p, e); s += e; } return (p, (float)s / a.Length); }

    // ------------------------------------------------------------------ everything that has a place in the scene
    Dictionary<Transform, (Vector3, Quaternion)> Etat() => FindObjectsByType<Transform>().Where(t => t.name is not ("Options" or "Luminosite")).ToDictionary(t => t, t => (t.position, t.rotation));
    static bool Fini(Vector3 v) => float.IsFinite(v.x) && float.IsFinite(v.y) && float.IsFinite(v.z);
    void Sain(string quand) { var l = FindObjectsByType<Transform>().Where(t => !Fini(t.position) || !float.IsFinite(t.rotation.x)).Select(t => t.name).Distinct().Take(5).ToArray(); Verifier(l.Length == 0 && Fini(Arene.I.cam.transform.position), $"aucune position invalide {quand} {string.Join(", ", l)}"); }

    IEnumerator Pret()
    {
        Application.runInBackground = true; InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus; foreach (var d in InputSystem.devices.ToArray()) if (d is Mouse or Keyboard) InputSystem.DisableDevice(d); souris = InputSystem.AddDevice<Mouse>("Essai souris"); clavier = InputSystem.AddDevice<Keyboard>("Essai clavier"); ou = new(Screen.width * .4f, Screen.height * .5f);
        yield return null; while (Chargement.EnCours) yield return null; yield return Images(30);
    }
    IEnumerator Garder(bool premier)
    {
        yield return Pret(); if (premier) { Options.Regler("msaa", 1); Options.Regler("fps", 0); Options.Son = true; Verifier(Options.Ecrire() == "msaa:1,fps:0", "deux reglages gardes, pas le son : " + Options.Ecrire()); } else { Verifier(Options.Lire("msaa") == 1 && !Options.Fps && UniversalRenderPipeline.asset.msaaSampleCount == 2, "retrouves au lancement suivant"); Verifier(!Options.Son && AudioListener.volume == 0, "muet au lancement"); PlayerPrefs.DeleteKey("options"); PlayerPrefs.Save(); }
        AudioListener.volume = 0; Finir();
    }
    /// Pauses at any moment of the fight. One asked for on the white picture comes a little later: that is told.
    IEnumerator Marteler(int fois)
    {
        for (int i = 0; i < fois; i++)
        {
            float fin = Time.unscaledTime + UnityEngine.Random.Range(.05f, .5f); while (Time.unscaledTime < fin) { Tenir(true, Key.W); yield return null; }
            float v = Orc.I.V; yield return Taper(Key.Escape); int n = 0; for (; n < 200 && !OptionsVue.Ouvert; n++) yield return null; if (n > 0) notes.Add($"      pause {i} venue {n} images plus tard, V {v:0.0} puis {Orc.I.V:0.0}"); if (!OptionsVue.Ouvert) { Verifier(false, $"pause {i} jamais ouverte, V {v:0.0} puis {Orc.I.V:0.0}"); yield break; }
            yield return Taper(Key.Escape); for (n = 0; n < 200 && OptionsVue.Ouvert; n++) yield return null; if (OptionsVue.Ouvert) { Verifier(false, $"pause {i} jamais fermee"); yield break; }
        }
    }
    IEnumerator Beaucoup(int fois) { StartCoroutine(Veiller()); yield return Pret(); Options.Essai(); Arene.I.Peupler(30); yield return Marteler(fois); Verifier(!OptionsVue.Ouvert, fois + " pauses"); Sain("apres"); Finir(); }
    IEnumerator Tout()
    {
        StartCoroutine(Veiller()); yield return Pret(); var u = UniversalRenderPipeline.asset; Options.Essai();
        // values
        Verifier(Options.Niveau == 3, "au depart : tres eleve"); Verifier(u.msaaSampleCount == 4 && u.mainLightShadowmapResolution == 4096 && u.shadowDistance == 24 && u.renderScale == 1 && Options.Vegetation == 1 && Options.Monstres == 0 && BrumeVolume.finesse == 1 && Reflet.lignes == 720 && Options.Musique == 1 && Options.Effets == 1 && Options.Ambiance == 1, "tres eleve : les valeurs d'avant les options");
        Options.Prendre(0); Verifier(Options.Niveau == 0 && u.msaaSampleCount == 1 && u.renderScale < .7f, "faible"); Options.Regler("brume", 3); Verifier(Options.Niveau == -1, "une ligne changee : personnalise"); string garde = Options.Ecrire(); Options.Relire(garde); Verifier(Options.Ecrire() == garde, "ecrire puis relire : " + garde); Options.Relire("msaa:99,zzz:1,ombres,brume:-3,son:1,:,"); Verifier(Options.Niveau == 3 && !Options.Son, "texte abime ignore"); Options.Essai();

        // a fight, then Escape in the middle of it
        Arene.I.Peupler(30); for (int i = 0; i < Ecorce.Tous.Count; i++) Ecorce.Tous[i].Placer(Orc.I.transform.position + Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * (3 + i * .2f));
        Tenir(true, Key.Digit1); yield return Images(4); for (float t = 0; t < 4; t += Time.deltaTime) { Tenir(true, t is > 1 and < 1.2f ? Key.Digit5 : t is > 2.6f and < 2.8f ? Key.Digit4 : Key.W); yield return null; }
        Tenir(false, Key.Escape); yield return Images(3); Tenir(false); yield return Images(2); Verifier(OptionsVue.Ouvert, "Echap ouvre la pause"); if (!OptionsVue.Ouvert) { Finir(); yield break; }
        var avant = Etat(); float temps = Time.time, v = Orc.I.V; yield return new WaitForSecondsRealtime(1); var apres = Etat(); var bouges = avant.Where(x => x.Key && apres.TryGetValue(x.Key, out var y) && y != x.Value).Select(x => x.Key.name).Distinct().Take(6).ToArray(); Verifier(bouges.Length == 0 && Time.time == temps && Orc.I.V == v, $"rien ne bouge pendant une seconde ({avant.Count} objets) {string.Join(", ", bouges)}"); Sain("pendant la pause");

        // the levels, on this very frame
        Arene.I.cam.GetUniversalAdditionalCameraData().dithering = false; Color32[] reference = null, encore = null, autre = null; yield return Vue("niveau_3", p => reference = p); yield return Photo("bandeau_3"); yield return Vue(null, p => encore = p); var e0 = Ecart(reference, encore); Verifier(e0.pire <= 1, $"meme image deux fois : ecart {e0}");
        for (int q = 0; q < 3; q++) { yield return Cliquer(40 + 83 * q, 158); Verifier(Options.Niveau == q, "clic sur " + Options.NIVEAUX[q]); yield return Vue("niveau_" + q, p => autre = p); var e1 = Ecart(reference, autre); Verifier(e1.moyenne < 12, $"{Options.NIVEAUX[q]} montre la meme scene que tres eleve : ecart {e1}"); yield return Photo("bandeau_" + q); }
        yield return Cliquer(300, 158); yield return Vue(null, p => encore = p); e0 = Ecart(reference, encore); Verifier(Options.Niveau == 3 && e0.pire <= 4 && e0.moyenne < 1e-4f, $"retour a tres eleve : ecart {e0}");
        var l0 = Options.PAGES[0].lignes; for (int i = 0; i < l0.Length; i++) { Options.Regler(l0[i].id, 0); yield return Vue("seul_" + l0[i].id, p => autre = p); notes.Add($"      {l0[i].id} seul au plus bas : {Ecart(reference, autre)}"); Options.Prendre(3); }

        // every line of every page
        for (int page = 0; page < Options.PAGES.Length; page++)
        {
            if (page > 0) { Tenir(false, Key.Tab); yield return Images(3); Tenir(false); yield return Images(3); } var L = Options.PAGES[page].lignes; yield return Photo("page_" + page);
            for (int i = 0; i < L.Length; i++)
            {
                var r = L[i]; int d = r.v; if (r.genre == Options.Genre.Curseur) { yield return Cliquer(6, Rang(i) + 38); bool bas = r.v == 0; yield return Cliquer(320, Rang(i) + 38); Verifier(bas && r.v == r.Max, $"{r.nom} : du plus bas au plus haut"); Options.Regler(r.id, d); }
                else if (r.genre == Options.Genre.Case) { yield return Cliquer(100, Rang(i) + 26); bool change = r.v == 1 - d; yield return Cliquer(315, Rang(i) + 26); Verifier(change && r.v == d, $"{r.nom} : cochee, decochee"); }
                else if (r.genre == Options.Genre.Action) { yield return Cliquer(200, Rang(i) + 26); bool ouvre = Raccourcis.Regle; yield return Photo("touches"); yield return Taper(Key.Escape); Verifier(ouvre && !Raccourcis.Regle && OptionsVue.Ouvert, $"{r.nom} : s'ouvre, Echap revient au menu"); }
            }
        }
        // the keyboard alone
        yield return Taper(Key.Tab); yield return Taper(Key.DownArrow); yield return Taper(Key.LeftArrow); Verifier(Options.Lire("echelle") == 2, "au clavier : une ligne, un cran de moins"); yield return Taper(Key.RightArrow); Verifier(Options.Niveau == 3, "et un de plus");
        // the text sizes
        Options.Regler("texte", 2); yield return Images(2); yield return Photo("texte_grand"); Options.Regler("texte", 0); yield return Images(2); yield return Photo("texte_petit"); Options.Regler("texte", 1);
        foreach (int x in new[] { 0, 4 }) { Options.Regler("lum", x); yield return Vue("luminosite_" + x); } Options.Regler("lum", 2); yield return Vue(null, p => encore = p); e0 = Ecart(reference, encore); Verifier(e0.pire <= 4 && e0.moyenne < 1e-4f, $"luminosite revenue a 100 % : ecart {e0}");
        // the window: another size, then no answer but Escape
        var f = Options.Fenetre; yield return Taper(Key.Tab); yield return Cliquer(315, Rang(1) + 26); int voulu = Options.Lire("res"); yield return new WaitForSecondsRealtime(1.2f); bool autreTaille = (Screen.width, Screen.height) != (f.l, f.h); yield return Photo("confirmer"); yield return Taper(Key.Escape); yield return new WaitForSecondsRealtime(.5f); Verifier(autreTaille && OptionsVue.Ouvert && (Screen.width, Screen.height) == (f.l, f.h), $"resolution essayee puis annulee : {f}, {Options.Fenetre}");
        // back to the first settings takes two clicks
        Options.Prendre(1); yield return Cliquer(163, 688); bool pasEncore = Options.Niveau == 1; yield return Cliquer(163, 688); Verifier(pasEncore && Options.Niveau == 3, "reglages d'origine : en deux clics"); Options.Essai();

        // the game goes on
        int coup = Orc.I.CoupActuel; bool frappait = Orc.I.Frappe; yield return Cliquer(20, 688); yield return Images(3); Verifier(!OptionsVue.Ouvert && Time.timeScale > 0, "Reprendre"); yield return new WaitForSecondsRealtime(3); Verifier(!Orc.I.Frappe, $"le clic de Reprendre n'est pas un coup (frappait : {frappait} {coup})"); Sain("apres la pause"); Verifier(Vector3.Distance(Arene.I.cam.transform.position, Orc.I.transform.position) < 40, "camera derriere l'orc");
        Vector3 la = Orc.I.transform.position; for (float t = 0; t < 1; t += Time.deltaTime) { Tenir(false, Key.W); yield return null; } Tenir(false); Verifier(Vector3.Distance(la, Orc.I.transform.position) > 1.5f, "il marche"); yield return Photo("apres");

        // Escape on the white picture of the third blow, then with it held back; twenty times at any moment
        foreach (bool reduit in new[] { false, true })
        {
            Options.Regler("flashs", reduit ? 1 : 0); while (Orc.I.Frappe) yield return null; float garde0 = Time.time; Tenir(true); while (!(Orc.I.CoupActuel == 2 && Orc.I.V >= 56.05f && Orc.I.Frappe) && Time.time < garde0 + 6) yield return null; bool blanc = false; Tenir(false, Key.Escape); while (!OptionsVue.Ouvert) { blanc |= Arene.I.cam.clearFlags == CameraClearFlags.SolidColor; yield return null; } Tenir(false); yield return Images(3);
            Verifier(Arene.I.cam.clearFlags == CameraClearFlags.Skybox && blanc != reduit && (!reduit || !FindObjectsByType<MeshRenderer>().Any(r => r.enabled && r.name == "X4_Choc")), $"pause au moment de l'eclair, rayons noirs caches {!reduit || !FindObjectsByType<MeshRenderer>().Any(r => r.enabled && r.name == "X4_Choc")}, V {Orc.I.V:0.0}, flashs reduits {reduit}, blanc vu {blanc}"); yield return Vue("eclair_" + (reduit ? "reduit" : "normal")); yield return Taper(Key.Escape); yield return Images(5);
        }
        Options.Essai(); yield return Marteler(20);
        Verifier(!OptionsVue.Ouvert, "vingt pauses de suite en combattant"); Tenir(false); while (Orc.I.Frappe) yield return null; yield return new WaitForSecondsRealtime(1); Sain("apres vingt pauses"); Verifier(Mathf.Approximately(Time.timeScale, 1), $"le temps est revenu a sa vitesse : {Time.timeScale}"); Finir();
    }
}
#endif
