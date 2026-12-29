#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

/// Test bench: plays a scripted sequence at a fixed 60 frames per second in 1920 x 1080, saves chosen frames in a new folder and times every frame. Started from the editor, never by the game.
[DefaultExecutionOrder(-1000)]
public class Essai : MonoBehaviour
{
    static Essai courant; static float fixe; static InputSettings.BackgroundBehavior fond; static InputSettings.EditorInputBehaviorInPlayMode vue; string dossier, sequence, note; float[] images; int n = -1, prochaine; bool aPrendre; float dtVu; Vector3 avant; RenderTexture rt; Texture2D tx, un; readonly List<string> notes = new(); readonly List<(int n, float bas, float force)> lame = new(); Traine traine; readonly List<(int n, float tour, float corps)> gestes = new(); Quaternion lameAvant; Transform[] os; readonly List<(float t, float V, double ms, float dt)> durees = new(); readonly List<(int n, double ms, int gc, double coupe)> pires = new(); int gc; double coupe; readonly System.Diagnostics.Stopwatch chrono = new();

    Orbe tir; bool esquive, lance; int vues, caches, gros, frappent;
    public static void Lancer(string sequence, string dossier, string images, bool cadreVideo)
    {
        var x2 = sequence.Split('@'); sequence = x2[0]; if (x2.Length > 1) { Orc.I.Grandeur = float.Parse(x2[1], System.Globalization.CultureInfo.InvariantCulture) / Orc.HAUT; Orc.I.Grandir(99); }      // "combo@0.75": the same at another size, in metres, the husks that much closer
        if (Partie.I) { if (Partie.En != sequence.StartsWith("lac")) Partie.Basculer(); else if (Partie.En) Partie.I.Recommencer(); }      // "lac…": a run of act 1; all the others: the free game
        var e = courant = new GameObject("Essai").AddComponent<Essai>(); e.dossier = dossier; e.sequence = sequence; e.images = images.Split(',').Select(x => float.Parse(x, System.Globalization.CultureInfo.InvariantCulture)).ToArray();
        e.rt = new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; e.tx = new Texture2D(1920, 1080, TextureFormat.RGB24, false); e.un = new Texture2D(1, 1, TextureFormat.RGB24, false); Arene.I.cam.targetTexture = e.rt;
        Raccourcis.Origine(); Options.Essai(); AudioListener.volume = 0; if (Acte1.I) Acte1.I.Reveiller();                                                               // silent: tests run while someone works on this computer
        Application.runInBackground = true; fond = InputSystem.settings.backgroundBehavior; vue = InputSystem.settings.editorInputBehaviorInPlayMode; if (sequence.Contains("reel")) { InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus; InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; }   // this editor runs without the focus
        fixe = Time.fixedDeltaTime; Time.fixedDeltaTime = 1 / 60f;                       // Step() advances by the fixed step
         Orc.I.pilote = !sequence.Contains("reel"); if (cadreVideo) Arene.I.viseeFixe = new Vector3(.15f, 1.66f, 2.05f);
        if (sequence.Contains("reel")) { Time.captureDeltaTime = 1 / 60f; return; }                   // while paused, the devices talk to the editor and not to the game
        EditorApplication.isPaused = true; for (int i = 0; i < (sequence.StartsWith("lac_boss") ? 7200 : 2700) && courant; i++) EditorApplication.Step(); EditorApplication.isPaused = false;
    }
    void Update()
    {
        // the picture of the previous frame is ready: reading one pixel waits for the graphics card, so the time covers processor and graphics together
        var a = RenderTexture.active; RenderTexture.active = rt; un.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); if (n > 2) durees.Add((n / 60f, Orc.I.V, chrono.Elapsed.TotalMilliseconds, dtVu)); if (durees.Count > 0) { int g = System.GC.CollectionCount(0); double c = Decoupe.duree; pires.Add((n, durees[^1].ms, g - gc, c - coupe)); gc = g; coupe = c; }
        if (aPrendre) { tx.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0); File.WriteAllBytes(Path.Combine(dossier, $"{prochaine++:00}.png"), tx.EncodeToPNG()); notes.Add(note); aPrendre = false; }
        RenderTexture.active = a; if (prochaine >= images.Length) { Finir(); return; } chrono.Restart(); n++; Jouer(Orc.I, n / 60f);
        if (n == 0 && Orc.I.Base != 1) foreach (var e in Ecorce.Tous) if (e.Vivant) e.Placer(Vector3.LerpUnclamped(Orc.I.transform.position, e.transform.position, Orc.I.Base));
    }
    void Jouer(Orc o, float t)
    {
        if (sequence == "detail") { Detail(o); return; } if (sequence.StartsWith("lac")) { Lac(o, t); return; }
        if (n == 0) { Ecorce.fige = sequence is not ("monstres" or "reel" or "reel_sorts" or "cri" or "armure" or "armure_pres" or "colosse" or "bande" or "sorts" or "face" or "horde" or "tornade" or "lacher" or "glissade" or "profil" or "meute" or "salve" or "salve_face" or "salve_horde" or "acier" or "acier_court" or "acier_horde" or "rayon_jeu" or "rayon_reel" or "heros_reel") && !sequence.StartsWith("lien"); if (sequence == "combo") for (int i = 0; i < 3; i++) { var p = o.donnees.contacts[i].p; p.y = 0; Ecorce.Tous[i].Placer(p); } }   // on the three hits of the video
        if (sequence == "combo") o.clicPilote = n == 0 || n == 12 || n == 40;
        else if (sequence == "un") o.clicPilote = n == 0;
        else if (sequence.StartsWith("lien") || sequence is "cri" or "armure" or "armure_pres" or "colosse" or "bande" or "surf" or "sorts" or "face" or "horde" or "tornade" or "lacher" or "glissade" or "profil" or "meute" or "salve" or "salve_face" or "salve_horde" or "acier" or "acier_court" or "acier_horde" or "acier_face" or "acier_cote") Sortileges(o);
        else if (sequence == "monstres") Monstres(o, t);
        else if (sequence == "taille") Mesurer(o);
        else if (sequence == "portee") Atteindre(o);
        else if (sequence == "lieux") Visiter(o);
        else if (sequence == "ciel") { o.cap = n * 3; if (n == 0) Arene.I.inclinaison = 2; if (n == 90) Arene.I.inclinaison = -14; }   // looks around, then up
        else if (sequence == "course")                                          // side view: walk, then run
        {
            if (n == 0) { var c = o.GetComponent<CharacterController>(); c.enabled = false; o.transform.position = new Vector3(0, 0, -10.5f); c.enabled = true; } o.axePilote = Vector2.up; o.courirPilote = t > 2.2f; Arene.I.recul = new Vector3(1, .12f, -.15f).normalized; Arene.I.distanceVideo = 7; Arene.I.viseeFixe = o.transform.position + Vector3.up * 1.15f;
        }
        else if (sequence == "traine")                                          // game camera: walk, run, sharp turn while running, stop
        {
            if (n == 0) { var c = o.GetComponent<CharacterController>(); c.enabled = false; o.transform.position = new Vector3(-3, 0, -9.5f); c.enabled = true; } o.axePilote = t < 4.6f ? Vector2.up : Vector2.zero; o.courirPilote = t > 1.2f; if (t is > 2.6f and < 3.6f) o.cap += 2.4f;
        }
        else if (sequence == "soin")                                            // quick heal: close view, run from the game camera, in the middle of the combo, then cast again and again
        {
            if (n == 0) { var c = o.GetComponent<CharacterController>(); c.enabled = false; o.transform.position = new Vector3(0, 0, -9); c.enabled = true; Arene.I.distance = 5.2f; Arene.I.inclinaison = 9; }
            if (n is 24 or 126 or 222 or 300 or 420 or 540 or 570 or 600 or 630 or 660) { Random.InitState(n); Voile.Soigner(o.transform); } if (n == 190) { Arene.I.distance = 9; Arene.I.inclinaison = 16; }
            o.axePilote = n is >= 205 and < 345 ? Vector2.up : Vector2.zero; o.courirPilote = true; if (n is >= 262 and < 300) o.cap += 1.4f;
            if (n == 350) for (int i = 0; i < 3; i++) { var q = o.donnees.contacts[i].p; q.y = 0; Ecorce.Tous[i].Placer(o.transform.position + Quaternion.Euler(0, o.cap, 0) * q); } o.clicPilote = n is 396 or 408 or 436;
        }
        else if (sequence is "rayon" or "rayon_cote" or "rayon_audit")                                           // the Veuve: stands, walks, runs, stops, then her moon beam swept over husks
        {
            if (n == 0) { var c = o.GetComponent<CharacterController>(); c.enabled = false; o.transform.position = new Vector3(0, 0, -11); c.enabled = true; Veuve.Basculer(o); }
            o.axePilote = n is >= 24 and < 100 ? Vector2.up : Vector2.zero; o.courirPilote = n >= 60; o.clicPilote = n == 140; if (n is >= 196 and < 290 && Time.timeScale > 0) o.cap += .34f;
            if (n == 104) { var ou = new[] { (4.2f, -2f), (6.8f, 5f), (5.4f, 14f), (8.6f, 17f), (6.6f, 25f), (9.8f, 30f) }; for (int i = 0; i < ou.Length; i++) Ecorce.Tous[i].Placer(o.transform.position + Quaternion.Euler(0, ou[i].Item2, 0) * Vector3.forward * ou[i].Item1); }
            if (sequence == "rayon_audit") AuditerRayon(o);
            if (sequence == "rayon_cote") { Arene.I.recul = new Vector3(.78f, .20f, -.60f).normalized; Arene.I.distanceVideo = 5.4f; Arene.I.viseeFixe = o.transform.position + new Vector3(.9f, 1.25f, 1.3f); }      // framed as the picture that was chosen
        }
        else if (sequence == "rayon_reel")                                      // the real keys: V, a click, V again during the spell (refused), V after it
        {
            if (n == 0) { InputSystem.EnableDevice(Keyboard.current); InputSystem.EnableDevice(Mouse.current); }      // Unity turns them off when it has no window
            var k = new KeyboardState(); if (n is 60 or 61 or 160 or 161 or 420 or 421) k.Press(Key.V); InputSystem.QueueStateEvent(Keyboard.current, k); var m = new MouseState { position = new Vector2(960, 540) }; if (n is 120 or 121) m = m.WithButton(MouseButton.Left); InputSystem.QueueStateEvent(Mouse.current, m); if (n % 20 == 0) notes.Add($"  {n} veuve {(bool)o.veuve} incante {o.veuve && o.veuve.Incante} son {(o.veuve && o.veuve.rayon.son.isPlaying ? o.veuve.rayon.son.time.ToString("0.00") : "-")}");
        }
        else if (sequence == "heros_reel")                                      // the real keys of both heroes: V during the salvo (refused), V after it, a shout and a surf while the Widow is out (nothing), then the orc again and his shout
        {
            if (n == 0) { InputSystem.EnableDevice(Keyboard.current); InputSystem.EnableDevice(Mouse.current); }
            var k = new KeyboardState(); if (n is 60 or 61) k.Press(Key.Digit5); if (n is 100 or 101 or 260 or 261 or 380 or 381) k.Press(Key.V); if (n is 290 or 291 or 410 or 411) k.Press(Key.Digit1); if (n is 320 or 321) k.Press(Key.Space); InputSystem.QueueStateEvent(Keyboard.current, k); if (n % 10 == 0) notes.Add($"  {n} veuve {(bool)o.veuve} occupe {o.sorts.Occupe} glisse {o.sorts.Glisse}");
        }
        else if (sequence == "rayon_jeu")                                       // a real fight: she casts whenever she can, facing the closest husk, then the orc comes back
        {
            if (n == 0) Veuve.Basculer(o); var e = Ecorce.Tous.Where(x => x.Vivant).OrderBy(x => Vector3.Distance(x.transform.position, o.transform.position)).FirstOrDefault(); if (e) { var v = e.transform.position - o.transform.position; o.cap = Mathf.MoveTowardsAngle(o.cap, Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg, 2); }
            if (n < 1500) o.clicPilote = n > 300 && n % 10 == 0; else { if (!o.veuve || n == 1500) o.tenuPilote = n > 1530; o.clicPilote = false; if (n >= 1500 && o.veuve) Veuve.Basculer(o); }
            if (n % 60 == 0) notes.Add($"  {t:0}s vivants {Ecorce.Tous.Count(x => x.Vivant)} attaquent {Ecorce.Tous.Count(x => x.Attaque)} tir {o.veuve && o.veuve.Incante} veuve {(bool)o.veuve} choc {o.Sonne}");
        }
        else if (sequence == "loin")                                             // the eight spells in turn, 290 m from where the game starts: the box that tells Unity whether to draw a layer has to be around him, not left where the game began. Ask for a picture at 1000 to see them all
        {
            if (n == 0) { var c = o.GetComponent<CharacterController>(); c.enabled = false; o.transform.position = Acte1.TABLE[5].centre; c.enabled = true; Arene.I.Rejoindre(); for (int i = 0; i < Ecorce.Tous.Count; i++) Ecorce.Tous[i].Placer(o.transform.position + new Vector3(i * 2 - 9, 0, 9)); }
            o.sorts.touche = n switch { 60 => 1, 140 => 3, 240 => 4, 300 => 6, 480 => 7, 920 => 8, 1160 => 5, 1600 => 2, _ => 0 }; o.sorts.tenir = n is >= 920 and < 1010;
            foreach (var r in FindObjectsByType<Renderer>()) if (r.enabled && !r.transform.parent && r is not ParticleSystemRenderer) { suivies.TryGetValue(r, out int k); suivies[r] = k + (r.bounds.SqrDistance(o.transform.position) > 900 ? 1 : 0); }
        }
        else if (sequence == "tenu") o.tenuPilote = n < 330;                     // held button: 1, 2, 3, then 1 again
        else if (sequence == "marche") { o.axePilote = t < 1 ? Vector2.up : t < 2 ? Vector2.down : t < 3 ? Vector2.right : t < 4 ? new Vector2(-1, 1) : Vector2.zero; o.courirPilote = t > 2; }   // forward, back, side step, diagonal
        else if (sequence == "cote")                                             // side steps: left, right without a stop, back and right, stop. The first two must keep z
        {
            if (n == 0) { var c = o.GetComponent<CharacterController>(); c.enabled = false; o.transform.position = new Vector3(0, 0, -4); c.enabled = true; } o.axePilote = t < 1 ? Vector2.left : t < 2 ? Vector2.right : t < 2.6f ? new Vector2(1, -1) : Vector2.zero; o.courirPilote = true;
        }
        else if (sequence == "libre")                                            // combo in another direction, away from the video framing
        {
            if (n == 0) { var c = o.GetComponent<CharacterController>(); c.enabled = false; o.transform.position = new Vector3(-3.4f, 0, -2.6f); c.enabled = true; }
            o.cap = 304; o.clicPilote = n == 20 || n == 32 || n == 60;
        }
        else if (sequence == "reel_sorts")                                       // the keys of the spells and the mouse, through the Input System: shout, armour, strip on the husk under the mouse, surf cut short by a click
        {
            if (n == 0) { Ecorce.Tous[0].Placer(new(3.5f, 0, 6)); Ecorce.Tous[1].Placer(new(-3, 0, 6)); } var k = new KeyboardState(); if (n is 20 or 21) k.Press(Key.Digit1); if (n is 60 or 61) k.Press(Key.Digit2); if (n is 100 or 101) k.Press(Key.Digit3); if (n is >= 150 and < 200) k.Press(Key.W); if (n is 160 or 161) k.Press(Key.Space); InputSystem.QueueStateEvent(Keyboard.current, k);
            var p = Arene.I.cam.WorldToScreenPoint(Ecorce.Tous[0].Buste); var m = new MouseState { position = new Vector2(p.x, p.y) }; if (n is 172 or 173) m = m.WithButton(MouseButton.Left); InputSystem.QueueStateEvent(Mouse.current, m);
            if (n % 10 == 0) notes.Add($"  {n} arme={o.sorts.colosse.Tient} glisse={o.sorts.Glisse} V={o.V:0.0} frappe={o.Frappe} muet={string.Join("", Ecorce.Tous.Select(x => x.Muet ? 1 : 0))} rage={Ecorce.Tous.Count(x => x.Provoque)} mages={Ecorce.Tous.Count(x => x.Mage)}/{Ecorce.Tous.Count}");
        }
        else if (sequence == "reel")                                             // the real devices, through the Input System
        {
            // run, side step with D, right button drag while walking, wheel back, walk backwards, two clicks, half a turn of free look with the middle button, then run: the camera goes back behind
            var k = new KeyboardState(); if (n < 60 || n is >= 100 and < 130 or >= 280 and < 330) k.Press(Key.W); if (n is >= 100 and < 130) k.Press(Key.LeftShift); if (n is >= 60 and < 90) k.Press(Key.D); if (n is >= 150 and < 180) k.Press(Key.S); InputSystem.QueueStateEvent(Keyboard.current, k);
            var m = new MouseState { position = new Vector2(960, 540) }; if (n is >= 100 and < 130) { m = m.WithButton(MouseButton.Right); m.delta = new Vector2(-10, 4); } if (n is >= 140 and < 145) m.scroll = new Vector2(0, -1); if (n is 190 or 191 or 205 or 206) m = m.WithButton(MouseButton.Left); if (n is >= 240 and < 270) { m = m.WithButton(MouseButton.Middle); m.delta = new Vector2(40, 3); } InputSystem.QueueStateEvent(Mouse.current, m);
        }
    }
    // ------------------------------------------------------------------ a run of act 1, see Partie.cs
    /// The three hearts cut and the bar full.
    static void Pleine() { while (Coeur.Tous.Count > 0) Coeur.Tous[0].Blesser(99, Partie.Passe()); Partie.I.Gagner(1); }
    int finOs; bool rodait, mortOs; int bonds, touchesRodeur; Coeur premierCoeur; float vieCoeur = 1; int resteCoeurs = 3, attendre; int coupsLac, mortsLac; float vieLac = 1; readonly HashSet<Ecorce> vivantsLac = new();
    static readonly System.Reflection.FieldInfo VIE = typeof(Ecorce).GetField("vie", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
    /// The guardian of the gate. lac_boss_gestes: each of his moves in turn, the orc where it lands, then his death. lac_boss_jeu: a fight by a player who runs out of the shadows and strikes what he can reach; lac_boss_sorts: the same, who casts too. lac_boss_dos: a player who sticks to his back and never dodges; he has to lose.
    void Boss(Orc o)
    {
        if (n == 0) { Partie.Affronter(); vieBoss = 1; coupsBoss = 0; } var b = Gardien.I; Vector3 v = o.transform.position - b.transform.position; float d = v.magnitude; bool vis = sequence == "lac_boss_gestes"; void Devant(float z, float x = 0) { var p = b.transform.position + b.transform.rotation * new Vector3(x, 0, z); Aller(o, p, Quaternion.LookRotation(b.transform.position - p).eulerAngles.y); }
        if (o.Vie < vieBoss - .005f) notes.Add($"  {n} TOUCHE pendant {b.Geste} a {b.T:0.00} s, d {d:0.0}, vie {vieBoss:0.00} -> {o.Vie:0.00} ({++coupsBoss})"); vieBoss = o.Vie; if (n % 120 == 0) notes.Add($"  {n} {b.Geste} {b.T:0.0} d {d:0.0} vie du boss {b.Vie:0.00}, de l'orc {o.Vie:0.00}, prises {Coeur.Tous.Count}, appuis {Gardien.Appuis.Count}, taille {o.Base * Orc.HAUT:0.00}");
        // lac_boss_g_<move>_<x>_<z>, decimetres in his frame: one move, the orc standing there, never dying; lac_boss_coups: he stands still and the orc strikes his foot, then his hand; one more word, loin: seen by the far camera
        if (n == 0) typeof(Options).GetProperty("Reculee").SetValue(null, sequence.EndsWith("_loin")); var mots = sequence.Split('_'); void Figer() => typeof(Gardien).GetField("pause", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).SetValue(b, 9f);
        if (mots[2] == "g") { o.Reprendre(1); float x = float.Parse(mots[4]) / 10, z = float.Parse(mots[5]) / 10; if (n < 60) { Figer(); if (n == 2) Devant(z, x); } else if (n == 60) { if (sequence.Contains("abri")) Devant(11); else Devant(z, x); b.Jouer((Gardien.G)System.Enum.Parse(typeof(Gardien.G), mots[3], true)); } else if (n == 170 && sequence.Contains("abri")) Devant(z, x); else if (b.Geste <= Gardien.G.Marche) Figer(); if (mots[^1] is "armure" or "glisse") o.sorts.touche = b.Geste == Gardien.G.Cage && (mots[^1] == "armure" ? b.T is > 13.6f and < 13.63f : b.T is > 15.75f and < 15.78f) ? mots[^1] == "armure" ? 2 : 4 : 0; if (n == 330 && sequence.EndsWith("_mort")) Coeur.Tous.OfType<Prise>().First().Blesser(999, Partie.Passe()); if (n == 330 && sequence.EndsWith("_quitte")) Gardien.Venir(false); if (n == 400 && sequence.EndsWith("_quitte")) Gardien.Venir(true); if (n % 30 == 0) notes.Add($"  {n} {b.Geste} {b.T:0.00} d {d:0.0} gravats {(Porte.I.Gravats ? Porte.I.Gravats.childCount : 0)}"); return; }
        // lac_boss_f_<move>_<x>_<z>: he starts there and leaves six tenths of a second after the sign. Whirl: straight out; light: once he fills up, to the nearest block, behind it. He must not be hurt
        if (mots[2] == "f")
        {
            o.Reprendre(1); float x = float.Parse(mots[4]) / 10, z = float.Parse(mots[5]) / 10; bool cage = mots[3] == "cage"; o.axePilote = Vector2.zero; if (n < 60) { Figer(); if (n == 2) Devant(z, x); return; } if (n == 60) b.Jouer((Gardien.G)System.Enum.Parse(typeof(Gardien.G), mots[3], true)); if (b.Geste <= Gardien.G.Marche) { Figer(); return; } if (b.T < (cage ? 13.2f : .6f)) { Devant(z, x); return; }
            float c = x < 0 ? -1 : 1; Vector3 but = cage ? b.transform.TransformPoint(b.transform.InverseTransformPoint(o.transform.position).z < 9.6f ? new(3 * c, 0, 10) : new(6.9f * c, 0, 10.85f)) : o.transform.position + Vector3.ProjectOnPlane(o.transform.position - b.transform.TransformPoint(new(-1.48f, 0, 1.69f)), Vector3.up).normalized * (d < 17 ? 3 : 0), va = but - o.transform.position; va.y = 0; if (va.magnitude < .5f) { if (n % 30 == 0) notes.Add($"  {n} arrive a {b.T:0.00} s"); return; }
            if (n % 30 == 0) notes.Add($"  {n} a {b.T:0.00} s, en {b.transform.InverseTransformPoint(o.transform.position)}"); o.cap = Mathf.MoveTowardsAngle(o.cap, Mathf.Atan2(va.x, va.z) * Mathf.Rad2Deg, 14); o.axePilote = Vector2.up; o.courirPilote = true; return;
        }
        // lac_boss_m_<move>_<x>_<z>[_large]: the same move, the orc never hurt at this place, and everything that hurts told for 24 other places around his feet: how many are never touched; large: the places are far, and the last two behind his planted blocks
        if (mots[2] == "m")
        {
            o.Reprendre(1); var cercles = mots.Contains("large") ? new[] { 7f, 14, 21 } : new[] { 1.4f, 2.6f, 4 }; float x = float.Parse(mots[4]) / 10, z = float.Parse(mots[5]) / 10; if (n < 60) { Figer(); if (n == 2) Devant(z, x); return; } if (n == 60) { Devant(z, x); gesteBoss = (Gardien.G)System.Enum.Parse(typeof(Gardien.G), mots[3], true); b.Jouer(gesteBoss); places.Clear(); for (int i = 0; i < 24; i++) places.Add((b.transform.position + b.transform.rotation * Quaternion.Euler(0, i * 45, 0) * Vector3.forward * cercles[i / 8], new())); if (mots.Contains("large")) foreach (int k in new[] { -1, 1 }) places.Add((b.transform.TransformPoint(new Vector3(5.6f * k, 0, 8.75f) * 1.24f), new())); capBoss = b.transform.rotation; Gardien.Temoin = q => { foreach (var (p, l) in places) if (q(p) && (l.Count == 0 || b.T - l[^1] > .5f)) l.Add(b.T); }; }
            if (Gardien.Temoin != null && b.Geste > Gardien.G.Marche && b.T < Gardien.VISEES[b.Geste].fige) { var q = b.transform.rotation * Quaternion.Inverse(capBoss); capBoss = b.transform.rotation; for (int i = 0; i < places.Count; i++) places[i] = (b.transform.position + q * (places[i].Item1 - b.transform.position), places[i].Item2); }
            if (b.Geste <= Gardien.G.Marche && Gardien.Temoin != null) { Gardien.Temoin = null; for (int i = 0; i < places.Count; i++) notes.Add($"  PLACE {(i < 24 ? $"{cercles[i / 8]} m a {i % 8 * 45}°" : "ABRI")} : {(places[i].Item2.Count == 0 ? "RIEN" : string.Join(" ", places[i].Item2.Select(t => t.ToString("0.0"))))}"); notes.Add($"  BILAN {gesteBoss} : {places.Count(p => p.Item2.Count == 0)} places jamais touchees sur {places.Count}"); } if (b.Geste <= Gardien.G.Marche) Figer(); return;
        }
        if (mots[2] == "salve") { Figer(); o.Reprendre(1); if (n is 2 or 118) Devant(8); o.sorts.touche = n == 120 ? int.Parse(mots[3]) : 0; if (n % 20 == 0) notes.Add($"  {n} vie du boss {b.Vie:0.000}"); return; }      // lac_boss_salve_<key>: one spell of the orc from eight metres
        if (mots[2] == "coups") { Figer(); if (n == 2) Devant(3.9f, 1.3f); if (n == 400) Devant(4.4f, 3.1f); o.tenuPilote = n is > 60 and < 330 or > 440 and < 800; o.axePilote = Vector2.zero; if (n % 20 == 0) notes.Add($"  {n} V {o.V:0.0} vie du boss {b.Vie:0.000} d {d:0.00}"); return; }
        if (vis)
        {
            o.Reprendre(1); if (n is 60 or 240 or 700 or 940 or 1800) b.Jouer(Gardien.G.Repos, .01f); if (n < 240) { if (n == 2) Devant(22); } else if (n == 242) { Devant(6.9f, 1.1f); b.Jouer(Gardien.G.Attaque); } else if (n == 702) { Devant(3.2f, -1.4f); b.Jouer(Gardien.G.Pietinement); } else if (n == 942) { Devant(16.8f); b.Jouer(Gardien.G.Fleau); } else if (n == 1802) { Devant(12, 9); Coeur.Tous.OfType<Prise>().First().Blesser(999, Partie.Passe()); } return;
        }
        if (b.Geste != gesteBoss) { notes.Add($"  {n} {n / 60f:0.0} s : {b.Geste}, d {d:0.0}, boss {b.Vie:0.00}, orc {o.Vie:0.00}"); gesteBoss = b.Geste; } if (b.Tombe) { o.axePilote = Vector2.zero; o.tenuPilote = false; return; } var cible = Coeur.Tous.Where(c => c is Prise).OrderBy(c => Vector3.Distance(c.transform.position, o.transform.position)).FirstOrDefault(); Vector3 vers = cible ? cible.transform.position - o.transform.position : -v; vers.y = 0; o.tenuPilote = cible && vers.magnitude < 1 + 2 * o.Taille;
        if (mots[2] == "dos") { float cote = Vector3.SignedAngle(b.transform.forward, v, Vector3.up); if (Mathf.Abs(cote) < 125 || !cible) { vers = b.transform.position + Quaternion.AngleAxis(cote + (cote < 0 ? -35 : 35), Vector3.up) * b.transform.forward * 3.2f - o.transform.position; vers.y = 0; o.tenuPilote = false; } if (n % 60 == 0) o.sorts.touche = 0; }      // lac_boss_dos: he sticks to his back and strikes, he never runs from anything
        else foreach (var ou in b.Ombres) if (ou.enabled) { var x = o.transform.position - ou.transform.position; x.y = 0; if (x.magnitude < ou.transform.localScale.x / 2 + .6f) { vers = x.magnitude > .2f ? x : Vector3.right; o.tenuPilote = false; } } if (mots[2] != "dos" && b.Breche is var (ou1, par) && (o.transform.position - ou1).magnitude < (par - ou1).magnitude + .8f) { vers = par + (par - ou1).normalized - o.transform.position; vers.y = 0; o.tenuPilote = false; } vers.Normalize();
        o.cap = Mathf.MoveTowardsAngle(o.cap, Mathf.Atan2(vers.x, vers.z) * Mathf.Rad2Deg, 9); o.axePilote = o.tenuPilote ? Vector2.zero : Vector2.up; o.courirPilote = true; o.sorts.touche = sequence == "lac_boss_sorts" && d < 6 && n % 150 == 0 ? new[] { 5, 6, 8, 2 }[n / 150 % 4] : 0;
    }
    readonly List<(Vector3, List<float>)> places = new(); float vieBoss; int coupsBoss; Quaternion capBoss; Gardien.G gesteBoss;
    void Lac(Orc o, float t)
    {
        if (sequence.StartsWith("lac_boss")) { Boss(o); return; }
        if (sequence == "lac_vies")                                             // blows of the sword it takes, by size: 1 then 8, 3, 1 for the big one, twice as long for the strong one
        {
            if (n != 30) return; bool ok = true; foreach (var (h, H, veut) in new[] { (.75f, .9f, 1), (.75f, 2.3f, 8), (1.1f, 2.3f, 3), (1.5f, 2.3f, 1) })
            {
                o.Grandeur = h / Orc.HAUT; o.Grandir(99); var e = Ecorce.Tous.First(x => !x.Elite && !x.Debout); e.Placer(o.transform.position + Vector3.forward * 3, H); int k = 0; while (e.Vivant && k < 99) { k++; e.Souffler(o.transform.position); } ok &= k == veut; notes.Add($"{(k == veut ? "ok" : "RATE")} : orc {h:0.00} m, monstre {H:0.0} m, {k} coups");
            }
            prochaine = images.Length; return;
        }
        if (sequence == "lac_tir")                                              // the ball of a husk, five times: he stands still, walks aside, walks aside then back, glides at the last moment, walks straight back. A step aside and a glide must both be missed
        {
            int k = n / 200, m = n % 200; var e = Ecorce.Tous[0]; if (n == 0) Partie.Voulue = true; Ecorce.fige = true; if (m == 0) { foreach (var x in Ecorce.Tous.ToArray()) if (x != e) x.gameObject.SetActive(false); if (n > 0) notes.Add($"  {new[] { "immobile", "pas de cote", "aller-retour", "esquive", "recule" }[k - 1]} : {(o.Vie < .95f ? "TOUCHE" : "rate")}"); o.Renaitre(); Aller(o, Vector3.zero, 0); e.Placer(new Vector3(0, 0, 7.5f), 2.3f); }
            if (m == 5) { tir = o.sorts.Orbe(); tir.Charger(e); tir.Grandir(1); } if (m == 15) { tir.Partir(o.transform.position); esquive = lance = false; } if (m <= 15) return; float loin = Vector3.Distance(tir.transform.position, o.transform.position); if (k == 3 && loin < 2.2f) esquive = true;
            o.axePilote = k switch { 1 => Vector2.right, 2 => m < 55 ? Vector2.right : Vector2.left, 3 => esquive ? Vector2.right : Vector2.zero, 4 => Vector2.down, _ => Vector2.zero }; o.sorts.touche = esquive && !lance ? 4 : 0; lance = esquive;
        }
        if (sequence == "lac_mort") { if (o.Vie > .3f && n % 60 == 59) o.Encaisser(o.transform.forward, null); if (n % 30 == 0) notes.Add($"  {n} vie {o.Vie:0.00} mort {Partie.I.Mort:0.0} taille {o.Base * Orc.HAUT:0.00} s {Acte1.I.Long(o.transform.position):0.0}"); }      // he lets them do
        if (sequence == "lac_vue") { if (n == 0) { var p = Acte1.I.Point(Acte1.TABLE[1].s0 + .6f, out _); var d = Acte1.I.Point(Acte1.TABLE[1].s0 + 6.2f, out _) - p; Aller(o, p, Quaternion.LookRotation(d).eulerAngles.y); Ecorce.fige = true; Arene.I.distance = 11; Arene.I.inclinaison = 8; } if (n == 5) foreach (Transform g in Racines.I.transform) if (g.name == "Racine") g.gameObject.SetActive(false); }      // the way out, bare
        if (sequence is "lac_vue" or "lac_elite") { Cartes.Choisir = 0; if (sequence == "lac_vue") { if (n == 60) Partie.I.Gagner(.3f); if (n == 180) Partie.I.Gagner(.35f); if (n == 330) Pleine(); } }
        if (sequence == "lac_elite") { var c = Ecorce.Tous.FirstOrDefault(x => x.Elite); if (n == 0) { Aller(o, Vector3.zero, 0); } if (c && n == 60) { var d = -c.transform.position.normalized; Aller(o, c.transform.position + d * 5.5f, Quaternion.LookRotation(-d).eulerAngles.y); } if (n == 780 && c) for (int k = 0; c.Vivant && k < 60; k++) c.Souffler(o.transform.position); if (n > 420) { o.tenuPilote = true; if (c && c.Vivant) { var v = c.transform.position - o.transform.position; o.cap = Quaternion.LookRotation(v).eulerAngles.y; o.axePilote = v.magnitude > 1.1f ? Vector2.up : Vector2.zero; } } }
        if (n > (sequence == "lac_gros" ? 60 : 300)) { var ca = Arene.I.cam.transform.position - o.transform.position; ca.y = 0; vues++; if (Ecorce.Tous.Any(x => { var v = x.transform.position - o.transform.position; v.y = 0; return x.Vivant && x.Ech > .6f && v.magnitude < ca.magnitude && Vector3.Dot(v.normalized, ca.normalized) > .8f; })) caches++; gros += Ecorce.Tous.Count(x => x.Vivant && x.Ech > .6f); frappent += Ecorce.Tous.Count(x => x.Attaque && x.Ech > .6f); if (n % 300 == 0) notes.Add($"  {n} un gros devant la camera : {100f * caches / vues:0} % des images, gros {(float)gros / vues:0.0} en moyenne, qui frappent {100f * frappent / Mathf.Max(1, gros):0} % du temps"); }
        if (sequence == "lac_gros")                                             // five big ones around him, he stands still and does not strike: how often is he hidden?
        {
            if (n == 0) { Aller(o, Vector3.zero, 0); foreach (var x in Ecorce.Tous.ToArray()[5..]) x.gameObject.SetActive(false); for (int i = 0; i < 5; i++) Ecorce.Tous[i].Placer(Quaternion.Euler(0, 180 + (i - 2) * 38, 0) * Vector3.forward * (5 + i * .4f), 2.3f); }
            o.Reprendre(1);
        }
        if (sequence == "lac_sorts")                                            // each spell, then the bare blade, against a heart from close by: what it takes of its life
        {
            int k = n / 300, m = n % 300; var c = Coeur.Tous.FirstOrDefault(); o.Reprendre(1); Cartes.Choisir = 0; Ecorce.fige = true; o.sorts.touche = 0; o.tenuPilote = false; if (m == 0) { if (n > 0) notes.Add($"  {(k < 9 ? global::Sorts.NOMS[k - 1] : "lame")} : {(Coeur.Tous.Count < 3 ? "tranche" : $"reste {c.Vie:0.00}")}"); foreach (var x in Ecorce.Tous.ToArray()) x.gameObject.SetActive(false); if (k > 8) { prochaine = images.Length; return; } o.sorts.Cesser(); Coeur.Planter(); for (int i = 0; i < 8; i++) Partie.I.Apprendre((i, 3)); c = Coeur.Tous[0]; Aller(o, c.transform.position + Vector3.back * 1.7f, 0); }
            if (k == 8 && c.Vie != vieCoeur) notes.Add($"    lame, image {m} : reste {vieCoeur = c.Vie:0.00}, a {Vector3.Distance(o.transform.position, c.transform.position):0.00} m"); if (k < 8) { if (m == 21) o.sorts.touche = k + 1; } else o.tenuPilote = m is > 20 and < 200;
        }
        if (sequence.StartsWith("lac_niv_"))                                        // lac_niv_4_1: spell 4 at level 1, in the middle of what is there; level 4: the third one, with big ones around; 5: with nobody else; 6: and half of them weak. The shout waits for a crowd with some who cast
        {
            int k = sequence[8] - '0', l = sequence[10] - '0', la = k == 0 && l < 4 ? 900 : 200; o.Reprendre(1); Cartes.Choisir = 0; if (n == 0) { Acte1.I.Reveiller(); Coeur.Oter(); Partie.I.Apprendre((k, Mathf.Min(l, 3))); if (l > 3) Partie.I.Gagner(.5f); } if (l > 4 && n < 420) foreach (var x in Ecorce.Tous.ToArray()) if (x.Ech < .6f) x.gameObject.SetActive(false); if (l > 4 && n == 199) { int i = 0; foreach (var x in Ecorce.Tous) if (!x.Elite) { x.transform.position = o.transform.position + Quaternion.Euler(0, o.cap, 0) * new Vector3(1.7f * (i++ - 1.5f), 0, 3); if (l > 5 && i % 2 == 0) VIE.SetValue(x, .8f); } } o.sorts.touche = n == la || k == 0 && n > la && n < la + 60 && o.sorts.Attente(0) <= 0 ? k + 1 : 0; o.sorts.tenir = n is >= 200 and < 290; o.tenuPilote = k == 6 && n is > 275 and < 420; if (k is 0 or 6 && n > la - 90 && n % 20 == 0) notes.Add($"    {n} {(k == 0 ? $"lancent {Ecorce.Tous.Count(x => x.Incante)} muets {Ecorce.Tous.Count(x => x.Vivant && x.Tu)} orbes {Ecorce.Tous.Count(x => x.Mage)} lanceurs" : o.sorts.lien.Etat)} petits {Ecorce.Tous.Count(x => x.Vivant && x.Ech < .6f)} barre {Partie.I.Barre:0.000} vies des gros {string.Join(" ", Ecorce.Tous.Where(x => x.Vivant && x.Ech > .6f && !x.Elite).Select(x => (x.lie ? "lie " : "") + $"{(float)VIE.GetValue(x):0.00}"))}"); if (n % 60 == 0) notes.Add($"  {n} petits {Ecorce.Tous.Count(x => x.Vivant && x.Ech < .6f)} grands {Ecorce.Tous.Count(x => x.Vivant && x.Ech > .6f)} barre {Partie.I.Barre:0.000} attente {o.sorts.Attente(k):0.0} sur {(global::Sorts.Recharge(k)):0.0}");
        }
        if (sequence == "lac_coeur")                                            // one heart, its look: from the front at two distances, from its side, its back, then cut
        {
            var c = Coeur.Tous.FirstOrDefault(); o.Reprendre(1); Cartes.Choisir = 0; Ecorce.fige = true; if (n == 0) foreach (var x in Ecorce.Tous.ToArray()) x.gameObject.SetActive(false); if (c && n % 60 == 0 && n < 300) { var (an, l) = new[] { (0f, 3.2f), (0f, 7f), (110f, 3.2f), (180f, 3.4f), (0f, 2.2f) }[n / 60]; var d = c.transform.rotation * Quaternion.Euler(0, an, 0) * Vector3.back; Aller(o, c.transform.position + d * l, Quaternion.LookRotation(-d).eulerAngles.y); } if (n == 310) c.Blesser(3, Partie.Passe()); if (n == 330) c.Blesser(99, Partie.Passe());
        }
        if (sequence == "lac_coups")                                            // he strikes one heart until it falls, with nobody around: what each blow does to it
        {
            var c = Coeur.Tous.FirstOrDefault(); o.Reprendre(1); Cartes.Choisir = 0; Ecorce.fige = true; if (n == 0) { foreach (var x in Ecorce.Tous.ToArray()) x.gameObject.SetActive(false); var d = c.transform.rotation * Quaternion.Euler(0, 14, 0) * Vector3.back; Aller(o, c.transform.position + d * 1.9f, Quaternion.LookRotation(-d).eulerAngles.y); } o.tenuPilote = n > 40 && c == premierCoeur; if (n == 0) premierCoeur = c; if (c && c.Vie != vieCoeur) notes.Add($"  {n} vie {vieCoeur = c.Vie:0.00} racines {c.Tenue}");
        }
        if (sequence == "lac_derriere")                                         // the heart between the camera and him, nearer and nearer to the lens: it stays there
        {
            var c = Coeur.Tous.FirstOrDefault(); o.Reprendre(1); Cartes.Choisir = 0; Ecorce.fige = true; if (n == 0) foreach (var x in Ecorce.Tous.ToArray()) x.gameObject.SetActive(false);
            if (n % 60 == 0 && c) { var d = c.transform.rotation * Quaternion.Euler(0, 194, 0) * Vector3.back; Aller(o, c.transform.position + d * new[] { 1.2f, 1.4f, 2.4f, 1.2f, 2, 3 }[Mathf.Min(n / 60, 5)], Quaternion.LookRotation(d).eulerAngles.y); Arene.I.distance = new[] { 9, 14, 14, 22, 22, 22 }[Mathf.Min(n / 60, 5)]; }
        }
        if (sequence == "lac_zoom") { if (n == 0) Acte1.I.Reveiller(); o.Reprendre(1); if (n % 120 == 0) Arene.I.distance = new[] { 9f, 16, 22, 28 }[Mathf.Min(n / 120, 3)]; }      // how far the camera may go
        if (sequence == "lac_vol") { if (n == 1) Partie.I.Apprendre((1, 1)); if (n == 420) while (o.Vie > .35f && !Partie.Fini) { typeof(Orc).GetProperty("Vie").SetValue(o, o.Vie - .1f); } o.sorts.touche = n == 430 ? 2 : 0; if (n is >= 420 and < 800 && n % 60 == 0) notes.Add($"  {n} pierre {o.sorts.colosse.Tient} vie {o.Vie:0.00}"); }
        // the ossuary. lac_os_vue: he walks in, then the bar is given to him a bit at a time: it wakes, blows, loses one root, then the other. lac_os_souffle: the breath, he stands in the middle. lac_os_rodeur: one prowler alone, he stands still for the first leap, then steps aside when its heart races, walking, then running. lac_os_partie: he plays by himself; lac_os_entiere: the same, but nothing kills him and the bar is a third full at once
        if (sequence.StartsWith("lac_os"))
        {
            Cartes.Choisir = 0; var l = Acte1.TABLE[2]; Vector3 L(float x, float z) => l.centre + l.sens * new Vector3(x, 0, z); void Vers(Vector3 p, Vector3 q) => Aller(o, p, Quaternion.LookRotation(q - p).eulerAngles.y); if (n == 0) { Acte1.Sauter(1); Acte1.Sauter(1); } if (sequence == "lac_os_rodeur" && o.Vie < .99f) notes.Add($"  {n} TOUCHE au bond {bonds}, {++touchesRodeur} en tout"); if (sequence != "lac_os_partie") o.Reprendre(1); if (sequence == "lac_os_entiere" && n == 200) Partie.I.Gagner(.3f); if (n % 4 == 0 && Gueule.I.Close && finOs < 40) { finOs++; notes.Add($"  {n} close {finOs}"); } var A = Coeur.Tous.FirstOrDefault();
            if (sequence == "lac_os_vue") { if (n == 520 && A) { Vector3 b = (A.transform.position - Arene.I.cam.transform.position); b.y = 0; Vers(A.transform.position + b.normalized * 1.8f, A.transform.position + b * 3); } if (n == 90) Vers(L(-2, 12), L(6, 30)); if (n == 150) Partie.I.Gagner(.35f); if (n == 420) Vers(L(1, 22), L(6, 31)); if (n == 480 && A) { Vers(A.transform.position + l.sens * new Vector3(-1.6f, 0, -1.6f), A.transform.position); } if (n is 500 or 540 or 580 && A) A.Blesser(2.4f, Partie.Passe()); if (n == 620 && A) A.Blesser(99, Partie.Passe()); if (n == 760) Vers(L(-1, 17), L(6, 31)); if (n == 860 && A) A.Blesser(99, Partie.Passe()); if (n % 60 == 0) Ecorce.fige = false; }
            if (sequence == "lac_os_souffle") { if (n == 60) { Vers(L(0, 10), L(6, 30)); Partie.I.Gagner(.35f); } if (n > 60 && n % 30 == 0) notes.Add($"  {n} z {(Quaternion.Inverse(l.sens) * (o.transform.position - l.centre)):0.0} vent {Gueule.Vent}"); if (n == 1000) { Gueule.Vent = false; Vers(L(0, 10), L(6, 30)); } if (n == images.LastOrDefault() * 2 - 1) Gueule.Vent = true; }
            if (sequence == "lac_os_rodeur")
            {
                if (n == 60) { Vers(L(-2, 0), L(0, 12)); int k = 0; foreach (var x in Ecorce.Tous.ToArray()) if (!x.rodeur || k++ > 0) x.gameObject.SetActive(false); } var e = Ecorce.Tous.FirstOrDefault(); if (n < 70 || !e) return; if (e.Attaque && !rodait) { bonds++; o.axePilote = bonds > 1 ? Vector2.right : Vector2.zero; o.courirPilote = bonds % 2 == 1; notes.Add($"  {n} bond {bonds}, a {Vector3.Distance(e.transform.position, o.transform.position):0.0} m, vie {o.Vie:0.00}"); } if (!e.Attaque && rodait) o.axePilote = Vector2.zero; rodait = e.Attaque;
                if (n % 20 == 0) notes.Add($"    {n} dist {Vector3.Distance(e.transform.position, o.transform.position):0.0} vitesse {e.Vitesse.magnitude:0.0} attaque {e.Attaque}");
            }
            if (o.Vie <= 0 && !mortOs) { notes.Add($"  {n} MORT, barre {Partie.I.Barre:0.00} reste {Partie.I.Restent}"); } mortOs = o.Vie <= 0; if (n % 60 == 0 && sequence != "lac_os_rodeur") notes.Add($"  {n} reste {Partie.I.Restent} beante {Gueule.I.Beante} rodeurs {Ecorce.Tous.Count(x => x.rodeur && x.Vivant)} attaquent {Ecorce.Tous.Count(x => x.rodeur && x.Attaque)}");
        }
        if (sequence is "lac_partie" or "lac_racines" or "lac_vol" or "lac_coeurs" or "lac_os_partie" or "lac_os_entiere")              // he plays by himself: runs to the closest one and strikes; then to the roots
        {
            Cartes.Choisir = 0; var vers = Vector3.zero; var e = Ecorce.Tous.Where(x => x.Vivant && !x.Elite && !Racines.Separe(x.transform.position, o.transform.position)).OrderBy(x => Vector3.Distance(x.transform.position, o.transform.position)).FirstOrDefault(); bool sortir = Partie.I.Pleine || sequence == "lac_racines"; var coeur = Coeur.Tous.OrderBy(x => Vector3.Distance(x.transform.position, o.transform.position)).FirstOrDefault(); if (sequence == "lac_coeurs") o.Reprendre(1);
            if (sortir) { float s = Acte1.I.Long(o.transform.position); vers = Acte1.I.Point(s + 3, out _) - o.transform.position; if (sequence == "lac_racines" && n == 0) { var p = Acte1.I.Point(Acte1.TABLE[1].s0 - 1, out var d); Aller(o, p, Quaternion.LookRotation(d).eulerAngles.y); } if (sequence == "lac_racines" && n == 480) Pleine(); } else if (coeur) vers = coeur.transform.position - o.transform.position; else if (e) vers = e.transform.position - o.transform.position;
            if (sequence == "lac_coeurs" && Coeur.Tous.Count != resteCoeurs) { resteCoeurs = Coeur.Tous.Count; attendre = n + 260; }
            if (coeur && coeur.Vie != vieCoeur) notes.Add($"    coeur, {t:0.0}s : reste {vieCoeur = coeur.Vie:0.00}, sort {o.sorts.Occupe}, taille {o.Taille:0.00}");
            vers.y = 0; if (n < attendre) { o.axePilote = Vector2.zero; o.tenuPilote = false; return; } if (vers != Vector3.zero) o.cap = Mathf.MoveTowardsAngle(o.cap, Mathf.Atan2(vers.x, vers.z) * Mathf.Rad2Deg, 7); bool pres = sortir ? Racines.Atteint(o) : coeur && Coeur.Devant(o) == coeur || e && Vector3.Distance(e.transform.position, o.transform.position) < 1.05f && Vector3.Dot((e.transform.position - o.transform.position).normalized, o.transform.forward) > .5f || !coeur && vers.magnitude < 1.15f; o.axePilote = pres && o.Frappe ? Vector2.zero : Vector2.up; o.courirPilote = true; o.tenuPilote = pres;
        }
        else if (sequence == "lac_fuite") { if (o.Vie < .5f) { o.Reprendre(1); vieLac = o.Vie; } if (n == 0) o.cap += 90; o.cap += .42f; o.axePilote = Vector2.up; o.courirPilote = true; }      // he runs in a wide circle and never strikes: they must keep coming
        else if (sequence == "lac_grand") { if (n == 0) { Ecorce.fige = true; Arene.I.distance = 6; Ecorce.Tous.First(x => !x.Elite).Placer(o.transform.position + Quaternion.Euler(0, o.cap, 0) * Vector3.forward * .95f, 2.3f); } o.tenuPilote = n is > 20 and < 200; }      // a big one struck again and again: recoil, bark, gashes
        foreach (var x in Ecorce.Tous) if (x.Vivant) vivantsLac.Add(x); else if (vivantsLac.Remove(x)) mortsLac++; if (o.Vie < vieLac - .01f) coupsLac++; vieLac = o.Vie;
        if (n % 120 == 0) notes.Add($"  {t:0}s barre {Partie.I.Barre:0.00} taille {o.Base * Orc.HAUT:0.000} vie {o.Vie:0.00} coups recus {coupsLac} morts {mortsLac} petits {Ecorce.Tous.Count(x => x.Vivant && x.Ech < .6f)} (dont {Ecorce.Tous.Count(x => x.Vivant && x.Ech < .6f && x.Mage)} lanceurs) grands {Ecorce.Tous.Count(x => x.Vivant && x.Ech > .6f && !x.Elite)} chaine {Partie.Coups} cartes {string.Join("", Enumerable.Range(0, 9).Select(Partie.I.Niveau))} coeurs {Coeur.Tous.Count} ferme {Racines.I.Ferme} s {Acte1.I.Long(o.transform.position):0.0} / {Acte1.TABLE[1].s0 + 6.2f:0.0}");
    }

    /// His sizes, in metres over his full height.
    static readonly float[] TAILLES = { 1, .75f / Orc.HAUT, 1.1f / Orc.HAUT, 1.5f / Orc.HAUT }; Vector3[] appuis; Vector3 la; float glisse, chemin; readonly Vector3[] mesures = new Vector3[4]; Transform[] membres;
    static void Aller(Orc o, Vector3 p, float cap) { var c = o.GetComponent<CharacterController>(); c.enabled = false; o.cap = cap; o.transform.SetPositionAndRotation(p, Quaternion.Euler(0, cap, 0)); c.enabled = true; Arene.I.Rejoindre(); }
    /// "taille": at each size he stands, then runs. Height of his head, distance of the camera, slide of the foot on the floor for one metre run: all of them must follow his size, the slide must not change.
    void Mesurer(Orc o)
    {
        const int PAS = 200; int k = n / PAS, i = n % PAS; membres ??= new[] { "head", "L_foot", "R_foot" }.Select(x => o.animator.GetComponentsInChildren<Transform>().First(y => y.name == x)).ToArray(); var pieds = new[] { membres[1].position, membres[2].position };
        if (n > 0 && i == 0) { mesures[k - 1].z = glisse / Mathf.Max(chemin, .01f); glisse = chemin = 0; }
        if (k == 4) { for (int j = 1; j < 4; j++) { float t = TAILLES[j], a = mesures[j].x / mesures[0].x / t, b = mesures[j].y / mesures[0].y / t, c = mesures[j].z / mesures[0].z; notes.Add($"{(Mathf.Abs(a - 1) < .05f && Mathf.Abs(b - 1) < .05f && c < 1.1f ? "ok" : "RATE")} : {t * Orc.HAUT:0.00} m, tete a {mesures[j].x:0.00} m (x{a:0.00}), camera a {mesures[j].y:0.00} m (x{b:0.00}), glissement {mesures[j].z * 100:0.0} cm par metre (x{c:0.00})"); } notes.Add($"taille 1 : tete a {mesures[0].x:0.00} m, camera a {mesures[0].y:0.00} m, glissement {mesures[0].z * 100:0.0} cm par metre"); prochaine = images.Length; return; }
        if (i == 0) { Aller(o, Vector3.zero, 0); o.Grandeur = TAILLES[k]; } if (i == 80) mesures[k] = new(membres[0].position.y, Vector3.Distance(Arene.I.cam.transform.position, o.transform.position), 0); o.axePilote = i > 80 ? Vector2.up : Vector2.zero; o.courirPilote = true;
        if (i > 120) { int b = pieds[0].y < pieds[1].y ? 0 : 1; var d = pieds[b] - appuis[b]; d.y = 0; if (Mathf.Max(appuis[b].y, pieds[b].y) < .155f * o.Taille) { glisse += d.magnitude; chemin += Vector3.Distance(la, o.transform.position); } } appuis = pieds; la = o.transform.position;
    }
    /// "portee": the three blows into a row of ten husks straight ahead, one every 1.8 m times his size. How many fall must be the same at each size, one or two more when he is small: a body is as wide for a small blade.
    readonly HashSet<Ecorce> morts = new(); readonly int[] tues = new int[4];
    void Atteindre(Orc o)
    {
        const int PAS = 210; int k = n / PAS, i = n % PAS; if (i == 0 && k > 0) { tues[k - 1] = morts.Count; morts.Clear(); }
        if (k == 4) { for (int j = 0; j < 4; j++) notes.Add($"{(tues[j] >= tues[0] && tues[j] <= tues[0] + 2 && tues[0] is > 2 and < 9 ? "ok" : "RATE")} : {TAILLES[j] * Orc.HAUT:0.00} m, {tues[j]} tues, jusqu'a {tues[j] * 1.8f * TAILLES[j]:0.0} m"); prochaine = images.Length; return; }
        if (i == 0) { Aller(o, Vector3.zero, 0); o.Grandeur = TAILLES[k]; o.Grandir(99); for (int j = 0; j < Ecorce.Tous.Count; j++) Ecorce.Tous[j].Placer(Vector3.forward * ((j + 1) * 1.8f * TAILLES[k])); }
        o.clicPilote = i is 20 or 32 or 60; if (i > 20) foreach (var e in Ecorce.Tous) if (!e.Debout) morts.Add(e);
    }
    /// "lieux": the eight places, then ten metres from the gate, at the four sizes. One picture for each: 25, 55, 85... up to 1075.
    void Visiter(Orc o)
    {
        if (n % 60 != 0) return; int k = n / 60; if (k % 4 == 0 && k < 32) Acte1.Sauter(k == 0 ? 0 : 1); if (k == 32) { var g = Acte1.TABLE[^1]; Aller(o, g.centre - g.sens * Vector3.forward * 10, g.sens.eulerAngles.y); } o.Grandeur = TAILLES[k % 4];
    }
    /// One spell at a time, then all of them. The monsters are put where they can be seen from behind the orc.
    void Sortileges(Orc o)
    {
        void Mettre(params Vector3[] l) { for (int i = 0; i < Ecorce.Tous.Count; i++) if (i < l.Length) Ecorce.Tous[i].Placer(l[i]); }
        if (n == 0) { o.cap = 0; foreach (var e in Ecorce.Tous) e.Enchanter(false); }
        o.sorts.souris = new Vector2(960, 700);
        if (sequence == "face")                                                  // the gestures from the front, the gag from close, the surf from the side
        {
            if (n == 0) { Mettre(new(-3, 0, 12), new(2.2f, 0, 5.5f)); Ecorce.Tous[1].Enchanter(true); } var a = o.transform.position; var e = Ecorce.Tous[1].transform.position; int k = n < 150 ? 0 : n < 290 ? 1 : 2;
            Arene.I.recul = new[] { new Vector3(-.75f, .10f, 1), new Vector3(-.75f, .10f, -.6f), new Vector3(1, .12f, -.25f) }[k].normalized; Arene.I.distanceVideo = new[] { 8f, 6.5f, 9f }[k]; Arene.I.viseeFixe = (k == 1 ? e : a) + Vector3.up * 1.35f; o.sorts.touche = n switch { 20 => 1, 70 => 2, 200 => 3, 300 => 4, _ => 0 }; if (n == 20) Ecorce.fige = true; if (n == 150) Ecorce.fige = false; if (n > 299) o.axePilote = Vector2.up;
        }
        else if (sequence == "cri") { if (n == 0) Mettre(new(-3, 0, 4), new(2.5f, 0, 5), new(5, 0, 8), new(-6, 0, 9), new(0, 0, 11)); o.axePilote = n < 60 ? Vector2.up : Vector2.zero; o.courirPilote = true; if (n == 30) o.sorts.touche = 1; }
        else if (sequence is "armure" or "armure_pres") { if (n == 0 && sequence != "armure") Arene.I.distance = 4.4f; if (n == 0) Mettre(new(-1.5f, 0, 3), new(1.7f, 0, 3.4f), new(0, 0, 6)); if (n == 20) o.sorts.touche = 2; o.axePilote = n is > 60 and < 110 ? Vector2.right : Vector2.zero; o.clicPilote = n == 300; if (n % 10 == 0 && n < 240) notes.Add($"  {n} {o.sorts.colosse.Etat}"); }
        else if (sequence == "colosse") { if (n == 0) Mettre(new(-1.5f, 0, 9), new(1.7f, 0, 9.4f), new(0, 0, 13)); if (n is 20 or 130) o.sorts.touche = n == 20 ? 2 : 4; o.axePilote = n is > 70 and < 160 ? Vector2.up : Vector2.zero; o.courirPilote = true; o.tenuPilote = n is > 175 and < 260; }      // he runs in it, surfs, then the three blows
        else if (sequence == "bande") { if (n == 0) { Mettre(new(1.5f, 0, 7), new(-3, 0, 6)); Ecorce.Tous[0].Enchanter(true); } if (n == 110) o.sorts.touche = 3; if (o.Sonne && !touche) notes.Add($"  {n} touche par {(Ecorce.Tous.Exists(x => x.Attaque) ? "griffes ou boule" : "boule")}"); touche = o.Sonne; }
        else if (sequence == "horde") { if (n == 0) { Arene.I.Peupler(60); for (int i = 0; i < Ecorce.Tous.Count; i++) Ecorce.Tous[i].Placer(Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * (4 + i * .17f)); } o.sorts.touche = n switch { 60 => 2, 90 => 1, 170 => 4, _ => 0 }; if (n > 165) o.axePilote = Vector2.up; o.tenuPilote = n > 185; }
        else if (sequence is "tornade" or "lacher" or "glissade" or "meute")      // still for a second, then he walks with it; "lacher": let go early, then a blow; "glissade": the surf cuts it; "meute": sixty of them, armour on
        {
            if (n == 0) { if (sequence == "meute") Arene.I.Peupler(60); for (int i = 0; i < Ecorce.Tous.Count; i++) Ecorce.Tous[i].Placer(sequence == "meute" ? Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * (4 + i * .17f) : Quaternion.Euler(0, i * 77 - 60, 0) * Vector3.forward * (3.4f + i * 1.1f)); }
            o.sorts.touche = n == 20 || n == 150 && sequence == "lacher" ? 5 : n == 6 && sequence == "meute" ? 2 : n == 340 && sequence == "glissade" ? 4 : 0; o.clicPilote = n == 172 && sequence == "lacher"; o.axePilote = n is > 90 and < 520 ? Vector2.up : Vector2.zero; o.courirPilote = true;
        }
        else if (sequence == "salve_horde") { if (n == 0) { Arene.I.Peupler(60); for (int i = 0; i < Ecorce.Tous.Count; i++) Ecorce.Tous[i].Placer(Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * (5 + i * .22f)); } o.axePilote = n is < 40 or > 175 ? Vector2.up : Vector2.zero; o.courirPilote = true; o.sorts.touche = n == 40 ? 6 : 0; if (n is > 60 and < 120) o.cap += .8f; o.clicPilote = n == 172; }   // real play: he runs into sixty of them, casts, turns the view during the coil, then strikes
        else if (sequence is "salve" or "salve_face")                            // three rows of them ahead; "salve_face": alone, from the front and close, to judge the pose
        {
            bool face = sequence == "salve_face"; if (n == 0) { for (int i = 0; i < Ecorce.Tous.Count; i++) Ecorce.Tous[i].Placer(face ? new(-3 + i, 0, 60) : new((i * 5 % 11 - 5) * 1.4f, 0, 5 + i * 2)); } if (face) { Ecorce.fige = true; Arene.I.recul = new Vector3(.75f, .16f, 1).normalized; Arene.I.distanceVideo = 7.5f; Arene.I.viseeFixe = o.transform.position + Vector3.up * 1.3f; } o.sorts.touche = n == 20 ? 6 : 0;
        }
        else if (sequence.StartsWith("lien")) Lier(o);
        else if (sequence is "acier" or "acier_court" or "acier_horde" or "acier_face" or "acier_cote")      // held to the end, tapped, against sixty, then alone from the front and close to the flat
        {
            bool seul = sequence is "acier_face" or "acier_cote"; if (n == 0) { if (sequence == "acier_horde") Arene.I.Peupler(60); for (int i = 0; i < Ecorce.Tous.Count; i++) Ecorce.Tous[i].Placer(seul ? new(-3 + i, 0, 60) : sequence == "acier_horde" ? Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * (5 + i * .22f) : new((i * 5 % 11 - 5) * .9f, 0, 6 + i * 1.5f)); }
            if (seul) { Ecorce.fige = true; Arene.I.recul = (sequence == "acier_face" ? new Vector3(-.8f, .20f, 1) : new Vector3(-.8f, .30f, -.6f)).normalized; Arene.I.distanceVideo = sequence == "acier_face" ? 11 : 6.5f; Arene.I.viseeFixe = o.transform.position + Vector3.up * 1.6f + (sequence == "acier_cote" ? new Vector3(3, -1, -3.6f) : Vector3.back); }
            o.sorts.touche = n == 20 ? 8 : 0; o.sorts.tenir = n >= 20 && n < (sequence == "acier_court" ? 30 : 130); if (n > 20 && n % 4 == 0 && o.sorts.acier.Tient) notes.Add($"  {n} {o.sorts.acier.Etat}");
        }
        else if (sequence == "profil")                                           // the same from the front and close, to judge the pose
        {
            if (n == 0) Mettre(new Vector3(-3, 0, 12)); Ecorce.fige = true; Arene.I.recul = new Vector3(-.75f, .16f, 1).normalized; Arene.I.distanceVideo = 7.5f; Arene.I.viseeFixe = o.transform.position + Vector3.up * 1.5f; o.sorts.touche = n == 20 ? 5 : 0;
        }
        else if (sequence == "surf") { if (n == 0) Mettre(new(-.6f, 0, 5.6f), new(.7f, 0, 6.6f), new(-.4f, 0, 10.6f), new(1.3f, 0, 10.8f)); if (n == 20) o.sorts.touche = 4; o.axePilote = Vector2.up; o.courirPilote = true; o.clicPilote = n is 46 or 60; }
        else { if (n == 0) { Mettre(new(-3, 0, 5), new(3, 0, 6), new(0, 0, 8.5f), new(-6, 0, 9)); Ecorce.Tous[2].Enchanter(true); } o.courirPilote = true; o.sorts.touche = n switch { 60 => 1, 90 => 2, 130 => 3, 200 => 4, _ => 0 }; o.axePilote = n is > 190 and < 240 ? Vector2.up : Vector2.zero; o.tenuPilote = n > 222; }
    }
    /// The link. "lien": eight of them ahead, then the first blow; "lien_ecrase": the slam; "lien_vite": he does not wait, a click while the thread jumps, one while they are dragged; "lien_face": from the front and close; "lien_course": he runs, then the surf goes through them; "lien_dos": all around him; "lien_seul": he does nothing, the beads come home; "lien_horde": sixty of them.
    void Lier(Orc o)
    {
        bool face = sequence == "lien_face", dos = sequence == "lien_dos", horde = sequence == "lien_horde", court = sequence is "lien_course" or "lien_horde"; var L = o.sorts.lien;
        if (n == 0) { if (horde) Arene.I.Peupler(60); for (int i = 0; i < Ecorce.Tous.Count; i++) { Ecorce.Tous[i].Placer(horde || dos ? Quaternion.Euler(0, i * 137.5f, 0) * Vector3.forward * (5 + i * (dos ? .7f : .22f)) : new(new[] { 1.5f, -2.5f, 4.5f, -5, 0, 6.5f, -7, 2.5f, -30, 30 }[i], 0, new[] { 7, 8.5f, 9.5f, 11, 11.5f, 13, 13.5f, 14.5f, 30, 30 }[i])); Ecorce.Tous[i].Enchanter(i == 3); } }
        if (face) { Arene.I.recul = new Vector3(-.80f, .14f, 1).normalized; Arene.I.distanceVideo = 7; Arene.I.viseeFixe = o.transform.position + Vector3.up * 1.4f; } var p = Arene.I.cam.WorldToScreenPoint(Ecorce.Tous[0].Buste); o.sorts.souris = new Vector2(p.x, p.y); o.sorts.touche = n == 20 ? 7 : n == 112 && sequence == "lien_course" ? 4 : 0; o.axePilote = court || dos && n > 130 ? Vector2.up : Vector2.zero; o.courirPilote = true;
        o.clicPilote = n == 104 && (sequence is "lien" or "lien_dos" or "lien_horde") || n is 50 or 72 && sequence == "lien_vite"; o.tenuPilote = sequence == "lien_ecrase" && n > 104 && n < 190; if (n is >= 20 and < 340 && n % 6 == 0) notes.Add($"  {n} {L.Etat} distances {string.Join(" ", Ecorce.Tous.Where(e => e.Vivant && (e.lie || n > 100 && n < 130)).Take(8).Select(e => Vector3.Distance(e.transform.position, o.transform.position).ToString("0.0")))}");
    }
    /// "rayon_audit": freezes the beam 10 frames before the first picture, then hides one layer at a time, 14 frames each. The first and the last hide nothing: their pictures must be the same.
    List<(string nom, System.Action<bool> cacher)> couches;
    void AuditerRayon(Orc o)
    {
        const int PAS = 14; int k = n - (int)(images[0] * 2 - 10); if (k < 0) return; Time.timeScale = 0; if (couches == null)
        {
            var y = o.veuve.rayon; System.Action<bool> R(params Renderer[] l) => b => { foreach (var x in l) x.forceRenderingOff = b; }; System.Action<bool> L(Light l) { var c = l.color; return b => l.color = b ? Color.black : c; } System.Action<bool> G(string nom) { var v = Shader.GetGlobalVector(nom); return b => Shader.SetGlobalVector(nom, b ? new Vector4(v.x, v.y, v.z, 0) : v); }
            var blocs = y.GetComponentsInChildren<MeshRenderer>().Where(x => x.name == "Bloc").Cast<Renderer>().ToArray(); couches = new() { ("temoin", _ => { }), ("faisceau", R(y.faisceau)), ("globe", R(y.globe)), ("halo et anneaux", R(y.disque)) };
            foreach (var p in new[] { y.etincelles, y.echardes, y.pierres, y.feuilles, y.poudre, y.halo }) couches.Add(($"{p.name} x{p.particleCount}", R(p.GetComponent<Renderer>()))); couches.Add(("lampe", L(y.lampe))); couches.Add(("eclat", L(y.eclat))); couches.Add(("lumiere du rayon", G("_RayonA"))); couches.Add(("sillon", G("_SillonV"))); couches.Add(($"blocs x{blocs.Length}", R(blocs))); var tout = couches.Skip(1).Select(x => x.cacher).ToArray(); couches.Add(("tout", b => { foreach (var x in tout) x(b); })); couches.Add(("temoin 2", _ => { }));
        }
        int e = k / PAS; if (k % PAS != 0) return; if (e > 0 && e <= couches.Count) { couches[e - 1].cacher(false); var d = durees.Skip(durees.Count - PAS + 4).Select(x => x.ms).OrderBy(x => x).ToList(); notes.Add($"COUCHE {e - 1} {d[d.Count / 2]:0.00} ms sans {couches[e - 1].nom}"); } if (e < couches.Count) couches[e].cacher(true); else { Time.timeScale = 1; prochaine = images.Length; }
    }
    /// "monstres": they come out of the mist and claw a motionless orc, then it fights back.
    int coups; bool touche; Vector3 ou;
    void Monstres(Orc o, float t)
    {
        var e = Ecorce.Tous.Where(x => x.Vivant).OrderBy(x => Vector3.Distance(x.transform.position, o.transform.position)).FirstOrDefault(); float d = e ? Vector3.Distance(e.transform.position, o.transform.position) : 99; if (n % 60 == 0) notes.Add($"  {t:0}s vivants {Ecorce.Tous.Count(x => x.Vivant)} attaquent {Ecorce.Tous.Count(x => x.Attaque)} plus proche {d:0.00} m, coups encaisses {coups}, orc en {o.transform.position}");
        bool r = o.Sonne; if (r && !touche) { coups++; ou = o.transform.position; notes.Add($"  {t:0.00}s griffes a {d:0.00} m"); } if (!r && touche) notes.Add($"  {t:0.00}s recul de {Vector3.Distance(ou, o.transform.position):0.00} m"); touche = r;
        if (e && t > 17) { var v = e.transform.position - o.transform.position; o.cap = Mathf.MoveTowardsAngle(o.cap, Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg, 6); o.tenuPilote = d < 3.1f; }
    }
    /// "detail": freezes the frame images[0] of the combo, then hides one thing at a time to learn what it costs.
    List<(string nom, System.Action<bool> cacher)> essais; int gele = -1;
    void Detail(Orc o)
    {
        const int PAS = 14; if (gele < 0) { o.clicPilote = n == 0 || n == 12 || n == 40; if (o.V < images[0]) return; gele = n; Time.timeScale = 0; }
        if (essais == null)
        {
            essais = new() { ("rien", _ => { }) }; foreach (var g in FindObjectsByType<Renderer>(FindObjectsInactive.Exclude).Where(x => x.enabled).GroupBy(x => x.sharedMaterial.name).ToList()) { var l = g.ToList(); essais.Add(($"{g.Key} x{l.Count}", b => l.ForEach(x => x.forceRenderingOff = b))); }
            var post = GameObject.Find("Post"); essais.Add(("bloom", b => post.SetActive(!b))); foreach (var l in FindObjectsByType<Light>(FindObjectsInactive.Exclude).Where(x => x.enabled && x.type == LightType.Point).ToList()) essais.Add(("lampe " + l.name, b => l.color = b ? Color.black : Color.white)); var key = RenderSettings.sun; essais.Add(("ombres", b => key.shadows = b ? LightShadows.None : LightShadows.Soft)); essais.Add(("toutes les transparences", b => { foreach (var x in FindObjectsByType<Renderer>(FindObjectsInactive.Exclude)) if (x.sharedMaterial.name.StartsWith("MAT_FX")) x.forceRenderingOff = b; })); essais.Add(("rien (2)", _ => { }));
        }
        int k = n - gele, e = k / PAS; if (k % PAS == 0) { if (e > 0) { essais[e - 1].cacher(false); var d = durees.Skip(durees.Count - PAS + 4).Select(x => x.ms).OrderBy(x => x).ToList(); notes.Add($"{d[d.Count / 2],6:0.0} ms sans {essais[e - 1].nom}"); } if (e < essais.Count) essais[e].cacher(true); else { Time.timeScale = 1; prochaine = images.Length; } }
    }
    void LateUpdate()
    {
        var p = Orc.I.transform.position; float x = sequence == "combo" ? Orc.I.V : n / 2f;
        if (sequence != "detail" && prochaine < images.Length && x >= images[prochaine] - .01f) { aPrendre = true; note = $"{images[prochaine]} V={Orc.I.V:0.00} pos={p} corps={Orc.I.transform.eulerAngles.y:0} cap={Orc.I.cap:0} zoom={Arene.I.distance:0.0} incl={Arene.I.inclinaison:0} orbite={Arene.I.Orbite} coup={Orc.I.CoupActuel} frappe={Orc.I.Frappe} debout={Ecorce.Tous.Count(m => m.Debout)} vitesse={(p - avant).magnitude * 60:0.00}" + (Orc.I.sorts.tornade.Poids > 0 ? $" P={Orc.I.sorts.tornade.P:0.00} {Orc.I.sorts.tornade.Lame}" : "") + (sequence == "reel" ? $" W={Keyboard.current?.wKey.isPressed} Maj={Keyboard.current?.shiftKey.isPressed} clic={Mouse.current?.leftButton.isPressed} pilote={Orc.I.pilote}" : ""); }
        avant = p; dtVu = Time.deltaTime; if (!traine) traine = FindAnyObjectByType<Traine>(); if (n > 2 && !Orc.I.Frappe) lame.Add((n, traine.Bas * 1000, traine.Force)); Geste();
    }
    /// Outside the blows: how fast the blade turns around the orc, and how close it comes to the axes of the trunk and of the legs.
    void Geste()
    {
        os ??= new[] { "pelvis", "spine_03", "L_leg_upper", "L_leg_lower", "L_leg_lower", "L_foot", "R_leg_upper", "R_leg_lower", "R_leg_lower", "R_foot" }.Select(x => Orc.I.GetComponentsInChildren<Transform>().First(y => y.name == x)).ToArray();
        var q = Quaternion.Inverse(Orc.I.transform.rotation) * traine.main.rotation; float best = 9; foreach (var b in traine.bords) { var p = traine.main.TransformPoint(b); for (int i = 0; i < os.Length; i += 2) { Vector3 a = os[i].position, ab = os[i + 1].position - a; best = Mathf.Min(best, Vector3.Distance(p, a + ab * Mathf.Clamp01(Vector3.Dot(p - a, ab) / ab.sqrMagnitude))); } }
        gestes.Add((n, gestes.Count > 0 && gestes[^1].n == n - 1 ? Quaternion.Angle(lameAvant, q) : 0, best)); lameAvant = q;
    }
    readonly Dictionary<Renderer, int> suivies = new();                                              // layers of the spells that belong to nobody, and how many pictures each spent with its box more than 30 m from him
    void Finir()
    {
        if (sequence == "loin") { string Noms(int k) => string.Join(", ", suivies.Where(x => x.Value >= k).Select(x => x.Key.name.Split(' ')[0]).Distinct().OrderBy(x => x)); notes.Add($"{(Noms(4) == "" ? "ok" : "RATE")} : boite loin de lui [{Noms(4)}] sur [{Noms(0)}]"); }      // up to three pictures: a slab is switched on one picture before it is put down
        Time.captureDeltaTime = 0; Time.fixedDeltaTime = fixe; InputSystem.settings.backgroundBehavior = fond; InputSystem.settings.editorInputBehaviorInPlayMode = vue; Orc.I.pilote = Ecorce.fige = false; Arene.I.viseeFixe = null; Arene.I.cam.targetTexture = null; courant = null; var d = durees.Select(x => x.ms).OrderBy(x => x).ToList();
        notes.Add("  pires images : " + string.Join(", ", pires.Skip(2).OrderByDescending(x => x.ms).Take(9).OrderBy(x => x.n).Select(x => $"{x.n} {x.ms:0} ms{(x.coupe > 0 ? $" dont coupe {x.coupe:0.0}" : "")}{(x.gc > 0 ? " +memoire" : "")}"))); notes.Add($"1080p, processeur + carte graphique : mediane {d[d.Count / 2]:0.0} ms, 95% sous {d[d.Count * 95 / 100]:0.0} ms, pire {d[^1]:0.0} ms sur {d.Count} images"); foreach (var g in durees.GroupBy(x => (int)(x.t * 2))) notes.Add($"  {g.Key / 2f:0.0}s V={g.First().V:0} : {g.Average(x => x.ms):0.0} ms, max {g.Max(x => x.ms):0.0}, pas {g.Max(x => x.dt) * 1000:0.0} ms");
        if (lame.Count > 0) { var lo = lame.OrderBy(x => x.bas).First(); var hi = lame.OrderBy(x => x.bas).Last(); notes.Add($"lame hors combo : point le plus bas de {lo.bas:0} mm (image {lo.n}) a {hi.bas:0} mm (image {hi.n}), {lame.Count(x => x.bas is < -30 or > 45) * 100f / lame.Count:0.0}% des images hors contact, force max {lame.Max(x => x.force):0.00}"); }
        if (gestes.Count > 0) { var a = gestes.OrderBy(x => -x.tour).Take(4).ToList(); var b = gestes.OrderBy(x => x.corps).First(); notes.Add($"lame : rotation max par image {string.Join(", ", a.Select(x => $"{x.tour:0} deg (image {x.n})"))}, au plus pres des os {b.corps * 100:0} cm (image {b.n})"); }
        File.WriteAllLines(Path.Combine(dossier, "fini.txt"), notes); Destroy(rt); Destroy(gameObject);
    }
}
#endif
