using System;
using System.Collections;
using UnityEngine;
using UnityEngine.LowLevel;
using UnityEngine.PlayerLoop;

/// What is seen while Orc.Start gets everything ready: one of three pictures, drawn by lot at each launch, whose loading bar is a thing of the game. The blade heats up, eight moons light one by one, light climbs between the leaves of the gate.
/// Each is two pictures of the same view, nothing ready and all ready, and a map that says at which share of the work each point goes from one to the other: Resources/Chargement.
/// Meanwhile the game stands still: no Update runs, so nothing uses what is only half ready.
public class Chargement : MonoBehaviour
{
    static readonly string[] VUES = { "Lame", "Lunes", "Porte" }; static readonly float[] CALE = { .75f, 0, .5f };      // on a screen wider than 16:9, what is cut off the height comes from the top (1) or from the bottom (0): never from the bar
    const int PAS = 65; const float FONDU = .7f;                                                    // steps of Orc.Etapes with act 1: Fermer says it when the count is no longer right; seconds
    /// The bars and the menu of the game wait for it.
    public static bool EnCours { get; private set; }
    static PlayerLoopSystem boucle; static readonly int PART = Shader.PropertyToID("_Part"), VOILE = Shader.PropertyToID("_Voile");
    Camera jeu; bool vue; Material m; Texture vide; float cale; GUIStyle texte; int pas; float vu, voile = 1; bool fini;

    /// Before the first picture: takes the Update of every script out of the loop of Unity. Coroutines still run.
    public static void Geler() { boucle = PlayerLoop.GetCurrentPlayerLoop(); PlayerLoop.SetPlayerLoop(Sans(boucle)); EnCours = true; }
    /// The time scale of a pause. At exactly 0 the clock of Unity may step back by a few nanoseconds, then stand still: a coroutine that waits for the next picture never wakes up and the game stays frozen. So it creeps on, 6 ms a minute.
    public const float ARRET = 1e-4f;
    public static PlayerLoopSystem Sans(PlayerLoopSystem s)
    {
        if (s.subSystemList != null) s.subSystemList = Array.ConvertAll(Array.FindAll(s.subSystemList, x => x.type != typeof(Update.ScriptRunBehaviourUpdate) && x.type != typeof(PreLateUpdate.ScriptRunBehaviourLateUpdate) && x.type != typeof(FixedUpdate.ScriptRunBehaviourFixedUpdate)), Sans); return s;
    }
    static void Degeler() { if (!EnCours) return; EnCours = false; PlayerLoop.SetPlayerLoop(boucle); Time.timeScale = 1; }

    public static Chargement Ouvrir(Camera jeu)
    {
        var c = new GameObject("Chargement").AddComponent<Chargement>(); c.useGUILayout = false; c.jeu = jeu; c.vue = jeu.enabled; jeu.enabled = false; Time.timeScale = 0;
        var o = c.gameObject.AddComponent<Camera>(); o.cullingMask = 0; o.clearFlags = CameraClearFlags.SolidColor; o.backgroundColor = Color.black;      // without any camera the editor writes its own message over the picture
        int n = new System.Random().Next(VUES.Length); string v = "Chargement/" + VUES[n]; c.cale = CALE[n]; c.vide = Resources.Load<Texture>(v + "_vide"); c.m = new Material(Resources.Load<Shader>("Chargement/Chargement")); c.m.SetTexture("_Plein", Resources.Load<Texture>(v + "_plein")); c.m.SetTexture("_Seuil", Resources.Load<Texture>(v + "_seuil")); if (v.EndsWith("Lame")) c.m.SetColor("_Bord", new Color(1, .72f, .35f));
        c.texte = new GUIStyle { font = Font.CreateDynamicFontFromOSFont(new[] { "Palatino", "Palatino Linotype", "Georgia" }, 34), fontSize = 34, normal = { textColor = new Color(.81f, .84f, .90f) } }; c.StartCoroutine(c.Vivre()); return c;
    }
    public void Avancer() => pas++;
    /// Everything is ready.
    public void Fermer() { if (Application.isEditor && Acte1.I && pas != PAS) Debug.LogWarning($"Chargement : {pas} étapes, PAS vaut {PAS}."); fini = true; }
    /// The bar runs after the work; at the end of its run the game starts under the picture, then the picture goes.
    IEnumerator Vivre()
    {
        while (vu < 1) { yield return null; vu = Mathf.Lerp(vu, fini ? 1 : Mathf.Min((float)pas / PAS, .99f), 1 - Mathf.Exp(-12 * Time.unscaledDeltaTime)); if (fini && vu > .99f) vu = 1; }
        yield return null; Degeler(); jeu.enabled = vue; GetComponent<Camera>().enabled = false; for (int i = 0; i < 4; i++) yield return null;
        while ((voile -= Mathf.Min(Time.unscaledDeltaTime, .05f) / FONDU) > 0) yield return null; Destroy(gameObject);
    }
    void OnDisable() => Degeler();

    void OnGUI()
    {
        if (Event.current.type != EventType.Repaint) return; GUI.depth = -1000;
        float w = Screen.width, h = Screen.height, k = Mathf.Max(w / 16, h / 9); m.SetFloat(PART, vu); m.SetFloat(VOILE, voile); Graphics.DrawTexture(new Rect((w - 16 * k) / 2, (h - 9 * k) * cale, 16 * k, 9 * k), vide, m);
        GUI.matrix = Matrix4x4.Scale(Vector3.one * (h / 1080)); w *= 1080 / h; GUI.color = new Color(1, 1, 1, voile); texte.alignment = TextAnchor.MiddleLeft; if (Acte1.I) GUI.Label(new Rect(90, 1000, 600, 50), "Le " + Acte1.TABLE[0].titre, texte); texte.alignment = TextAnchor.MiddleRight; GUI.Label(new Rect(w - 290, 1000, 200, 50), $"{Mathf.FloorToInt(vu * 100)} %", texte);
    }
}
