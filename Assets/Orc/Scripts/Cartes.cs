using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.LowLevel;

/// The choice of a spell: the game stands still, as in OptionsVue and for the same reason, three slabs of burnt bark come down on their roots, one is taken with the mouse or with 1, 2, 3 and burns away. Look: HudBraise.shader.
[DefaultExecutionOrder(32001)] public class Cartes : MonoBehaviour
{
    public static bool Ouvert => moi && (moi.demande || moi.ouvert); static Cartes moi; bool demande, ouvert; List<(int quoi, int niveau)> l; int sous = -1, prise = -1; float vu, tPrise; PlayerLoopSystem boucle; float echelle; static Material matiere; GUIStyle petit; readonly float[] vif = new float[3];
    public static readonly string[] TITRES = { "Cri", "Colosse de basalte", "Bande", "Surf", "Tornade", "Salve", "Lien", "Acier géant", "Attaque" };
    /// One line for each level, in the order of TITRES.
    static readonly string[][] DITS = { new[] { "Il les attire et fait taire leurs sorts", "Ceux qui l'entendent prennent feu", "Tout ce qui est proche vole en éclats" }, new[] { "Rien ne te blesse, chaque mort te soigne", "Ceux qui te griffent prennent feu", "La pierre explose à la fin" }, null, null, new[] { "Ta lame tourne autour de toi", "La lame prend feu, les flammes se lèvent", "Une tornade géante aspire tout" }, new[] { "Un croissant de feu droit devant", "Un deuxième, plus large", "Un troisième, qui fauche tout" }, new[] { "Un fil d'or attrape trois monstres", "Le fil en attrape huit", "Frapper un lié les blesse tous" }, new[] { "Ta lame grandit et tombe devant toi", "Garde la touche, elle grandit encore", "Lame géante, le sol se fend" }, new[] { "", "Un deuxième coup s'enchaîne", "Un troisième coup : saut et explosion" } }; static string Dit((int quoi, int niveau) c) => DITS[c.quoi][c.niveau - 1];
    /// For the test bench.
    public static int Choisir = -1;
    public static void Ouvrir(List<(int, int)> l) { if (l.Count == 0) return; if (!moi) { moi = new GameObject("Cartes").AddComponent<Cartes>(); moi.useGUILayout = false; } moi.l = l; moi.demande = true; }
    void LateUpdate()
    {
        if (!demande || OptionsVue.Ouvert || Raccourcis.Regle || Partie.Fini || Arene.I.cam.clearFlags == CameraClearFlags.SolidColor) { demande &= !Partie.Fini; return; } demande = false; ouvert = true; sous = prise = -1; vu = tPrise = 0; System.Array.Clear(vif, 0, 3); Orc.I.Lacher(); boucle = PlayerLoop.GetCurrentPlayerLoop(); PlayerLoop.SetPlayerLoop(Chargement.Sans(boucle)); echelle = Time.timeScale; Time.timeScale = Chargement.ARRET; StartCoroutine(Vivre());
    }
    IEnumerator Vivre()
    {
        yield return null; while (prise < 0 || tPrise < FIN)
        {
            float dt = Time.unscaledDeltaTime; vu = Mathf.Min(1, vu + dt / .5f); if (prise >= 0) tPrise += dt; for (int i = 0; i < l.Count; i++) vif[i] = Mathf.MoveTowards(vif[i], i == (prise < 0 ? sous : prise) ? 1 : 0, dt * 7); Arene.I.Redessiner(); Orc.I.fil.Suivre(); if (Musique.I) Musique.I.Doser(true, false); if (Ambiances.I) Ambiances.I.Doser(); Ecouter(Mouse.current, Keyboard.current); yield return null;
        }
        while (Mouse.current != null && Mouse.current.leftButton.isPressed) { Arene.I.Redessiner(); yield return null; }      // or the click that takes a card would be a blow
        Partie.I.Apprendre(l[prise]); Fermer();
    }
    void Fermer() { ouvert = false; PlayerLoop.SetPlayerLoop(boucle); Time.timeScale = echelle; }
    void OnDisable() { if (ouvert) Fermer(); }
    void Ecouter(Mouse s, Keyboard k)
    {
        if (prise >= 0 || vu < 1) return; int n = Choisir; Choisir = -1; if (k != null) for (int i = 0; i < l.Count; i++) if (k[Key.Digit1 + i].wasPressedThisFrame || k[Key.Numpad1 + i].wasPressedThisFrame) n = i;
        if (s != null) { var p = s.position.ReadValue(); p = new Vector2(p.x, Screen.height - p.y) * Options.Haut / Screen.height; sous = -1; for (int i = 0; i < l.Count; i++) if (Place(i).Contains(p)) sous = i; if (sous >= 0 && s.leftButton.wasPressedThisFrame) n = sous; } if (n >= 0 && n < l.Count) prise = n;
    }
    const float FIN = .6f, L = 300, H = 444, PAS = 390, HAUT = .42f; Rect Place(int i) => new(Options.Haut * Screen.width / Screen.height / 2 + (i - (l.Count - 1) / 2f) * PAS - L / 2, Options.Haut * HAUT - H / 2, L, H);
    /// One slab, the middle of its bark at c, in units of a screen Options.Haut high; e: pixels for one unit. brule: 0 to 1, taken and burning. The tornado is called a whirl until its last level.
    public static void Peindre(Vector2 c, float e, int rang, (int quoi, int niveau) q, float vif, float brule, float vis, float t)
    {
        const float G = 1.2f, X = 420, HAUTE = 740; if (!matiere) matiere = new Material(Resources.Load<Material>("Hud/Hud_Carte")); var m = matiere; m.SetVector("_Cadre", new(X, HAUTE, 0, 115)); m.SetVector("_Quoi", new(rang, q.quoi < 8 ? q.quoi : 7 + q.niveau, q.quoi == 4 && q.niveau < 3 ? 9 : q.quoi)); m.SetFloat("_Niveau", q.niveau); m.SetFloat("_Vif", vif); m.SetFloat("_Brule", brule); m.SetFloat("_Vis", vis); m.SetFloat("_T", t);
        Graphics.DrawTexture(new Rect((c.x - X * G / 2) * e, (c.y - (HAUTE / 2 + 115) * G) * e, X * G * e, HAUTE * G * e), m.mainTexture, m);
    }
    void OnGUI()
    {
        if (!ouvert || Event.current.type != EventType.Repaint) return; GUI.depth = -400; petit ??= new GUIStyle { alignment = TextAnchor.MiddleCenter, fontSize = 17, normal = { textColor = Color.white } }; float e = Screen.height / Options.Haut, fin = 1 - Mathf.Clamp01(tPrise / FIN); GUI.color = new Color(.01f, .015f, .03f, .5f * Mathf.Min(1, vu * 2) * Mathf.Min(1, fin * 2)); GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), Texture2D.whiteTexture);
        for (int i = 0; i < l.Count; i++)
        {
            float x = Mathf.Clamp01((vu - i * .12f) / (1 - (l.Count - 1) * .12f)), chute = 1 - x, y = -760 * chute * chute * chute + 16 * Mathf.Sin(x * Mathf.PI) * x, part = i == prise ? 0 : 1 - fin * fin; var c = Place(i).center + Vector2.up * (y - 6 * vif[i] - (prise < 0 ? 0 : 760 * part * part)); Peindre(c, e, i, l[i], vif[i], i == prise ? 1 - fin : 0, 1, Time.unscaledTime);
        }
        GUI.matrix = Matrix4x4.Scale(Vector3.one * e); float a = Mathf.Clamp01(vu * 5 - 4) * Mathf.Clamp01(fin * 4 - 3); for (int i = 0; i < l.Count; i++) { var r = Place(i); Mot(Dit(l[i]), new Rect(r.x - 30, r.yMax + 10, L + 60, 24), a * Mathf.Lerp(.75f, 1, vif[i])); Mot(l[i].quoi < Raccourcis.ORC ? $"En jeu : touche {Raccourcis.Nom(l[i].quoi)}" : "En jeu : clic", new Rect(r.x, r.yMax + 34, L, 24), a * Mathf.Lerp(.75f, 1, vif[i])); Mot($"Prendre : {i + 1}", new Rect(r.x, r.yMax + 64, L, 24), a * Mathf.Lerp(.4f, .8f, vif[i])); }
    }
    void Mot(string s, Rect r, float a) { GUI.color = new Color(.024f, .035f, .067f, a * .85f); r.position += Vector2.one; GUI.Label(r, s, petit); r.position -= Vector2.one * 2; GUI.Label(r, s, petit); r.position += Vector2.one; GUI.color = new Color(.925f, .902f, .831f, a); GUI.Label(r, s, petit); }
}
