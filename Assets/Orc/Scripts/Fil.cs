using UnityEngine;
using UnityEngine.InputSystem;

/// All that is drawn over the game: his life, a line as thin as an edge, and under it the spells that are not ready yet. A spell that is ready says nothing. Out of combat, once his life is back, the screen is empty.
/// Tab, held, brings back every spell with its key; so do the first seconds of the game, and the change of the keys (Raccourcis). Pictures: blender/hud/signes.py.
[DefaultExecutionOrder(70)] public class Fil : MonoBehaviour
{
    const float LARGE = 380, SERRE = 46, OUVERT = 74, ACCUEIL = 7; static readonly int[] GUERRIER = { 0, 1, 2, 4, 5, 7, 6, 3 }, SORCIERE = { 8, 9 };   // in units of a screen Options.Haut high: the width of the line, from one sign to the next; seconds; spells from left to right
    static readonly Color IVOIRE = new(.925f, .902f, .831f), SANG = new(.69f, .118f, .165f), ROUGE = new(.886f, .243f, .259f), NUIT = new(.024f, .035f, .067f);
    readonly float[] place = new float[Raccourcis.TOUS], present = new float[Raccourcis.TOUS], eclat = new float[Raccourcis.TOUS], avant = new float[Raccourcis.TOUS]; float vis, rap, vie = 1, trace = 1, derniere = 1, attente; bool rappel; Texture2D signes, trait; static Material braise; float crue; GUIStyle gros, petit; Orc orc;
    int[] Sorts => orc.veuve ? SORCIERE : GUERRIER; static float Milieu => Options.Haut / 2 * Screen.width / Screen.height; static float Ligne => Options.Haut - 74; static float Vers(float a, float b, float v) => Mathf.Lerp(a, b, 1 - Mathf.Exp(-Time.unscaledDeltaTime * v));

    void Awake() { useGUILayout = false; orc = GetComponent<Orc>(); signes = Resources.Load<Texture2D>("Hud/Hud_Signes"); trait = Resources.Load<Texture2D>("Hud/Hud_Trait"); }
    /// The spell under the mouse, -1 for none.
    public int Sous(Vector2 p) { p = new Vector2(p.x, Screen.height - p.y) * Options.Haut / Screen.height; if (rappel) foreach (int i in Sorts) if (new Rect(place[i] - OUVERT / 2, Ligne - 54, OUVERT, 110).Contains(p)) return i; return -1; }

    void LateUpdate() => Suivre();
    /// One picture of it. Asked for by OptionsVue while the game stands still: the keys are changed from there too.
    public void Suivre()
    {
        float dt = Time.unscaledDeltaTime; var k = Keyboard.current; bool ouvert = rappel; rappel = Raccourcis.Regle || Time.timeSinceLevelLoad < ACCUEIL || k != null && k.tabKey.isPressed && !OptionsVue.Ouvert && !Raccourcis.Prend(Key.Tab); if (rappel && !ouvert) System.Array.Clear(present, 0, present.Length);      // all of them appear at their new place, none crosses the others
        bool la = orc.EnCombat || orc.Vie < 1; vis = Vers(vis, la ? 1 : 0, la ? 9 : 2.6f); rap = Vers(rap, rappel ? 1 : 0, 12); vie = Vers(vie, orc.Vie, 7); if (Partie.En) crue = Partie.I.Barre < crue ? Partie.I.Barre : Vers(crue, Partie.I.Barre, 5);
        if (orc.Vie < derniere) attente = .55f; derniere = orc.Vie; trace = Mathf.Max(orc.Vie, (attente -= dt) > 0 ? trace : trace - .35f * dt);      // what he has just lost stays red for a moment
        for (int i = 0; i < Raccourcis.TOUS; i++) { float a = orc.sorts.Attente(i); eclat[i] = avant[i] > 0 && a <= 0 ? 1 : Mathf.Max(0, eclat[i] - dt / .8f); avant[i] = a; }
        bool Dit(int i) => Partie.Sait(i) && (rappel || avant[i] > 0 || eclat[i] > 0); int n = 0, rang = 0; foreach (int i in Sorts) if (Dit(i) || present[i] > 0) n++;      // one that fades out keeps its place in the row until it is gone
        for (int i = 0; i < Raccourcis.TOUS; i++) if (System.Array.IndexOf(Sorts, i) < 0) present[i] = 0;
        foreach (int i in Sorts)
        {
            bool dit = Dit(i); if (dit || present[i] > 0) { float but = Milieu + (rang++ - (n - 1) / 2f) * (rappel ? OUVERT : SERRE); place[i] = present[i] < .02f ? but : Vers(place[i], but, 10); } present[i] = Mathf.MoveTowards(present[i], dit ? 1 : 0, dt * (dit ? 5.4f : 3.6f));
        }
    }
    /// The crack that fills with embers, its middle at c, in the same units; e: pixels for one unit.
    public static void Crue(Vector2 c, float e, float part, float vis, float t)
    {
        const float X = LARGE + 40, Y = 30; if (!braise) braise = new Material(Resources.Load<Material>("Hud/Hud_Barre")); braise.SetVector("_Cadre", new(X, Y, 0, 0)); braise.SetFloat("_Part", part); braise.SetFloat("_Vis", vis); braise.SetFloat("_T", t); Graphics.DrawTexture(new Rect((c.x - X / 2) * e, (c.y - Y / 2) * e, X * e, Y * e), Texture2D.whiteTexture, braise);
    }
    void OnGUI()
    {
        if (Event.current.type != EventType.Repaint || Chargement.EnCours) return; float v = Mathf.Max(vis, rap); gros ??= new GUIStyle { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, normal = { textColor = Color.white } }; petit ??= new GUIStyle(gros) { fontStyle = FontStyle.Normal }; GUI.matrix = Matrix4x4.Scale(Vector3.one * (Screen.height / Options.Haut));
        static void Teindre(Color c, float a) { c.a = a; GUI.color = c; }
        void Lame(float part, float haut, Color c, float a) { if (part <= 0 || a < .004f) return; Teindre(c, a); float l = LARGE * part * 1024 / 972, h = haut * 256 / 26; GUI.DrawTexture(new Rect(Milieu - l / 2, Ligne - h / 2, l, h), trait); }      // the edge fills 972 x 52 of the 1024 x 256 pixels
        void Barre(float x, float y, float l, float h, Color c, float a) { Teindre(c, a); GUI.DrawTexture(new Rect(x, y, l, h), Texture2D.whiteTexture); }
        void Mot(string s, float x, float y, GUIStyle g, int taille, float a) { g.fontSize = taille; var r = new Rect(x - 400, y - 14, 800, 28); Teindre(NUIT, a * .8f); r.position += Vector2.one; GUI.Label(r, s, g); r.position -= Vector2.one * 2; GUI.Label(r, s, g); r.position += Vector2.one; Teindre(IVOIRE, a); GUI.Label(r, s, g); }

        if (v > .004f)
        {
            float bas = orc.Vie < .3f ? .5f + .5f * Mathf.Pow(Mathf.Sin(Time.unscaledTime * 6.2f), 3) : 0; Lame(1, .8f, IVOIRE, .35f * v); if (trace > orc.Vie + .002f) Lame(trace, 2.4f, SANG, v); Lame(vie, 2.6f + bas, orc.Vie < .3f ? Color.Lerp(IVOIRE, ROUGE, .68f + .32f * bas) : IVOIRE, v);      // it beats when little is left
        }
        if (Partie.En && Partie.I.Compte)      // how much he has grown here: a card at the half, a card and the way out at the end
        {
            var m = GUI.matrix; GUI.matrix = Matrix4x4.identity; Crue(new Vector2(Milieu, Ligne + 14), Screen.height / Options.Haut, crue, 1, Time.unscaledTime); GUI.matrix = m;
        }
        int sous = Raccourcis.Regle && Mouse.current != null ? Sous(Mouse.current.position.ReadValue()) : -1; foreach (int i in Sorts)
        {
            float e = eclat[i], a = present[i] * Mathf.Max(v, e), x = place[i], q = 1 - Mathf.Clamp01(avant[i] / global::Sorts.Recharge(i)), l = (24 + 9 * e) * 160 / 96; if (a < .004f) continue; if (sous >= 0 && sous != i) a *= .4f;
            Teindre(IVOIRE, a * (q < 1 ? .78f : .85f + .15f * e)); GUI.DrawTextureWithTexCoords(new Rect(x - l / 2, Ligne + 31 - l / 2, l, l), signes, new Rect(i / 10f, 0, .1f, 1));
            if (q < 1) { Barre(x - 14, Ligne + 49, 28, 4, NUIT, .6f * a); Barre(x - 13, Ligne + 50, 26, 2, IVOIRE, .25f * a); Barre(x - 13, Ligne + 50, 26 * q, 2, IVOIRE, .95f * a); }
            if (rap > .004f) { a *= rap; string t = Raccourcis.Nom(i); Mot(t, x, Ligne - 40, gros, t.Length > 4 ? 13 : 20, a); Mot(global::Sorts.NOMS[i], x, Ligne - 19, petit, 15, .85f * a); }
        }
        if (rap < .004f) return; if (!Raccourcis.Regle) { Mot("Tab : revoir les sorts      Échap : menu", Milieu, Ligne - 74, petit, 14, .7f * rap); return; }
        Mot(Raccourcis.Avis ?? "Souris sur un sort, puis appuie sur sa nouvelle touche", Milieu, Ligne - 100, petit, 17, rap); Mot("Échap : terminer      Retour arrière : touches d'origine", Milieu, Ligne - 76, petit, 14, .7f * rap);
    }
}
