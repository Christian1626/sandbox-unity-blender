using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.InputSystem;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// World of Warcraft controls: Z/S forward and back, Q/D side step, A/E and the arrows turn (side step while the right button is held), right button drag turns the orc and the camera, middle button drag turns the camera alone until the next move. The orc runs, Shift walks.
/// Left click strikes straight ahead, click again to chain the three hits, or hold the button to keep attacking. 1 to 7 and Space cast, until the player changes them: see Sorts and Raccourcis. Escape stops the game and opens its options: see OptionsVue. Tab shows the spells: see Fil.
/// The combo clip, the root motion, the blade path and the effects all share V, the video frame of the validated render: they cannot drift apart.
[RequireComponent(typeof(CharacterController))]
public class Orc : MonoBehaviour
{
    public static Orc I;
    public Donnees donnees; public Animator animator; public AnimationClip repos, marche, course, combo; public Effet[] elans, contacts; public SkinnedMeshRenderer aura; public Light lumiereLame;
    public Sons sons; [System.NonSerialized] public Sorts sorts; [System.NonSerialized] public Fil fil;
    [Tooltip("Vitesses mesurées sur les animations : les pieds ne glissent pas.")] public float vMarche = 2.106f, vCourse = 4.89f;

    PlayableGraph graphe; AnimationMixerPlayable melange; readonly AnimationClipPlayable[] clips = new AnimationClipPlayable[9]; readonly float[] parts = new float[9]; Transform[] bras; readonly Quaternion[] pose = new Quaternion[4]; float vieux, reste; CharacterController corps; MaterialPropertyBlock bloc;
    float vitesse, cote, phase, tRepos, poids; bool frappe, suite, tenu; int coup; Vector3 ancre; Quaternion ancreR = Quaternion.identity; Effet elan;
    readonly List<(float v, Ecorce m, Vector3 p, Vector3 n, Vector3 d)> prevus = new(); bool calcule, explose; int passe;      // passe: the number of this blow, blade and wave together, see Ecorce.Deja
    /// The second hero, while she stands in for him.
    [System.NonSerialized] public Veuve veuve;
    /// Input can be replaced by a test.
    [System.NonSerialized] public bool pilote; [System.NonSerialized] public Vector2 axePilote; [System.NonSerialized] public bool courirPilote, clicPilote, tenuPilote; [System.NonSerialized] public float cap;   // heading in degrees: the orc faces it and the camera stays behind it
    [Tooltip("Rotation par pixel de souris, et rotation au clavier par seconde.")] public float sensibilite = .15f, rotationClavier = 180;
    /// Metres from the floor to the top of his head at size 1, the size every clip, blow and spell was made for.
    public const float HAUT = 2.18f;
    /// How big he is to be, 1 for HAUT. He gets there smoothly. The Widow keeps her own size.
    [System.NonSerialized] public float Grandeur = 1; float grand = 1;
    /// His size of the moment, without the swelling of the colossus: what the camera, the speeds and the reach go by. Taille: all included, what is laid on his body.
    public float Base => veuve ? 1 : grand; public float Taille => Base * sorts.colosse.Gonfle;
    /// How fast he moves for his size. A small one takes quicker steps, or he would crawl: at a third of the size, half of the speed.
    public float Allure => Mathf.Pow(Base, .7f);
    public float V { get; private set; } public bool Frappe => frappe; public float Poids => poids; public int CoupActuel => coup; public bool Sonne => Time.time < sonne; public Vector3 Vitesse { get; private set; }

    static readonly float[] CHOIX = { 14, 34 }, VISEE_FIN = { 6, 20, 44 }, SORTIE = { 11.5f, 28, LIBRE }; const float LIBRE = 64, FIN = 95;   // chain decision, end of aiming, when walking away cuts the end of a blow short: the blade has passed

    void Awake()
    {
        I = this; useGUILayout = false; Shader.SetGlobalFloat("_OrcT", 1); Shader.SetGlobalFloat("_SortT", 1); sorts = gameObject.AddComponent<Sorts>(); fil = gameObject.AddComponent<Fil>(); corps = GetComponent<CharacterController>(); bloc = new(); graphe = PlayableGraph.Create("Orc"); graphe.SetTimeUpdateMode(DirectorUpdateMode.Manual); melange = AnimationMixerPlayable.Create(graphe, 9); bras = System.Array.ConvertAll(new[] { "R_arm_twist", "R_arm_upper", "R_arm_lower", "R_hand" }, n => System.Array.Find(animator.GetComponentsInChildren<Transform>(), t => t.name == n));
        var L = new[] { repos, marche, course, combo, combo, donnees.surf, combo, donnees.salve, donnees.acier }; for (int i = 0; i < 9; i++) { clips[i] = AnimationClipPlayable.Create(graphe, L[i]); clips[i].SetApplyFootIK(false); graphe.Connect(clips[i], 0, melange, i); }
        AnimationPlayableOutput.Create(graphe, "Corps", animator).SetSourcePlayable(melange); graphe.Play();
        foreach (var r in GetComponentsInChildren<SkinnedMeshRenderer>(true)) if (r.sharedMaterial && r.sharedMaterial.shader.name == "Orc/Solide") r.renderingLayerMask |= ProfondeurHorde.Plein;      // not the hair: it is cut out
        Chargement.Geler();
    }
    /// One step of Etapes for each picture of the loading screen.
    IEnumerator Start()
    {
        var cam = Arene.I.cam; var ecran = Chargement.Ouvrir(cam); var rt = RenderTexture.GetTemporary(64, 36, 24, RenderTextureFormat.RGB111110Float, RenderTextureReadWrite.Linear, UniversalRenderPipeline.asset.msaaSampleCount); yield return null;      // URP draws in the format of the texture it is given: this one is that of the screen, or the card would build everything a second time in the middle of the fight
        var e = Etapes(cam).GetEnumerator(); while (true) { var but = cam.targetTexture; cam.targetTexture = rt; bool suite = e.MoveNext(); cam.targetTexture = but; if (!suite) break; ecran.Avancer(); yield return null; }
        RenderTexture.ReleaseTemporary(rt); cam.gameObject.AddComponent<Musique>(); ecran.Fermer();                                                 // after the ones that the two Preparer kill
    }
    /// All that has to be ready before the first fight, cut where the loading bar can move.
    IEnumerable Etapes(Camera cam)
    {
        Options.Appliquer(); sons.Preparer(gameObject); yield return null; float loin = cam.farClipPlane; foreach (float f in new[] { 2, 8, 20, 60, loin }) { cam.farClipPlane = f; cam.Render(); yield return null; } FindAnyObjectByType<Nature>().Preparer(transform.position); cam.Render(); yield return null;
        foreach (var e in elans) { Effet.Preparer(e, 2, cam); yield return null; } foreach (var e in contacts) { Effet.Preparer(e, 3, cam); yield return null; } for (int i = 0; i < donnees.demesure.Length; i++) { Effet.Preparer(donnees.demesure[i], i == 5 ? 8 : 2, cam); yield return null; }
        Ecorce.Preparer(cam); yield return null; foreach (var x in sorts.Preparer(this, cam)) yield return x; Voile.Preparer(transform, cam); yield return null; Veuve.Preparer(this, cam); yield return null; foreach (var x in Acte1.Preparer(cam)) yield return x; Gardien.Preparer(cam); yield return null;
    }
    void OnDestroy() { if (graphe.IsValid()) graphe.Destroy(); Options.Rendre(); }

