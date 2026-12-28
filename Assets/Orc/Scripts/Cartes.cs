using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.LowLevel;

/// The choice of a spell: the game stands still, as in OptionsVue and for the same reason, three cards come up, one is taken with the mouse or with 1, 2, 3.
[DefaultExecutionOrder(32001)] public class Cartes : MonoBehaviour
{
    public static bool Ouvert => moi && (moi.demande || moi.ouvert); static Cartes moi; bool demande, ouvert; List<(int quoi, int niveau)> l; int sous = -1, prise = -1; float vu, tPrise; PlayerLoopSystem boucle; float echelle; Texture2D signes; GUIStyle gros, petit;
    public static readonly string[] TITRES = { "Cri", "Colosse de basalte", "Bande", "Surf", "Tornade", "Salve", "Lien", "Acier géant", "Attaque" };
    static readonly string[] DITS = { "Les monstres accourent vers toi", "La pierre te couvre, puis éclate", "", "", "Tu tournes, le vent les emporte", "Trois croissants droit devant", "Un fil d'or les attache et les tire", "Une lame géante tombe devant toi" };
    static string Dit((int quoi, int niveau) c) => c.quoi < DITS.Length ? DITS[c.quoi] : c.niveau == 2 ? "Un deuxième coup s'enchaîne" : "Un troisième coup : saut et explosion";
    /// For the test bench.
    public static int Choisir = -1;
    public static void Ouvrir(List<(int, int)> l) { if (l.Count == 0) return; if (!moi) { moi = new GameObject("Cartes").AddComponent<Cartes>(); moi.useGUILayout = false; moi.signes = Resources.Load<Texture2D>("Hud/Hud_Signes"); } moi.l = l; moi.demande = true; }
    void LateUpdate()
    {
        if (!demande || OptionsVue.Ouvert || Raccourcis.Regle || Partie.Fini || Arene.I.cam.clearFlags == CameraClearFlags.SolidColor) { demande &= !Partie.Fini; return; } demande = false; ouvert = true; sous = prise = -1; vu = tPrise = 0; Orc.I.Lacher(); boucle = PlayerLoop.GetCurrentPlayerLoop(); PlayerLoop.SetPlayerLoop(Chargement.Sans(boucle)); echelle = Time.timeScale; Time.timeScale = Chargement.ARRET; StartCoroutine(Vivre());
    }
    IEnumerator Vivre()
    {
        yield return null; while (prise < 0 || tPrise < .35f)
        {
            float dt = Time.unscaledDeltaTime; vu = Mathf.Min(1, vu + dt / .25f); if (prise >= 0) tPrise += dt; Arene.I.Redessiner(); Orc.I.fil.Suivre(); if (Musique.I) Musique.I.Doser(true, false); if (Ambiances.I) Ambiances.I.Doser(); Ecouter(Mouse.current, Keyboard.current); yield return null;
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
    const float L = 250, H = 350, ECART = 34; Rect Place(int i) { float w = Options.Haut * Screen.width / Screen.height; return new((w - l.Count * L - (l.Count - 1) * ECART) / 2 + i * (L + ECART), Options.Haut * .44f - H / 2, L, H); }
    void OnGUI()
    {
        if (!ouvert || Event.current.type != EventType.Repaint) return; GUI.depth = -400; gros ??= new GUIStyle { alignment = TextAnchor.MiddleCenter, fontStyle = FontStyle.Bold, fontSize = 24, normal = { textColor = Color.white } }; petit ??= new GUIStyle(gros) { fontStyle = FontStyle.Normal, fontSize = 16, wordWrap = true };
        float fin = 1 - tPrise / .35f; GUI.color = new Color(.01f, .015f, .03f, .45f * vu * fin); GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), Texture2D.whiteTexture); GUI.matrix = Matrix4x4.Scale(Vector3.one * (Screen.height / Options.Haut));
        for (int i = 0; i < l.Count; i++)
        {
            var r = Place(i); var c = l[i]; bool vif = i == sous || i == prise; float a = vu * (prise < 0 ? 1 : i == prise ? Mathf.Clamp01(fin * 2) : fin * fin); GUI.color = Color.white; GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, new Color(.03f, .04f, .07f, .92f * a), 0, 6); GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, vif ? new Color(1, .46f, .14f, a) : new Color(.925f, .902f, .831f, .35f * a), vif ? 3 : 1, 6);
            GUI.color = new Color(.925f, .902f, .831f, a); if (c.quoi < Raccourcis.ORC) GUI.DrawTextureWithTexCoords(new Rect(r.center.x - 60, r.y + 40, 120, 120), signes, new Rect(c.quoi / 10f, 0, .1f, 1)); GUI.Label(new Rect(r.x, r.y + 180, L, 30), TITRES[c.quoi], gros); GUI.Label(new Rect(r.x, r.y + 212, L, 24), "Niveau " + new[] { "", "I", "II", "III" }[c.niveau], petit); GUI.Label(new Rect(r.x + 20, r.y + 246, L - 40, 60), Dit(c), petit); GUI.Label(new Rect(r.x, r.y + H - 34, L, 24), (i + 1).ToString(), petit);
        }
    }
}
