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
    static Essai courant; static float fixe; static InputSettings.BackgroundBehavior fond; static InputSettings.EditorInputBehaviorInPlayMode vue; string dossier, sequence, note; float[] images; int n = -1, prochaine; bool aPrendre; float dtVu; Vector3 avant; RenderTexture rt; Texture2D tx, un; readonly List<string> notes = new(); readonly List<(int n, float bas, float force)> lame = new(); Traine traine; readonly List<(int n, float tour, float corps)> gestes = new(); Quaternion lameAvant; Transform[] os; readonly List<(float t, float V, double ms, float dt)> durees = new(); readonly System.Diagnostics.Stopwatch chrono = new();

    public static void Lancer(string sequence, string dossier, string images, bool cadreVideo)
    {
        var e = courant = new GameObject("Essai").AddComponent<Essai>(); e.dossier = dossier; e.sequence = sequence; e.images = images.Split(',').Select(x => float.Parse(x, System.Globalization.CultureInfo.InvariantCulture)).ToArray();
        e.rt = new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; e.tx = new Texture2D(1920, 1080, TextureFormat.RGB24, false); e.un = new Texture2D(1, 1, TextureFormat.RGB24, false); Arene.I.cam.targetTexture = e.rt;
        Application.runInBackground = true; fond = InputSystem.settings.backgroundBehavior; vue = InputSystem.settings.editorInputBehaviorInPlayMode; if (sequence.EndsWith("reel")) { InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus; InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; }   // this editor runs without the focus
        fixe = Time.fixedDeltaTime; Time.fixedDeltaTime = 1 / 60f;                       // Step() advances by the fixed step
         Orc.I.pilote = !sequence.EndsWith("reel"); if (cadreVideo) Arene.I.viseeFixe = new Vector3(.15f, 1.66f, 2.05f);
        if (sequence.EndsWith("reel")) { Time.captureDeltaTime = 1 / 60f; return; }                   // while paused, the devices talk to the editor and not to the game
        EditorApplication.isPaused = true; for (int i = 0; i < 2700 && courant; i++) EditorApplication.Step(); EditorApplication.isPaused = false;
    }
    void Update()
    {
        // the picture of the previous frame is ready: reading one pixel waits for the graphics card, so the time covers processor and graphics together
        var a = RenderTexture.active; RenderTexture.active = rt; un.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); if (n > 2) durees.Add((n / 60f, Orc.I.V, chrono.Elapsed.TotalMilliseconds, dtVu));
        if (aPrendre) { tx.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0); File.WriteAllBytes(Path.Combine(dossier, $"{prochaine++:00}.png"), tx.EncodeToPNG()); notes.Add(note); aPrendre = false; }
        RenderTexture.active = a; if (prochaine >= images.Length) { Finir(); return; } chrono.Restart(); n++; Jouer(Orc.I, n / 60f);
    }
    void Jouer(Orc o, float t)
    {
        if (sequence == "detail") { Detail(o); return; }
        if (n == 0) { Ecorce.fige = sequence is not ("monstres" or "reel" or "rayon_jeu" or "rayon_reel"); if (sequence == "combo") for (int i = 0; i < 3; i++) { var p = o.donnees.contacts[i].p; p.y = 0; Ecorce.Tous[i].Placer(p); } }   // on the three hits of the video
        if (sequence == "combo") o.clicPilote = n == 0 || n == 12 || n == 40;
        else if (sequence == "un") o.clicPilote = n == 0;
        else if (sequence == "monstres") Monstres(o, t);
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
        else if (sequence == "rayon_jeu")                                       // a real fight: she casts whenever she can, facing the closest husk, then the orc comes back
        {
            if (n == 0) Veuve.Basculer(o); var e = Ecorce.Tous.Where(x => x.Vivant).OrderBy(x => Vector3.Distance(x.transform.position, o.transform.position)).FirstOrDefault(); if (e) { var v = e.transform.position - o.transform.position; o.cap = Mathf.MoveTowardsAngle(o.cap, Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg, 2); }
            if (n < 1500) o.clicPilote = n > 300 && n % 10 == 0; else { if (!o.veuve || n == 1500) o.tenuPilote = n > 1530; o.clicPilote = false; if (n >= 1500 && o.veuve) Veuve.Basculer(o); }
            if (n % 60 == 0) notes.Add($"  {t:0}s vivants {Ecorce.Tous.Count(x => x.Vivant)} attaquent {Ecorce.Tous.Count(x => x.Attaque)} tir {o.veuve && o.veuve.Incante} veuve {(bool)o.veuve} choc {o.Sonne}");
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
        else if (sequence == "reel")                                             // the real devices, through the Input System
        {
            // run, side step with D, right button drag while walking, wheel back, walk backwards, two clicks, half a turn of free look with the middle button, then run: the camera goes back behind
            var k = new KeyboardState(); if (n < 60 || n is >= 100 and < 130 or >= 280 and < 330) k.Press(Key.W); if (n is >= 100 and < 130) k.Press(Key.LeftShift); if (n is >= 60 and < 90) k.Press(Key.D); if (n is >= 150 and < 180) k.Press(Key.S); InputSystem.QueueStateEvent(Keyboard.current, k);
            var m = new MouseState { position = new Vector2(960, 540) }; if (n is >= 100 and < 130) { m = m.WithButton(MouseButton.Right); m.delta = new Vector2(-10, 4); } if (n is >= 140 and < 145) m.scroll = new Vector2(0, -1); if (n is 190 or 191 or 205 or 206) m = m.WithButton(MouseButton.Left); if (n is >= 240 and < 270) { m = m.WithButton(MouseButton.Middle); m.delta = new Vector2(40, 3); } InputSystem.QueueStateEvent(Mouse.current, m);
        }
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
        if (sequence != "detail" && prochaine < images.Length && x >= images[prochaine] - .01f) { aPrendre = true; note = $"{images[prochaine]} V={Orc.I.V:0.00} pos={p} corps={Orc.I.transform.eulerAngles.y:0} cap={Orc.I.cap:0} zoom={Arene.I.distance:0.0} incl={Arene.I.inclinaison:0} orbite={Arene.I.Orbite} coup={Orc.I.CoupActuel} frappe={Orc.I.Frappe} debout={Ecorce.Tous.Count(m => m.Debout)} vitesse={(p - avant).magnitude * 60:0.00}" + (sequence == "reel" ? $" W={Keyboard.current?.wKey.isPressed} Maj={Keyboard.current?.shiftKey.isPressed} clic={Mouse.current?.leftButton.isPressed} pilote={Orc.I.pilote}" : ""); }
        avant = p; dtVu = Time.deltaTime; if (!traine) traine = FindAnyObjectByType<Traine>(); if (n > 2 && !Orc.I.Frappe) lame.Add((n, traine.Bas * 1000, traine.Force)); Geste();
    }
    /// Outside the blows: how fast the blade turns around the orc, and how close it comes to the axes of the trunk and of the legs.
    void Geste()
    {
        os ??= new[] { "pelvis", "spine_03", "L_leg_upper", "L_leg_lower", "L_leg_lower", "L_foot", "R_leg_upper", "R_leg_lower", "R_leg_lower", "R_foot" }.Select(x => Orc.I.GetComponentsInChildren<Transform>().First(y => y.name == x)).ToArray();
        var q = Quaternion.Inverse(Orc.I.transform.rotation) * traine.main.rotation; float best = 9; foreach (var b in traine.bords) { var p = traine.main.TransformPoint(b); for (int i = 0; i < os.Length; i += 2) { Vector3 a = os[i].position, ab = os[i + 1].position - a; best = Mathf.Min(best, Vector3.Distance(p, a + ab * Mathf.Clamp01(Vector3.Dot(p - a, ab) / ab.sqrMagnitude))); } }
        gestes.Add((n, gestes.Count > 0 && gestes[^1].n == n - 1 ? Quaternion.Angle(lameAvant, q) : 0, best)); lameAvant = q;
    }
    void Finir()
    {
        Time.captureDeltaTime = 0; Time.fixedDeltaTime = fixe; InputSystem.settings.backgroundBehavior = fond; InputSystem.settings.editorInputBehaviorInPlayMode = vue; Orc.I.pilote = Ecorce.fige = false; Arene.I.viseeFixe = null; Arene.I.cam.targetTexture = null; courant = null; var d = durees.Select(x => x.ms).OrderBy(x => x).ToList();
        notes.Add($"1080p, processeur + carte graphique : mediane {d[d.Count / 2]:0.0} ms, 95% sous {d[d.Count * 95 / 100]:0.0} ms, pire {d[^1]:0.0} ms sur {d.Count} images"); foreach (var g in durees.GroupBy(x => (int)(x.t * 2))) notes.Add($"  {g.Key / 2f:0.0}s V={g.First().V:0} : {g.Average(x => x.ms):0.0} ms, max {g.Max(x => x.ms):0.0}, pas {g.Max(x => x.dt) * 1000:0.0} ms");
        if (lame.Count > 0) { var lo = lame.OrderBy(x => x.bas).First(); var hi = lame.OrderBy(x => x.bas).Last(); notes.Add($"lame hors combo : point le plus bas de {lo.bas:0} mm (image {lo.n}) a {hi.bas:0} mm (image {hi.n}), {lame.Count(x => x.bas is < -30 or > 45) * 100f / lame.Count:0.0}% des images hors contact, force max {lame.Max(x => x.force):0.00}"); }
        if (gestes.Count > 0) { var a = gestes.OrderBy(x => -x.tour).Take(4).ToList(); var b = gestes.OrderBy(x => x.corps).First(); notes.Add($"lame : rotation max par image {string.Join(", ", a.Select(x => $"{x.tour:0} deg (image {x.n})"))}, au plus pres des os {b.corps * 100:0} cm (image {b.n})"); }
        File.WriteAllLines(Path.Combine(dossier, "fini.txt"), notes); Destroy(rt); Destroy(gameObject);
    }
}
#endif