    void Update()
    {
        float dt = Time.deltaTime; Vector2 axe; bool courir, clic; Grandir(dt); Lire(out axe, out courir, out clic); if (Partie.Fini) { axe = Vector2.zero; clic = tenu = false; } if (!veuve) sorts.Ecouter(axe); sorts.Avancer(dt);
        if (Time.time < sonne) { axe = Vector2.zero; clic = tenu = false; }
        if (frappe || veuve && veuve.Incante) Echauffer(); if (Partie.Fini) chaud = Time.time + 1; if (!EnCombat && !Gardien.Combat) Vie = Mathf.Min(1, Vie + REGAIN * dt);
        if (veuve) { if (clic || tenu) veuve.Lancer(); clic = tenu = false; if (veuve.Incante) axe = Vector2.zero; }
        if (sorts.salve.Tient && sorts.salve.V > sorts.salve.Sortie && (clic || tenu || axe.sqrMagnitude > .01f)) sorts.salve.Rompre(); if (sorts.acier.Tient && sorts.acier.V > Acier.SORTIE && (clic || tenu || axe.sqrMagnitude > .01f)) sorts.acier.Rompre(); if (sorts.tornade.Tourne || sorts.salve.Tient || sorts.acier.Tient) clic = tenu = false;
        if (sorts.Sauter(clic && sorts.Glisse)) { recul = transform.forward * (sorts.VitesseSurf * .55f * Allure); Commencer(4); }                    // off the blade straight into the first blow, which keeps the speed
        else if (!sorts.Glisse && (clic || tenu) && (!frappe || (coup == 2 && V > LIBRE))) Commencer(); else if (clic) suite = true;
        if (frappe && ((V > SORTIE[coup] && axe.sqrMagnitude > .01f && (coup == 2 || !suite && !tenu)) || V >= FIN)) frappe = false;
        Ravager(); Vector3 depart = transform.position;
        if (sorts.Glisse) Glisser(dt, axe); else if (sorts.tornade.Tourne) Tournoyer(dt, axe); else if (sorts.salve.Tient) Saluer(dt, sorts.salve.Pas, 300); else if (sorts.acier.Tient) Saluer(dt, sorts.acier.Pas, sorts.acier.Vire); else if (frappe) Combattre(dt); else Marcher(dt, axe, courir);
        if (recul.sqrMagnitude > .01f || vent != Vector3.zero) { var p = transform.position; Deplacer((recul + vent) * dt); vent = Vector3.zero; recul *= Mathf.Exp(-7 * dt); if (frappe) ancre += transform.position - p; }
        Vitesse = dt > 0 ? (transform.position - depart) / dt : Vector3.zero;
        poids = Mathf.MoveTowards(poids, frappe ? 1 : 0, dt / (frappe ? .09f : vitesse != 0 ? .22f : .38f)); Poser(dt, transform.position != depart); sorts.Poser(dt); sorts.tornade.Poser(dt); sorts.colosse.Poser(); Flechir(); Aura();
    }
    static readonly float[] ESSAIS = { .75f, 1.1f, 1.5f, HAUT };
    /// Key T, to try his sizes in the whole act: the next one, in metres. Not while a spell holds him: it keeps the size it was cast with.
    void Changer() { if (sorts.Occupe) return; int i = System.Array.FindIndex(ESSAIS, m => m > Grandeur * HAUT + .01f); Grandeur = ESSAIS[Mathf.Max(i, 0)] / HAUT; }
    public void Grandir(float dt)
    {
        if (grand != Grandeur) grand = Mathf.Abs(grand - Grandeur) < .002f ? Grandeur : Mathf.Lerp(grand, Grandeur, 1 - Mathf.Exp(-7 * dt)); float b = Base; if (Mathf.Approximately(corps.height, 2.1f * b)) return;      // the Veuve keeps hers
        corps.enabled = false; corps.stepOffset = .05f * b; corps.radius = .38f * b; corps.height = 2.1f * b; corps.center = Vector3.up * (1.07f * b); corps.enabled = true;
    }
    /// Every launch starts silent, before the first sound of the scene. Never remembered: L turns the sound on.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Muet() => AudioListener.volume = 0;
    void Lire(out Vector2 axe, out bool courir, out bool clic)
    {
        if (pilote) { axe = axePilote; courir = courirPilote; clic = clicPilote; tenu = tenuPilote; clicPilote = false; return; }
        var k = Keyboard.current; var s = Mouse.current; axe = Vector2.zero; courir = clic = tenu = false; bool tourne = s != null && s.rightButton.isPressed, regarde = !tourne && s != null && s.middleButton.isPressed, bouge = tourne; static float Axe(bool plus, bool moins) => (plus ? 1 : 0) - (moins ? 1 : 0);
        if (Raccourcis.Regle)                                                                    // he stands still, the keys go to the spells and the clicks to the menu
        {
            Lacher(); Vector2 p = s != null ? s.position.ReadValue() : default; if (s != null && s.leftButton.wasPressedThisFrame) surAide = SurAide(p); if (surAide && s.leftButton.wasPressedThisFrame) Cliquer(p); else Raccourcis.Regler(k, s != null ? fil.Sous(p) : -1); return;
        }
        if (k != null && k.escapeKey.wasPressedThisFrame) OptionsVue.Ouvrir();
        if (k != null && k.pageDownKey.wasPressedThisFrame) Acte1.Sauter(1); if (k != null && k.pageUpKey.wasPressedThisFrame) Acte1.Sauter(-1);
        if (k != null && k.nKey.wasPressedThisFrame) Arene.I.Peupler(Arene.I.monstres + 10); if (k != null && k.bKey.wasPressedThisFrame) Arene.I.Peupler(Arene.I.monstres - 10);
        if (k != null && (k.FindKeyOnCurrentKeyboardLayout("m") ?? k.mKey).wasPressedThisFrame) Agir("M");   // the letter M, which moves from one layout to the other
        if (k != null && k.lKey.wasPressedThisFrame) Agir("L"); if (k != null && k.kKey.wasPressedThisFrame) { Agir("K"); return; }
        if (!Partie.En && Raccourcis.Appuyee(Raccourcis.SOIN)) { Voile.Soigner(veuve ? veuve.transform : transform); Vie = Mathf.Min(1, Vie + SOIN); }      // to try the heal, until the second hero can cast it
        if (k != null && k.pKey.wasPressedThisFrame && !Raccourcis.Prend(Key.P)) Agir("P"); if (k != null && k.cKey.wasPressedThisFrame && !Raccourcis.Prend(Key.C)) Agir("C"); if (k != null && k.jKey.wasPressedThisFrame && !Raccourcis.Prend(Key.J)) Agir("J"); if (k != null && k.tKey.wasPressedThisFrame && !Raccourcis.Prend(Key.T)) Agir("T"); if (k != null && k.gKey.wasPressedThisFrame) Gueule.Vent = !Gueule.Vent; if (k != null && k.vKey.wasPressedThisFrame) Agir("V"); if (k != null && k.fKey.wasPressedThisFrame && !Raccourcis.Prend(Key.F)) Agir("F");      // a spell may already have F
        if (k != null)                                                                          // keys are named after their place on a US keyboard: wasd is ZQSD, q and e are A and E
        {
            float tour = Axe(k.eKey.isPressed && !Raccourcis.Prend(Key.E) || k.rightArrowKey.isPressed, k.qKey.isPressed && !Raccourcis.Prend(Key.Q) || k.leftArrowKey.isPressed); if (!tourne) cap += tour * rotationClavier * Time.deltaTime;
            axe = new Vector2(Mathf.Clamp(Axe(k.dKey.isPressed, k.aKey.isPressed) + (tourne ? tour : 0), -1, 1), Axe(k.wKey.isPressed || k.upArrowKey.isPressed, k.sKey.isPressed || k.downArrowKey.isPressed)); courir = !k.shiftKey.isPressed; bouge |= tour != 0 || axe != Vector2.zero;
        }
        if (s != null)
        {
            clic = s.leftButton.wasPressedThisFrame; if (clic) { surAide = !tourne && SurAide(s.position.ReadValue()); if (surAide) Cliquer(s.position.ReadValue()); } clic &= !surAide; tenu = s.leftButton.isPressed && !surAide; Arene.I.Zoomer(s.scroll.ReadValue().y); var d = s.delta.ReadValue() * (sensibilite * Options.Souris); if (Options.Inverse) d.y = -d.y; if (tourne) { cap += d.x; Arene.I.Incliner(-d.y); } if (regarde) Arene.I.Orbiter(d);
            if ((tourne || regarde) && Cursor.lockState != CursorLockMode.Locked) { curseur = s.position.ReadValue(); Cursor.lockState = CursorLockMode.Locked; } else if (!tourne && !regarde && Cursor.lockState == CursorLockMode.Locked) { Cursor.lockState = CursorLockMode.None; s.WarpCursorPosition(curseur); }
        }
        tenu |= Raccourcis.Tenue(Raccourcis.RAYON); if (bouge && !regarde) Arene.I.Rentrer();
    }
    Vector2 curseur;
    /// Gives the mouse pointer back, where it was taken.
    public void Lacher() { if (Cursor.lockState != CursorLockMode.Locked) return; Cursor.lockState = CursorLockMode.None; Mouse.current?.WarpCursorPosition(curseur); }

