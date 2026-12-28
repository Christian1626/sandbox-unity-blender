using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.LowLevel;

/// Escape: the game stands still and a veil comes down on its right side, with every setting of Options. The picture stays in sight, and shows at once what is changed.
/// Still means that no Update runs, as behind the loading screen: with a time of zero instead, the springs of the camera and the flight of the crows divided by it and never came back. What has to be drawn anew at every picture is asked for from here.
/// IMGUI gets no input event from the Input System: Passer goes through the same lines twice, once a frame to see what the mouse and the keys do there, then to draw them.
[DefaultExecutionOrder(32000)] public class OptionsVue : MonoBehaviour
{
    /// From the first still picture to the last.
    public static bool Ouvert { get; private set; }
    static OptionsVue moi; bool demande, ferme; PlayerLoopSystem boucle; float echelle, vu;

    public static void Ouvrir() { if (Ouvert) return; if (!moi) { moi = new GameObject("Options").AddComponent<OptionsVue>(); moi.useGUILayout = false; } moi.demande = true; }
    public static void Fermer() { if (Ouvert) moi.ferme = true; }

    /// After every other LateUpdate, so that the whole frame is over; and never on the white picture of the third blow, which would stay there.
    void LateUpdate()
    {
        if (vu > 0) vu = Mathf.Max(0, vu - Time.unscaledDeltaTime / FONDU); if (!demande || Arene.I.cam.clearFlags == CameraClearFlags.SolidColor) return; demande = ferme = false; Ouvert = true; Orc.I.Lacher();
        boucle = PlayerLoop.GetCurrentPlayerLoop(); PlayerLoop.SetPlayerLoop(Chargement.Sans(boucle)); echelle = Time.timeScale; Time.timeScale = Chargement.ARRET; Options.RelireEcran(); choix = -1; tire = null; sur = null; ancien = null; StartCoroutine(Vivre());
    }
    IEnumerator Vivre()
    {
        yield return null;
        while (!ferme)
        {
            vu = Mathf.Min(1, vu + Time.unscaledDeltaTime / FONDU); Arene.I.Redessiner(); if (Musique.I) Musique.I.Doser(true, page == 2); if (Ambiances.I) Ambiances.I.Doser(); Orc.I.fil.Suivre();
            var s = Mouse.current; Vector2 p = s != null ? s.position.ReadValue() : new(-1, -1); if (Raccourcis.Regle) Raccourcis.Regler(Keyboard.current, Orc.I.fil.Sous(p)); else Ecouter(p, s, Keyboard.current);
            yield return null;
        }
        while (Mouse.current != null && Mouse.current.leftButton.isPressed) { Arene.I.Redessiner(); yield return null; }      // or the click that closes would be a blow
        Reprendre();
    }
    void Reprendre() { Ouvert = false; PlayerLoop.SetPlayerLoop(boucle); Time.timeScale = echelle; }
    void OnDisable() { if (Ouvert) Reprendre(); }      // the loop outlives the game in the editor

    // ------------------------------------------------------------------ mouse and keys
    const float FONDU = .15f, L = 326, MARGE = 40, HAUT = 720, LIGNE = 53, DEBUT = 193; const double ESSAYER = .7, CONFIRMER = 15;      // in units of a screen 720 high
    int page, choix = -1; bool dessine, presse, moins, plus, valide; Vector2 souris, avant; string tire, sur; double tSur;
    (int l, int h, FullScreenMode mode)? ancien; double tEcran; bool affiche;
    static float K => Mathf.Min(Screen.height / HAUT, Screen.width / (L + 2 * MARGE)); static float X0 => Screen.width / K - MARGE - L;

    void Ecouter(Vector2 p, Mouse s, Keyboard k)
    {
        avant = souris; souris = new Vector2(p.x, Screen.height - p.y) / K; presse = s != null && s.leftButton.wasPressedThisFrame; if (s == null || !s.leftButton.isPressed) tire = null;
        moins = plus = valide = false; int n = Options.PAGES[page].lignes.Length; if (k != null)
        {
            if (k.escapeKey.wasPressedThisFrame) { if (ancien != null) Annuler(); else ferme = true; return; }
            if (k.tabKey.wasPressedThisFrame) Tourner(page + (k.shiftKey.isPressed ? Options.PAGES.Length - 1 : 1)); if (k.downArrowKey.wasPressedThisFrame) choix = (choix + 1) % n; if (k.upArrowKey.wasPressedThisFrame) choix = (Mathf.Max(choix, 0) + n - 1) % n;
            moins = k.leftArrowKey.wasPressedThisFrame; plus = k.rightArrowKey.wasPressedThisFrame; valide = k.enterKey.wasPressedThisFrame || k.numpadEnterKey.wasPressedThisFrame; if (k.lKey.wasPressedThisFrame) Options.Son = !Options.Son;
        }
        if (sur != null && Time.unscaledTimeAsDouble > tSur) sur = null; dessine = false; Passer();
        if (ancien == null) return; double t = Time.unscaledTimeAsDouble; if (!affiche && t > tEcran) { affiche = true; tEcran = t + CONFIRMER; Options.Afficher(); } else if (affiche && t > tEcran) Annuler();      // the arrows are let go first: one change of window, not one for each size on the way
    }
    void Tourner(int i) { page = i % Options.PAGES.Length; choix = -1; tire = null; }
    void Annuler() { if (affiche) Options.Remettre(ancien.Value); ancien = null; StartCoroutine(Relire()); }
    IEnumerator Relire() { yield return null; yield return null; if (ancien == null) Options.RelireEcran(); }      // the window changes at the end of the frame
    void Changer(Options.Reglage r, int v)
    {
        if (r.genre == Options.Genre.Fleches) { v = (v + r.choix.Length) % r.choix.Length; if (v == r.v) return; if (affiche) ancien = null; ancien ??= Options.Fenetre; affiche = false; tEcran = Time.unscaledTimeAsDouble + ESSAYER; }
        Options.Regler(r.id, v);
    }
    bool Survol(Rect r) => r.Contains(souris);
    bool Clic(Rect r) { if (dessine || !presse || !Survol(r)) return false; presse = false; return true; }
    /// Twice, for what cannot be undone.
    bool Sur(string quoi) { if (sur == quoi) { sur = null; return true; } sur = quoi; tSur = Time.unscaledTimeAsDouble + 3; return false; }

    // ------------------------------------------------------------------ the veil
    static readonly Color OR = new(1, .78f, .42f), BLANC = Color.white, CLAIR = new(.83f, .855f, .91f), GRIS = new(.70f, .745f, .82f), TRAIT = new(.784f, .84f, .96f, .42f);
    GUIStyle style; Texture2D voile, losange;

    void Passer()
    {
        float x = X0, bas = Screen.height / K; Ecrire(x, 26, L, 36, "Options", 30, BLANC);
        float large = 0; foreach (var o in Options.PAGES) large += Mesurer(o.nom, 17); float entre = (L - large) / (Options.PAGES.Length - 1), xo = x; Plein(new(x, 104, L, 1), TRAIT * new Color(1, 1, 1, .5f));
        for (int i = 0; i < Options.PAGES.Length; i++) { float l = Mesurer(Options.PAGES[i].nom, 17); var r = new Rect(xo, 62, l, 42); xo += l + entre; if (Clic(new(r.x - entre / 2, r.y, l + entre, r.height))) { Tourner(i); return; } Ecrire(r.x, r.y, l + 20, r.height, Options.PAGES[i].nom, 17, i == page || Survol(r) ? BLANC : GRIS); if (i == page) Plein(new(r.x, 103, l, 2), OR); }

        int q = Options.Niveau; Ecrire(x, 118, L, 24, "Qualité", 17, CLAIR); Ecrire(x, 118, L, 24, q < 0 ? "Personnalisé" : Options.NIVEAUX[q], 17, BLANC, 1, true); float cl = (L - 18) / 4, m = Options.Moyenne;
        for (int i = 0; i < 4; i++) { var r = new Rect(x + i * (cl + 6), 144, cl, 40); if (Clic(r)) Options.Prendre(i); Plein(new(r.x, 150, cl, 3), i <= m + .01f ? OR : TRAIT * new Color(1, 1, 1, .7f)); Ecrire(r.x - 4, 156, cl + 8, 24, Options.NIVEAUX[i], 15, i == q || Survol(r) ? BLANC : CLAIR, .5f, i == q); }

        var lignes = Options.PAGES[page].lignes; for (int i = 0; i < lignes.Length; i++) { var r = new Rect(x - 8, DEBUT + i * LIGNE, L + 16, LIGNE); if (!dessine && Survol(r) && souris != avant && tire == null) choix = i; Ligne(lignes[i], r, i == choix); }
        float y = Mathf.Max(DEBUT + 8 * LIGNE + 6, bas - 110);
        if (ancien != null && affiche)      // instead of the last line: one question at a time
        {
            Ecrire(x, bas - 82, L, 24, $"Garder cet affichage ? {Math.Max(0, Math.Ceiling(tEcran - Time.unscaledTimeAsDouble)):0} s", 17, OR); if (Bouton(x, bas - 48, "Garder", 0)) ancien = null; else if (Bouton(x + 90, bas - 48, "Annuler", 0)) Annuler(); return;
        }
        if (choix >= 0 && choix < lignes.Length) Ecrire(x, y, L, 46, lignes[choix].id == "limite" && Options.Lire("vsync") > 0 ? "Sans effet tant que la synchro verticale est active." : lignes[choix].aide, 14, GRIS, 0, false, true);

        y = bas - 48; if (Bouton(x, y, "Reprendre", 0)) ferme = true; if (Bouton(x + L / 2, y, sur == "origine" ? "Tout remettre ?" : "Réglages d'origine", .5f) && Sur("origine")) Options.Origine(); if (Bouton(x + L, y, sur == "quitter" ? "Sûr ?" : "Quitter", 1) && Sur("quitter")) Application.Quit();
    }
    void Ligne(Options.Reglage r, Rect q, bool vif)
    {
        float x = X0, milieu = q.center.y; bool curseur = r.genre == Options.Genre.Curseur, eteint = r.id == "limite" && Options.Lire("vsync") > 0; Color c = vif ? BLANC : CLAIR; if (eteint) c.a = .45f; float haut = curseur ? q.y + 5 : milieu - 12; Ecrire(x, haut, L, 24, r.nom, 17, c);
        if (vif && moins) { moins = false; Changer(r, r.v - 1); } if (vif && plus) { plus = false; Changer(r, r.v + 1); }
        if (curseur)
        {
            Ecrire(x, haut, L, 24, r.choix[r.v], 17, eteint ? c : BLANC, 1); float y = q.y + 38, l = L - 11; if (Clic(new(q.x, y - 13, q.width, 26))) tire = r.id; if (tire == r.id && !dessine) Changer(r, Mathf.RoundToInt(Mathf.Clamp01((souris.x - x - 5.5f) / l) * r.Max));
            Plein(new(x, y - 1, L, 2), eteint ? TRAIT * new Color(1, 1, 1, .5f) : TRAIT); float d = vif ? 19 : 16; Poser(new(x + 5.5f + l * r.v / Mathf.Max(1, r.Max) - d / 2, y - d / 2, d, d), Losange, eteint ? OR * new Color(1, 1, 1, .45f) : OR); return;
        }
        if (r.genre == Options.Genre.Case)
        {
            if (Clic(q) || vif && valide) { valide = false; Changer(r, 1 - r.v); } var b = new Rect(x + L - 22, milieu - 11, 22, 22); if (dessine) GUI.DrawTexture(Ecran(b), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, Fondu(vif ? BLANC : CLAIR), Mathf.Max(1, Mathf.Round(1.5f * K)), 0); if (r.v > 0) Plein(new(b.x + 5, b.y + 5, 12, 12), OR); return;
        }
        if (r.genre == Options.Genre.Action) { if (Clic(q) || vif && valide) { valide = false; Raccourcis.Basculer(); } Ecrire(x, haut, L, 24, r.choix[0] + "  ›", 17, vif ? OR : BLANC, 1); return; }
        float lv = 150; Rect g = new(x + L - lv, milieu - 18, 34, 36), dr = new(x + L - 26, milieu - 18, 34, 36); if (Clic(g)) Changer(r, r.v - 1); if (Clic(dr) || Clic(new(g.xMax, g.y, dr.x - g.xMax, 36)) || vif && valide) { valide = false; Changer(r, r.v + 1); }
        Ecrire(g.x + 6, haut, 20, 24, "‹", 20, vif ? OR : CLAIR); Ecrire(g.x + 14, haut, lv - 26, 24, r.choix[r.v], 17, BLANC, .5f); Ecrire(x + L - 12, haut, 14, 24, "›", 20, vif ? OR : CLAIR);
    }
    bool Bouton(float x, float y, string s, float cote) { float l = Mesurer(s, 15); var r = new Rect(x - l * cote, y, l, 32); bool la = Survol(new(r.x - 8, r.y, l + 16, 32)); Ecrire(r.x, r.y, l + 20, 32, s, 15, la ? OR : CLAIR); Plein(new(r.x, r.y + 27, l, 1), la ? OR : TRAIT * new Color(1, 1, 1, .7f)); return Clic(new(r.x - 8, r.y, l + 16, 32)); }

    // ------------------------------------------------------------------ drawing
    Color Fondu(Color c) { c.a *= vu; return c; }
    static Rect Ecran(Rect r) { float k = K; return Rect.MinMaxRect(Mathf.Round(r.xMin * k), Mathf.Round(r.yMin * k), Mathf.Round(r.xMin * k) + Mathf.Max(1, Mathf.Round(r.width * k)), Mathf.Round(r.yMin * k) + Mathf.Max(1, Mathf.Round(r.height * k))); }
    void Plein(Rect r, Color c) => Poser(r, Texture2D.whiteTexture, c);
    void Poser(Rect r, Texture t, Color c) { if (!dessine) return; GUI.color = Fondu(c); GUI.DrawTexture(Ecran(r), t); }
    /// The letters are asked for at their real size: enlarged by a matrix they would be blurred. Unity takes their colour, and only theirs, for a linear one: 211 came out as 167.
    GUIStyle Style(float taille, bool gras) { style ??= new GUIStyle { font = Font.CreateDynamicFontFromOSFont(new[] { "Candara", "Optima", "Gill Sans", "Segoe UI" }, 24), richText = false, clipping = TextClipping.Overflow }; style.fontSize = Mathf.RoundToInt(taille * K * Mathf.Min(Options.Texte, 1.12f)); style.fontStyle = gras ? FontStyle.Bold : FontStyle.Normal; style.wordWrap = false; return style; }
    static readonly GUIContent mot = new();
    float Mesurer(string s, float taille) { mot.text = s; return Style(taille, false).CalcSize(mot).x / K; }
    void Ecrire(float x, float y, float l, float h, string s, float taille, Color c, float cote = 0, bool gras = false, bool lignes = false)
    {
        if (!dessine) return; var t = Style(taille, gras); t.wordWrap = lignes; t.alignment = lignes ? TextAnchor.UpperLeft : cote == 0 ? TextAnchor.MiddleLeft : cote == 1 ? TextAnchor.MiddleRight : TextAnchor.MiddleCenter; t.normal.textColor = Color.white; GUI.color = Fondu(c.gamma); GUI.Label(Ecran(new(x, y, l, h)), s, t);
    }
    void OnGUI()
    {
        if (vu <= 0 || Raccourcis.Regle || Event.current.type != EventType.Repaint) return; GUI.depth = -10; dessine = true; float k = K, l = 500 * k; GUI.color = new Color(1, 1, 1, vu); GUI.DrawTexture(new Rect(Screen.width - l, 0, l, Screen.height), Voile); Passer(); dessine = false;
    }
    /// Thin on the side of the game, nearly closed under the words.
    Texture2D Voile
    {
        get
        {
            if (voile) return voile; voile = new Texture2D(256, 1, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave }; for (int i = 0; i < 256; i++) { float x = 500 * (1 - i / 255f), a = x < 340 ? Mathf.Lerp(.94f, .90f, x / 340) : x < 400 ? Mathf.Lerp(.90f, .55f, (x - 340) / 60) : Mathf.Lerp(.55f, 0, (x - 400) / 100); voile.SetPixel(i, 0, new Color(7 / 255f, 11 / 255f, 22 / 255f, a)); } voile.Apply(); return voile;
        }
    }
    Texture2D Losange
    {
        get
        {
            if (losange) return losange; const int N = 64; losange = new Texture2D(N, N, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave }; for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) losange.SetPixel(i, j, new Color(1, 1, 1, Mathf.Clamp01(N / 2 - 1 - Mathf.Abs(i - N / 2 + .5f) - Mathf.Abs(j - N / 2 + .5f)))); losange.Apply(); return losange;
        }
    }
    void OnDestroy() { if (voile) Destroy(voile); if (losange) Destroy(losange); }
}