    void Marcher(float dt, Vector2 axe, bool courir)
    {
        // no side or back animation: like in WoW, the body turns towards the side step while the camera stays put, and backing up is the walk played in reverse
        bool recule = axe.y < -.01f, bouge = axe.sqrMagnitude > .01f; if (recule) axe = -axe; float but = !bouge ? 0 : recule ? -vMarche : courir ? vCourse : vMarche;
        vitesse = Mathf.MoveTowards(vitesse, but, dt * (Mathf.Abs(but) > Mathf.Abs(vitesse) ? 25 : 14));
        // the path follows the keys at once and the body catches up, always through the front: no curve when a side step starts or changes side. A stop first spends its speed in the same direction
        if (vitesse == 0 || vitesse * but > 0) cote = Mathf.Atan2(axe.x, axe.y) * Mathf.Rad2Deg;
        transform.rotation = Quaternion.Euler(0, cap + Mathf.MoveTowards(Mathf.DeltaAngle(cap, transform.eulerAngles.y), cote, dt * (veuve && veuve.Incante ? 42 : 620)), 0); Deplacer(Quaternion.Euler(0, cap + cote, 0) * Vector3.forward * (vitesse * Allure * dt));
    }
    // ------------------------------------------------------------------ surf
    /// Starts the ride, towards the keys or straight ahead. Not from the top of the slam.
    public bool Surfer(Vector2 axe)
    {
        if (frappe && coup == 2 && V > 40 && V < LIBRE) return false; Rompre(); cote = axe.sqrMagnitude > .01f ? Mathf.Atan2(axe.x, axe.y) * Mathf.Rad2Deg : Mathf.DeltaAngle(cap, transform.eulerAngles.y); return true;
    }
    void Glisser(float dt, Vector2 axe)
    {
        if (axe.sqrMagnitude > .01f) cote = Mathf.MoveTowardsAngle(cote, Mathf.Atan2(axe.x, axe.y) * Mathf.Rad2Deg, 420 * dt); abri = Mathf.Max(abri, Time.time + .15f); vitesse = sorts.VitesseSurf;
        transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.Euler(0, cap + cote, 0), 1100 * dt); Deplacer(transform.forward * (vitesse * Allure * dt));
    }
    /// Starts the whirlwind. Not from the top of the slam.
    public bool Tourner() { if (frappe && coup == 2 && V > 40 && V < LIBRE) return false; Rompre(); return true; }
    /// He drifts where the keys say and faces the view: the turn itself is laid on the body by Tornade, not on this object.
    void Tournoyer(float dt, Vector2 axe)
    {
        bool bouge = axe.sqrMagnitude > .01f; abri = Mathf.Max(abri, Time.time + .15f); vitesse = Mathf.MoveTowards(Mathf.Abs(vitesse), bouge ? sorts.tornade.Allure : 0, dt * 14); if (bouge) cote = Mathf.MoveTowardsAngle(cote, Mathf.Atan2(axe.x, axe.y) * Mathf.Rad2Deg, 420 * dt);
        transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.Euler(0, cap, 0), 400 * dt); Deplacer(Quaternion.Euler(0, cap + cote, 0) * Vector3.forward * (vitesse * Allure * dt));
    }
    /// The salvo and the giant steel walk him, as far as in their clips, towards the view.
    void Saluer(float dt, float pas, float vire) { abri = Mathf.Max(abri, Time.time + .15f); vitesse = cote = 0; transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.Euler(0, cap, 0), vire * dt); Deplacer(transform.forward * (pas * Base)); }
    /// Drops the blow in progress. What has already left the blade flies on.
    void Rompre()
    {
        sorts.salve.Rompre(); sorts.acier.Rompre(); if (!frappe) return; frappe = suite = false; prevus.Clear(); if (V > donnees.coups[coup].v1) return; elan.V = 1e6f; foreach (var e in outre) e.V = 1e6f;
    }
    void Deplacer(Vector3 d)
    {
        corps.Move(d); var p = transform.position; p.y = 0; transform.position = Acte1.Retenir(p, .45f * Base);
    }

    // ------------------------------------------------------------------ keys on screen
    static readonly string[] TOUCHES = { "V", "Personnage : ", "K", "Changer les touches des sorts", "L", "Son : ", "M", "Musique de combat : ", "F", "Rendu allégé : ", "P", "Gardien enchaîné, à l'essai : ", "C", "Caméra du gardien : ", "Z  S", "Avancer, reculer", "Q  D", "Pas de côté", "A  E", "Tourner", "Maj", "Marcher", "Clic gauche", "Frapper, maintenir : enchaîner", "J", "Partie de l'acte 1 : ", "T", "Taille, à l'essai : ", "G", "Souffle de la gueule : ", "#0", "Cri : provoquer", "#1", "Colosse de basalte", "#2", "Bande : museler (souris)", "#4", "Tornade, encore : lâcher", "#5", "Salve : trois croissants", "#7", "Acier géant : maintenir, lâcher", "#6", "Lien : attirer (souris)", "#3", "Surf", "Clic droit", "Tourner l'orc et la vue", "Clic molette", "Regarder autour", "Molette", "Zoom", "#9", "Soin, à l'essai", "B  N", "Ennemis, moins ou plus : ", "Page ↑ ↓", "Lieu : ", "Tab", "Revoir les sorts", "Échap", "Pause, options, quitter" };
    const int MENU = 7; bool aide = true;                                             // the first lines are clicked as well
    /// What the menu does, by its key or by a click on its line.
    void Agir(string t)
    {
        if (t == "V") { if (!frappe && !sorts.Occupe) Veuve.Basculer(this); } else if (t == "K") Raccourcis.Basculer(); else if (t == "L") Options.Son = !Options.Son; else if (t == "M") Musique.I.enabled = !Musique.I.enabled; else if (t == "F") Options.Alleger(); else if (t == "T") { if (!Partie.En) Changer(); } else if (t == "J") { if (Partie.I && !sorts.Occupe) Partie.Basculer(); } else if (t == "C") Options.Regler("boss", Options.Reculee ? 0 : 1); else if (t == "P") { if (Partie.I && !sorts.Occupe && !veuve) Partie.Affronter(); }
    }
    void Cliquer(Vector2 p) { float y = (Screen.height - p.y) * Options.Haut / Screen.height - Aide.y - 36; int i = Mathf.FloorToInt(y / 26); if (aide && i >= 0 && i < MENU) Agir(TOUCHES[2 * i]); else aide = !aide; }
    string Etat(string t) => t switch { "V" => veuve ? "sorcière" : "guerrier", "L" => Options.Son ? "oui" : "non", "J" => Partie.En ? "oui" : "non", "P" => Partie.Boss ? "oui" : "non", "C" => Options.Reculee ? "reculée" : "libre", "M" => Musique.I.enabled ? "oui" : "non", "F" => Options.Allege ? Options.Agrandisseur : "non", "B  N" => Arene.I.monstres.ToString(), "Page ↑ ↓" => Acte1.Titre, "T" => $"{Grandeur * HAUT:0.0#} m", "G" => Gueule.Vent ? "oui" : "non", _ => "" };
    bool surAide; GUIStyle texte; string fps = ""; int imageFps; float debutFps;
    /// In units of a screen Options.Haut high. A click folds or unfolds it: IMGUI gets no input event from the Input System, so Lire does the click.
    Rect Aide => new(Options.Haut * Screen.width / Screen.height - 366, 16, 350, aide ? 44 + 13 * TOUCHES.Length : 34);
    bool SurAide(Vector2 p) => Options.Rappel && Aide.Contains(new Vector2(p.x, Screen.height - p.y) * Options.Haut / Screen.height);
    void OnGUI()
    {
        if (Event.current.type != EventType.Repaint || Chargement.EnCours) return; texte ??= new GUIStyle { fontSize = 16, alignment = TextAnchor.MiddleLeft, normal = { textColor = Color.white } };
        GUI.matrix = Matrix4x4.Scale(Vector3.one * (Screen.height / Options.Haut)); var r = Aide; bool liste = Options.Rappel && !OptionsVue.Ouvert; if (liste) GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, new Color(.02f, .03f, .06f, .5f), 0, 8);
        void Ecrire(float x, float y, string s, Color c) { GUI.color = c; GUI.Label(new Rect(r.x + x, r.y + y, r.width - x, 26), s, texte); }
        Color or = new(1, .78f, .42f, .95f), gris = new(1, 1, 1, .8f); if (liste) { Ecrire(14, 4, "Touches", gris); Ecrire(r.width - 26, 4, aide ? "–" : "+", gris); } if (liste && aide) for (int i = 0; i < TOUCHES.Length; i += 2)
            {
                string t = TOUCHES[i]; bool vif = t == "K" && Raccourcis.Regle; if (i < 2 * MENU) { GUI.color = Color.white; GUI.DrawTexture(new Rect(r.x + 6, r.y + 37 + 13 * i, r.width - 12, 24), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, new Color(1, .55f, .18f, vif ? .4f : .14f), 0, 5); }
                Ecrire(14, 36 + 13 * i, t.StartsWith('#') ? Raccourcis.Nom(t[1] - '0') : t, vif ? Color.white : or); Ecrire(112, 36 + 13 * i, TOUCHES[i + 1] + Etat(t), gris);
            }
        // frame rate, top left: average over half a second, so that it can be read
        float ecoule = Time.unscaledTime - debutFps; if (ecoule >= .5f) { fps = $"{(Time.frameCount - imageFps) / ecoule:0} FPS"; imageFps = Time.frameCount; debutFps = Time.unscaledTime; }
        if (!Options.Fps && !OptionsVue.Ouvert) return; r = new(16, 16, 92, 34); GUI.color = Color.white; GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0, new Color(.02f, .03f, .06f, .5f), 0, 8); Ecrire(14, 4, fps, gris);
    }

    // ------------------------------------------------------------------ combo
    void Commencer(float debut = 0) { vieux = V; reste = 1; frappe = true; suite = false; coup = 0; V = debut; vitesse = 0; ancre = transform.position; ancreR = transform.rotation; Elan(); }
    void Elan()
    {
        entaille = default; mord = 0; if (Gardien.La) recul += Gardien.I.Appeler(this); passe = Partie.Passe(); elan = Effet.Lancer(elans[coup], V, ancre, ancreR); elan.transform.localScale = Vector3.one * Taille; calcule = explose = false; prevus.Clear(); if (coup == 2) Arene.I.slam = elan; outre.Clear();
        // layers of the video that "demesure" replaces: from behind the orc they were cut short or stayed hanging in the sky. The floor itself opens now, so the flat cracks and their slabs go too
        elan.Taire(coup == 0 ? new[] { "Arc_" } : coup == 2 ? new[] { "Arc_", "Fil_", "Sillage", "Flammes", "Lame_Feu", "Filaments", "Froid_", "Choc", "Couronne", "Suie", "C3_Lave", "Fissures", "Dalle_", "Pic_" } : new string[0]);
        Effet Outre(int i) { var e = Effet.Lancer(donnees.demesure[i], V, ancre, ancreR); e.transform.localScale = Vector3.one * Taille; e.Taire(Options.Flashs ? new[] { "X4_Choc" } : new string[0]); outre.Add(e); return e; }      // its black rays are drawn for the white picture
        if (coup == 0) { vague = Outre(0); vVague = V; } else if (coup == 1) Outre(1); else { Outre(2); Outre(3); faille = Outre(4); vFaille = V; }
    }
    // ------------------------------------------------------------------ what the blows send ahead, with or without the orc
    readonly List<Effet> outre = new(); Effet vague, faille; float vVague, vFaille; public const int GEYSERS = 15;
    /// How far ahead the crescent of the first blow has flown, and where and when each geyser of the rift bursts. In the frame of the effects.
    public static float Vol(float v) => 1.1f + 9.2f * (1 - Mathf.Exp(-Mathf.Max(v - 8.5f, 0) / 4.5f));
    public static (float v, Vector3 p) Geyser(int i) { int rang = i / 3, bord = i % 3 - 1; return (58.5f + 2.3f * rang + .6f * Mathf.Abs(bord), new Vector3(.1f, 0, 3.4f) + Quaternion.Euler(0, 34 * bord + (rang % 2 * 2 - 1) * 4, 0) * Vector3.forward * (2 + 1.95f * rang)); }   // a fan of three lines
    /// They kill what they meet.
    void Ravager()
    {
        if (vague && vague.gameObject.activeSelf && vague.V < 40)
        {
            float v = vague.V, z0 = Vol(vVague) - .5f, z1 = Vol(v) + .3f; if (v > 9 && v < 20) foreach (var m in Ecorce.Tous)
            {
                if (!m.Debout) continue; var l = vague.transform.InverseTransformPoint(m.Buste); if (Mathf.Abs(l.x) > 3 || l.z < z0 || l.z > z1 || m.Deja(passe)) continue;
                var q = vague.transform.rotation; sons.Toucher(); m.Trancher(0, m.Buste, q * new Vector3(.6f, .8f, 0), q); Effet.Lancer(contacts[0], 9, m.Buste - q * donnees.contacts[0].p * Base, q); Gerbe(m.Buste, q);
            }
            vVague = v;
        }
        if (faille && faille.gameObject.activeSelf && faille.V < 90)
        {
            float v = faille.V; for (int i = 0; i < GEYSERS; i++)
            {
                var g = Geyser(i); if (vFaille >= g.v || v < g.v) continue; var p = faille.transform.TransformPoint(g.p); if (i % 3 == 0) sons.Jaillir(i / 3); Arene.I.Secouer(60, 71);
                foreach (var m in Ecorce.Tous) if (m.Debout && Vector3.Distance(m.transform.position, p) < 1.9f * Taille) { Gerbe(m.Buste, Quaternion.identity); m.Souffler(p, .5f); }
                foreach (var x in Coeur.Tous) if (Vector3.Distance(x.transform.position, p) < 1.9f * Taille + .5f) { x.Blesser(.5f); break; }
            }
            vFaille = v;
        }
    }
    void Gerbe(Vector3 p, Quaternion q) => Effet.Lancer(donnees.demesure[5], 0, p, q);
    float contre, mord; Coeur coeur; Gardien.Touche entaille;      // mord: seconds the blade is still held in the flesh of the giant, entaille: where it will meet him; when this blow meets the roots that close the way, 0 for never; the heart it is about to cut
    void Combattre(float dt)
    {
        float avant = V;
        V = Mathf.Min(V + dt * (mord > 0 ? 4 : 30), FIN); mord -= Time.unscaledDeltaTime;      // it drags in him, it never stops
        if (coup < 2 && V >= CHOIX[coup]) { if (!suite && !tenu || coup + 1 >= Partie.Coups) { frappe = false; return; } suite = false; coup++; Elan(); }
        if (V < VISEE_FIN[coup])                                                                // turn the whole attack around the orc, towards its heading
        {
            float a = Mathf.MoveTowards(0, Mathf.DeltaAngle(ancreR.eulerAngles.y, cap), dt * (coup == 0 ? 1100 : 320)); var q = Quaternion.AngleAxis(a, Vector3.up); ancre = transform.position + q * (ancre - transform.position); ancreR = q * ancreR;
        }
        Vector3 cible = ancre + ancreR * (donnees.racine.Vec(V, .25f) * Taille); transform.rotation = ancreR * Quaternion.Euler(0, donnees.racine.Lire(V, 3, .25f), 0); Deplacer(cible - transform.position); ancre += transform.position - cible; var c = donnees.coups[coup];
        if (V < c.v1) { elan.transform.SetPositionAndRotation(ancre, ancreR); foreach (var e in outre) e.transform.SetPositionAndRotation(ancre, ancreR); }
        if (coup == 2 && avant < VISEE_FIN[2] && V >= VISEE_FIN[2]) sons.Effort();
        if (!calcule && V >= c.v0) { calcule = true; sons.Balayer(coup); Prevoir(c); contre = Racines.Atteint(this) ? (c.v0 + c.v1) / 2 : 0; coeur = Coeur.Devant(this); entaille = Gardien.La ? Gardien.I.Rencontrer(chemin, c.v0, coup == 1 ? 1.15f : 1.05f) : default; } if (entaille.membre != null && V >= entaille.v) { mord = Gardien.I.Entailler(entaille, coup, passe); entaille = default; } if (coeur && V >= (c.v0 + c.v1) / 2) { coeur.Blesser(coup == 2 ? 2 : 1, passe); coeur = null; } if (contre > 0 && V >= contre) { contre = 0; if (!Racines.I.Frapper(this)) { Rompre(); vitesse = 0; recul = transform.forward * (-7 * Allure); return; } }
        for (int i = prevus.Count - 1; i >= 0; i--) if (V >= prevus[i].v) { Toucher(prevus[i]); prevus.RemoveAt(i); }
        if (coup == 2 && (avant < 49.5f && V >= 49.5f || avant < 57.6f && V >= 57.6f)) Arene.I.Ralentir(.35f, .26f);   // hangs at the top of the jump, then on the blast
        if (coup == 2 && !explose && V >= 56.5f) { explose = true; sons.FrapperSol(); Vector3 p = ancre + ancreR * (donnees.impact * Taille); Arene.I.Secouer(56, 71); foreach (var m in Ecorce.Tous) if (m.Debout && Vector3.Distance(m.transform.position, p) < 5.2f * Taille && !m.Deja(passe)) { Gerbe(m.Buste, Quaternion.identity); m.Souffler(p, 2); } if (Gardien.La) Gardien.I.Souffler(p, 3.4f * Taille, passe); }
    }
    /// Blade against the monsters over the whole strike, on the recorded blade path: no hit is missed at a low frame rate. They keep walking meanwhile: each is met where it will be. A body is .6 m around the chest, from the shins to the skull: measured on the model, shoulders, arms and width of the blade included.
    static readonly Unity.Profiling.ProfilerMarker PREVOIR = new("Orc.Prevoir"); readonly System.Collections.Generic.List<(Vector3 a, Vector3 b)> chemin = new();
    void Prevoir(Coup c)
    {
        using var _ = PREVOIR.Auto(); float portee = 1 + (coup == 1 ? .8f : c.ext * .6f); chemin.Clear(); for (float v = c.v0; v <= c.v1; v += .02f) { Lame(v, out var a, out var b); chemin.Add((a, b)); }      // the same for all: read once, not once per monster
        foreach (var m in Ecorce.Tous)
        {
            if (!m.Debout) continue; Vector3 buste = m.Buste, vm = m.Vitesse / 30, pied = buste; float v0 = V, best = .6f * m.Ech, bv = -1, bs = 0; int i = 0;
            for (float v = c.v0; v <= c.v1; v += .02f) { pied = buste + vm * (v - v0); var (a, b) = chemin[i++]; Vector3 ab = b - a; float h2 = ab.x * ab.x + ab.z * ab.z, s = h2 < 1e-5f ? 0 : Mathf.Clamp(((pied.x - a.x) * ab.x + (pied.z - a.z) * ab.z) / h2, 0, portee); var p = a + ab * s; float d = new Vector2(p.x - pied.x, p.z - pied.z).magnitude; if (d < best && p.y > .2f * Taille && p.y < Mathf.Max(2.5f * m.Ech, 1.4f * Taille)) { best = d; bv = v; bs = s; } }
            if (bv < 0) continue; pied = Vector3.Scale(buste + vm * (bv - v0), new(1, 0, 1)); Lame(bv, out var A, out var B); Lame(bv - .1f, out var A0, out var B0); Lame(bv + .1f, out var A1, out var B1); Vector3 P = A + (B - A) * bs, vit = (A1 + (B1 - A1) * bs - A0 - (B0 - A0) * bs).normalized, n = Vector3.Cross(B - A, vit).normalized;
            if (coup == 2) { n = Vector3.ProjectOnPlane(n, Vector3.up); n = n.sqrMagnitude < .05f ? ancreR * Vector3.right : n.normalized; P = pied + Vector3.up * m.Ech; } else if (n.y < 0) n = -n;
            prevus.Add((bv, m, P, n, vit));
        }
    }
    void Lame(float v, out Vector3 a, out Vector3 b) { var L = donnees.lame; a = ancre + ancreR * (L.Vec(v, .125f) * Taille); b = ancre + ancreR * (new Vector3(L.Lire(v, 3, .125f), L.Lire(v, 4, .125f), L.Lire(v, 5, .125f)) * Taille); }
    /// The sparks of this blow where the blade meets something, turned the way it goes.
    public Quaternion Etinceler(Vector3 p, Vector3 d) { var c = donnees.contacts[coup]; var q = Quaternion.AngleAxis(Vector3.SignedAngle(Vector3.ProjectOnPlane(c.d, Vector3.up), Vector3.ProjectOnPlane(d, Vector3.up), Vector3.up), Vector3.up); Effet.Lancer(contacts[coup], Mathf.Ceil(c.v * 2) / 2, p - q * c.p * Base, q); return q; }
    void Toucher((float v, Ecorce m, Vector3 p, Vector3 n, Vector3 d) t)
    {
        if (t.m.Condamne) return; sons.Toucher(); Gerbe(t.p, Quaternion.LookRotation(Vector3.ProjectOnPlane(t.d, Vector3.up) + Vector3.up * .01f)); if (coup < 2) { Arene.I.Ralentir(.40f, .11f); Arene.I.Percuter(t.p, coup == 0 ? .022f : .034f); }
        bool neuf = !t.m.Deja(passe); if (coup == 2) { if (neuf) t.m.Trancher(2, t.p, t.n, ancreR, 2); return; }
        var q = Etinceler(t.p, t.d); if (neuf) t.m.Trancher(coup, t.p, t.n, q); Arene.I.Secouer(coup == 0 ? 9 : 26, coup == 0 ? 14 : 33);
    }

    // ------------------------------------------------------------------ claws
    /// From 0 to 1. A blow takes a tenth of it, it comes back once nobody has struck for a while. He only dies in a run of act 1, see Partie.cs: else there is always a little left.
    public float Vie { get; private set; } = 1; const float COUP = .10f, RESTE = .04f, CALME = 4, REGAIN = .2f, SOIN = .10f; float chaud;
    /// He has just struck, cast or been hit.
    public bool EnCombat => Time.time < chaud; public void Echauffer() => chaud = Time.time + CALME;
    /// Pushed at this speed during this picture: the breath of the skull. He goes on with what he was doing.
    public void Pousser(Vector3 v) => vent = v; Vector3 vent;
    Vector3 recul, choc; float sonne, abri, tChoc = -9; Transform[] echine;
    /// Nothing can hurt him now: he glides, spins, or has just been hit.
    public bool Abrite => Time.time < abri;
    /// Nothing protects him any more, neither a glide nor the stone armour, which bursts: the great light of the guardian goes through.
    public void Decouvrir() { abri = 0; sorts.colosse.Ceder(); }
    /// Clawed: the orc staggers back one step, unless he is striking: then he only flinches. A blow taken never stops an attack, but for that of a giant. d: direction of the blow, on the floor. force: the part of his life that a giant takes, see Gardien.cs.
    public void Encaisser(Vector3 d, Ecorce qui, bool petit = false, float force = 0)
    {
        if (Time.time < abri || Partie.Fini) return; Echauffer(); if (sorts.Riposter(d, qui)) return; Vie = Partie.En ? Mathf.Max(0, Vie - (force > 0 ? force : Partie.Griffe(qui, petit))) : Mathf.Max(RESTE, Vie - COUP); if (Vie <= 0) { sons.Encaisser(); Rompre(); recul = d * (5 * Allure); Partie.I.Tomber(); return; } abri = Time.time + .9f; tChoc = Time.time; choc = d; sons.Encaisser(); Arene.I.Secouer(9, 14); if (force <= 0 && (frappe || sorts.acier.Tient || veuve && veuve.Incante)) return;
        Rompre(); sonne = Time.time + (force > 0 ? .60f : .32f); vitesse = 0; recul = d * ((force > 0 ? 15 : 6.4f) * Allure);
    }
    /// Life taken from the dead.
    public void Reprendre(float part) => Vie = Mathf.Min(1, Vie + part);
    /// Up again, whole, at once at the size he has to be.
    public void Renaitre() { Vie = 1; chaud = sonne = 0; recul = Vector3.zero; Rompre(); Grandir(99); }
    /// The blow bends the back and throws the head, on top of any pose.
    void Flechir()
    {
        float t = Time.time - tChoc; if (t > .6f) return; var qui = veuve ? veuve.animator : animator; if (echine == null || !echine[0].IsChildOf(qui.transform)) echine = System.Array.ConvertAll(new[] { "spine_01", "spine_02", "spine_03", "neck", "head" }, n => System.Array.Find(qui.GetComponentsInChildren<Transform>(), x => x.name == n));
        float a = 9 * Mathf.SmoothStep(0, 1, t / .07f) * (1 - Mathf.SmoothStep(0, 1, (t - .07f) / .5f)); var q = Quaternion.AngleAxis(a, Vector3.Cross(Vector3.up, choc)); foreach (var o in echine) o.rotation = q * o.rotation;
    }

    // ------------------------------------------------------------------ pose
    const float GENOU = 61;
    void Poser(float dt, bool deplace)
    {
        if (veuve) { veuve.Poser(dt, vitesse); return; }
        float m = Mathf.Clamp01(Mathf.Abs(vitesse) / vMarche), c = Mathf.InverseLerp(vMarche, vCourse, vitesse); tRepos += dt;
        float suivante = phase + dt * Allure / Taille * Mathf.Sign(vitesse) * Mathf.Lerp(m / marche.length, 1 / course.length, c);
        if (deplace && !frappe && !sorts.Glisse && !sorts.tornade.Tourne && !sorts.salve.Tient && !sorts.acier.Tient && m > .1f) sons.Pas(phase, suivante, vitesse < 0, c > .5f);
        phase = m < .01f ? 0 : Mathf.Repeat(suivante, 1);
        if (!frappe && poids > 0) V = Mathf.Min(V + dt * 12, FIN);                                // the end of the gesture keeps drifting while it blends out: nothing freezes
        float p = Mathf.SmoothStep(0, 1, poids), chute = Partie.Fini ? Mathf.SmoothStep(0, 1, Partie.I.Mort / .45f) : 0; p = Mathf.Max(p, chute); clips[0].SetTime(tRepos % repos.length); clips[1].SetTime(phase * marche.length); clips[2].SetTime(phase * course.length); clips[3].SetTime((chute > 0 ? GENOU : V) / 30);      // his life is gone: he falls on one knee, as after his great leap
        reste = Mathf.MoveTowards(reste, 0, dt / .13f); vieux = Mathf.Min(vieux + dt * 12, FIN); clips[4].SetTime(vieux / 30); float r = Mathf.SmoothStep(0, 1, reste);   // a new combo fades out of the pose where the last one was cut
        float s = Mathf.SmoothStep(0, 1, sorts.PoidsSurf), w = (1 - s) * Mathf.SmoothStep(0, 1, sorts.tornade.Poids), y = (1 - s - w) * Mathf.SmoothStep(0, 1, sorts.salve.Poids), z = (1 - s - w - y) * Mathf.SmoothStep(0, 1, sorts.acier.Poids), l = 1 - s - w - y - z; clips[8].SetTime(sorts.acier.V / 30); parts[8] = z; clips[7].SetTime(sorts.salve.V / 30); parts[7] = y; clips[5].SetTime(sorts.TempsSurf); clips[6].SetTime(sorts.tornade.Image / 30); parts[6] = w; parts[0] = (1 - m) * (1 - p) * l; parts[1] = m * (1 - c) * (1 - p) * l; parts[2] = m * c * (1 - p) * l; parts[3] = p * (1 - r) * l; parts[4] = p * r * l; parts[5] = s;
        // the sword arm is blended in the frame of the body: joint by joint, the half turn of the dragging arm sent the blade through the legs
        float somme = 0; if (Mathf.Max(parts) < .9999f) for (int i = 0; i < 9; i++) if (parts[i] > 0)
        {
            for (int k = 0; k < 9; k++) melange.SetInputWeight(k, k == i ? 1 : 0); graphe.Evaluate(); somme += parts[i];
            for (int b = 0; b < 4; b++) { var q = Quaternion.Inverse(transform.rotation) * bras[b].rotation; pose[b] = somme == parts[i] ? q : Quaternion.Slerp(pose[b], q, parts[i] / somme); }
        }
        for (int k = 0; k < 9; k++) melange.SetInputWeight(k, parts[k]); graphe.Evaluate(); if (somme > 0) for (int b = 0; b < 4; b++) bras[b].rotation = transform.rotation * pose[b];
    }
    void Aura()
    {
        float o = donnees.auraOpacite.Lire(V) * poids * .3f;   // full strength, the night veil turned the blade into a flat yellow shape
        aura.enabled = o > .01f; bloc.SetFloat("_Opacite", o); bloc.SetFloat("_Teinte", donnees.auraTeinte.Lire(V) * .75f); bloc.SetFloat("_T", V); aura.SetPropertyBlock(bloc);
        float e = donnees.lameEnergie.Lire(V) * poids / (4 * Mathf.PI * Mathf.PI) * (1 + .8f * Musique.I.Force); lumiereLame.enabled = e > .01f; lumiereLame.intensity = e * Base * Base; lumiereLame.range = 8 * Base; lumiereLame.transform.position = ancre + ancreR * (donnees.lamePos.Vec(V) * Base);
    }
}
