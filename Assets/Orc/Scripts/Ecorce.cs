using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

/// Husk of bare wood under a stag skull. It walks out of the mist towards the orc, rears up and claws. The blade slices it along its real plane, the ground slam blows it away; the pieces burn to embers, then another one comes out of the mist.
public partial class Ecorce : MonoBehaviour
{
    public SkinnedMeshRenderer peau; public Animator animator; public AnimationClip repos, marche, attaque; public Material[] matieres; public Light lueur; public MeshRenderer[] yeux; public AudioSource souffle;
    [Tooltip("Vitesse mesurée sur l'animation : les pieds ne glissent pas.")] public float vMarche = 1 / 1.4f;
    /// The other kind, on four legs: see Rodeur.cs.
    public bool rodeur;
    public static readonly List<Ecorce> Tous = new();
    /// Set by a test: nobody moves, nobody comes back.
    public static bool fige;

    // ------------------------------------------------------------------ size and strength
    /// Metres from the floor to the top of its skull as it was modelled; Ech: how much of that it is now, 1 in the free game. Every distance of this script is that of a full one, times Ech.
    public const float HAUT = 2.3f; public float Ech { get; private set; } = 1; public float H => HAUT * Ech; float Vif => Mathf.Pow(Ech, -.45f);      // short legs step faster
    /// The strong one of a place: it waits at its post until he comes near or strikes it. See Partie.cs.
    public bool Elite { get; private set; } bool eveille; Vector3 poste; float vie, leve = 1; Vector3 pousse; int passe;
    /// Has this blow or this spell already struck it? For those that go through it over several pictures.
    public bool Deja(int p) { if (Partie.En && passe == p) return true; passe = p; return false; }
    /// Life in a run of act 1, counted here only, before the four ways to die below. force: how many blows of the sword it is worth. True: it holds, and feels it: thrown back, bark in the air, a red gash that stays.
    bool Tient(float force, Vector3 sens, Vector3 point, Vector3 normale)
    {
        if (!Partie.En || acheve || !vivant || mort != null) return false; bool tombe = Tombe(force); vie -= force * faible * Partie.Coup; eveille = true; if (tombe) return false; if (lie) Orc.I.sorts.lien.Partager(this, force);
        sens = Plat(sens).normalized; Sursauter(sens, .7f + .3f * force); pousse = sens * (2.2f * Mathf.Min(force, 2) * Mathf.Min(1, Orc.I.Base / Ech)); Entailler(point, normale, sens); return true;
    }
    /// Would this blow kill it? faible: how much more it hurts, tied by the thread at its last level.
    public bool Tombe(float force) => vie <= force * faible * Partie.Coup; [System.NonSerialized] public float faible = 1;
    // ---- the gashes: each one goes with the closest bone, see Solide.shader
    const int PLAIES = 6; readonly (Transform os, Vector3 p, Vector3 n, float t)[] plaies = new (Transform, Vector3, Vector3, float)[PLAIES]; int nPlaies; readonly Vector4[] plaieOu = new Vector4[PLAIES], plaieSens = new Vector4[PLAIES]; static readonly int PLAIE_N = Shader.PropertyToID("_PlaieN"), PLAIE_OU = Shader.PropertyToID("_PlaieOu"), PLAIE_SENS = Shader.PropertyToID("_PlaieSens");
    void Entailler(Vector3 p, Vector3 n, Vector3 sens)
    {
        n = (n + Random.insideUnitSphere * .55f).normalized; p.y = Mathf.Clamp(p.y + Random.Range(-.06f, .28f) * H, transform.position.y + .30f * H, transform.position.y + .80f * H); Transform os = buste; float d = 1e9f; foreach (var b in peau.bones) { float l = (b.position - p).sqrMagnitude; if (l < d) { d = l; os = b; } }
        p = Vector3.MoveTowards(new(buste.position.x, p.y, buste.position.z), new(p.x, p.y, p.z), .22f * Ech); plaies[nPlaies++ % PLAIES] = (os, os.InverseTransformPoint(p), os.InverseTransformDirection(n), Time.time); Partie.Eclats(p - sens * (.2f * Ech), -sens, Ech);
    }
    void Saigner()
    {
        int n = Mathf.Min(nPlaies, PLAIES); if (n == 0) return; for (int i = 0; i < n; i++) { var x = plaies[i]; if (!x.os) return; Vector3 p = x.os.TransformPoint(x.p), s = x.os.TransformDirection(x.n); plaieOu[i] = new(p.x, p.y, p.z, Time.time - x.t); plaieSens[i] = new(s.x, s.y, s.z, Ech); }
        bloc.SetFloat(PLAIE_N, n); bloc.SetVectorArray(PLAIE_OU, plaieOu); bloc.SetVectorArray(PLAIE_SENS, plaieSens); peau.SetPropertyBlock(bloc);
    }

    // ------------------------------------------------------------------ life
    const float PORTEE = 1.75f, TOUCHE = 2.15f, ARME = .70f, IMPACT = .985f, NAISSANCE = 12.4f, PERDU = 22;   // starts its blow, still reaches the orc; end of aiming and claws at their lowest, in seconds; comes out of the mist, left behind by the orc
    static PlayableGraph troupe; static bool enAttente; bool aPoser; AnimationPlayableOutput sortie; AnimationMixerPlayable melange; readonly AnimationClipPlayable[] clips = new AnimationClipPlayable[3]; Transform buste, tete; readonly Transform[] epaules = new Transform[2]; int[] membre; CapsuleCollider corps; MaterialPropertyBlock bloc;
    /// Where it stands. All the others read it several times per frame: kept here, because asking Unity for a position costs far more than reading one.
    Vector3 ici;
    bool vivant, griffe; float tAttaque = -1, pause, pas, tRepos, pMarche, pAttaque, retour, presence; static int leves;   // leves: how many have come out so far
    public bool Vivant => vivant && mort == null; public bool Attaque => tAttaque >= 0; public bool Debout => fente < 0 && (vivant && mort == null && !Condamne || morceaux.Exists(m => m.debout));
    /// Where the blade has to pass, and how fast that place moves.
    public Vector3 Buste => vivant ? buste.position : transform.position; public Vector3 Vitesse { get; private set; }

    // ------------------------------------------------------------------ what the spells of the orc do to it, and its own
    const float VISEE = 8.6f; float Incantation => Ech < .6f ? 1.8f : 2.6f; float rage, muet, tu, feu, ardent, ton, vise, attente, tSort = -1, tSursaut = -9, force; Vector3 sens; bool mage; Orbe orbe; Transform[] mains; static readonly int RAGE = Shader.PropertyToID("_Rage"), VISE = Shader.PropertyToID("_Vise"), TEINTE = Shader.PropertyToID("_Teinte"); static readonly Color FROID = new(.10f, .95f, .78f), ROUGE = new(1, .13f, .04f);
    /// Where its magic comes from: the mouth of the skull. Any other monster has to tell its own place, direction and size, the red strip winds around it.
    public Vector3 Source => (yeux[0].transform.parent.position + yeux[1].transform.parent.position) / 2 + yeux[0].transform.parent.rotation * (new Vector3(0, -.20f, .10f) * Ech); public Quaternion SourceSens => yeux[0].transform.parent.rotation * Quaternion.Euler(60, 0, 0); public float SourceRayon => .185f * Ech;   // the muzzle points 60 degrees down
    /// Somewhere in its antlers, x from -1 to 1.
    public Vector3 Bois(float x) => (yeux[0].transform.parent.position + yeux[1].transform.parent.position) / 2 + yeux[0].transform.parent.rotation * (Ech * (x < 0 ? new Vector3(x * .36f, .19f - .20f * x, -.05f) : new Vector3(.05f + x * .06f, .17f + .07f * x, -.03f)));      // one antler is broken
    /// Between its claws, where the ball of cold light grows.
    public Vector3 Foyer => (mains[0].position + mains[1].position) / 2 + (transform.forward * .25f + Vector3.up * .30f) * Ech;
    public bool Mage => vivant && mage; public bool Incante => vivant && tSort >= 0; public bool Provoque => Time.time < rage; public bool Muet => Time.time < muet;
    public void Enchanter(bool b) { mage = b; attente = Random.Range(.4f, 1.4f); }
    /// The orc has shouted: red heart, it drops everything and runs at him.
    public void Provoquer(float duree) { rage = Time.time + duree * Random.Range(.9f, 1.1f); pause = 0; Sursauter(Plat(transform.position - Orc.I.transform.position), 1); if (tSort >= 0) { tSort = -1; orbe.Eclater(); } }
    /// Gagged: what it was casting breaks. True if there was something to break.
    public bool Museler(float duree) { bool b = tSort >= 0; if (b) { tSort = -1; orbe.Eclater(); } muet = Time.time + duree; attente = 1; tAttaque = -1; pause = .7f; Sursauter(Plat(Orc.I.transform.position - transform.position), 1.7f); return b; }
    /// Its claws met the armour of fire: it leans back and burns where it stands.
    public void Bruler(Vector3 d, float force = 1) { if (Tient(force, d, Buste, Vector3.up) || !acheve && Retenue(e => e.Bruler(d, force)) || Retarder(() => Bruler(d))) return; Mourir(); var m = morceaux[^1]; m.debout = false; m.coupe = m.touche = V; m.axeBerce = Vector3.Cross(Vector3.up, d); m.berceT = new float[] { 0, 3, 9, 20, 40 }; m.berceA = new[] { 0, .10f, .20f, .26f, .60f }; m.feu0 = V + 3; m.feu1 = V + 34; }
    public void Viser() => vise = 1;
    /// Pushed at this speed, by the breath of the skull.
    public void Pousser(Vector3 v) => pousse = v;
    // ---- the shout of act 1, see Sorts.Crier
    /// Silent: it claws, it does not cast. Not the gag of the strip, which also stops it.
    public void Taire(float duree) => tu = Time.time + duree; public bool Tu => Time.time < tu;
    /// The strong one, still waiting at its post: the shout does not wake it.
    public bool Dort => Elite && !eveille;
    /// On fire: it still runs at him, and loses about PERTE blows of its life in BRASIER seconds: they do not all fall together.
    public void Embraser() { feu = Time.time + BRASIER; perte = PERTE * Random.Range(.8f, 1.4f); } const float BRASIER = 4, PERTE = .6f; float perte;
    void Consumer(float dt)
    {
        bool b = Time.time < feu; ardent = Mathf.MoveTowards(ardent, b ? 1 : 0, dt / (b ? .25f : .8f)); if (!b || mort != null) return;
        for (float r = dt * (Ech < .6f ? 9 : 26); Random.value < r; r--) Orc.I.sorts.Souffler(peau.bones[Random.Range(0, peau.bones.Length)].position, Vitesse * .8f, 1, false, .62f * Ech + .06f, .1f * Ech, 1.3f, 1.2f);
        float k = perte * dt / BRASIER; if (Tombe(k)) { feu = 0; Bruler(Plat(transform.position - Orc.I.transform.position).normalized); } else vie -= k * faible * Partie.Coup;
    }
    /// The blast of the shout: torn into flakes of its own matter, whatever that is: the graphics card moves them, see _ECLATE in Solide.shader. One that holds bends and is thrown back.
    public void Dechirer(Vector3 centre, float force)
    {
        Vector3 d = Plat(transform.position - centre).normalized; if (Tient(force, d, Buste, -d)) { pousse = d * 10; Sursauter(d, 2); Saisir(.9f); return; }
        if (!acheve && Retenue(e => e.Dechirer(centre, force)) || Retarder(() => Dechirer(centre, force))) return; if (vivant) Mourir();
        foreach (var m in morceaux) if (m.debout) { m.debout = false; m.eclat = m.feu = true; m.coupe = m.touche = V; m.feu0 = V + 16; m.feu1 = V + 46; m.flash = .25f; m.r.sharedMaterials = new[] { Eclate }; m.r.renderingLayerMask &= ~ProfondeurHorde.COUCHE; m.r.localBounds = new Bounds(m.m.bounds.center, Vector3.one * 9); var v = d * 7; m.b.SetVector(ECLAT_SENS, new Vector4(v.x, v.y, v.z, Mathf.Sqrt(Ech))); }
    }
    /// One for each kind of creature, made from the first that dies.
    Material Eclate { get { if (eclates.TryGetValue(matieres[0], out var eclate) && eclate) return eclate; eclates[matieres[0]] = eclate = new Material(matieres[0]); eclate.DisableKeyword("_DEVANT"); eclate.EnableKeyword("_ECLATE"); eclate.SetFloat("_ZTest", (float)UnityEngine.Rendering.CompareFunction.LessEqual); eclate.SetFloat("_ZWrite", 1); return eclate; } }
    static readonly Dictionary<Material, Material> eclates = new(); static readonly int ECLAT = Shader.PropertyToID("_Eclat"), ECLAT_SENS = Shader.PropertyToID("_EclatSens"), ARDENT = Shader.PropertyToID("_Ardent");
    /// Dead, or about to be: its cut is being computed.
    public bool Perdu => !vivant || mort != null;
    /// Tied by the beads of the orc, see Lien.cs: what kills it runs on to the others.
    [System.NonSerialized] public bool lie; public bool Condamne => lie && Orc.I.sorts.lien.Court; bool Retenue(System.Action<Ecorce> pareil, System.Action<Ecorce> avant = null) => vivant && lie && Orc.I.sorts.lien.Retenir(this, pareil, avant);
    /// Drops what it was doing and stands there for a while.
    public void Saisir(float duree) { tAttaque = -1; pause = Mathf.Max(pause, duree); attente = Mathf.Max(attente, duree); if (tSort >= 0) { tSort = -1; orbe.Eclater(); } }
    /// Dragged by the chest to p, its feet behind, h above the floor. f: how hard, 0 to 1.
    public void Trainer(Vector3 p, float f, float h) { if (!vivant) return; traine = true; but = p; tire = f; haut = h; Saisir(.3f); }
    bool traine; Vector3 but; float tire, haut, incline, vIncline;
    /// The tornado of the orc drags it in a spiral, bent towards him: its feet no longer decide. f from 0 to 1.
    public void Aspirer(Vector3 centre, float f) { if (!vivant) return; vent = f; oeil = centre; if (f >= .3f) Saisir(.5f); }
    float vent, plie; Vector3 oeil;
    public void Sursauter(Vector3 d, float f) { sens = d.normalized; force = f; tSursaut = Time.time; }
    /// It raises its claws, the ball grows between them, then it throws.
    void Incanter(float dt, Vector3 d)
    {
        Tourner(d, 100 * dt); if (tSort < 0) { if ((attente -= dt) <= 0 && (orbe = Orc.I.sorts.Orbe())) { tSort = 0; orbe.Charger(this); } return; }
        tSort += dt; orbe.Grandir(tSort / Incantation); if (tSort < Incantation) return; orbe.Partir(Orc.I.transform.position); tSort = -1; attente = Random.Range(1.4f, 2.6f); tAttaque = .80f; griffe = true; souffle.Play();
    }
    /// On top of any pose: thrown back by the shout, pulled by the strip, then the skull shakes to get rid of the gag.
    void Secouer()
    {
        float t = Time.time - tSursaut; if (t < .6f) { float a = force * 24 * Mathf.SmoothStep(0, 1, t / .07f) * (1 - Mathf.SmoothStep(0, 1, (t - .09f) / .5f)); var q = Quaternion.AngleAxis(a, Vector3.Cross(Vector3.up, sens)); buste.rotation = q * buste.rotation; tete.rotation = q * tete.rotation; }
        if (Mathf.Abs(incline) > 1) { var q = Quaternion.AngleAxis(-incline * 1.25f, transform.right); foreach (var o in epaules) o.rotation = q * o.rotation; tete.rotation = Quaternion.AngleAxis(-incline * .7f, transform.right) * tete.rotation; }      // arms and head stay behind
        if (plie > .01f) { Vector3 d = Plat(oeil - transform.position).normalized; var q = Quaternion.AngleAxis(46 * plie + 5 * plie * Mathf.Sin(Time.time * 23), Vector3.Cross(Vector3.up, d)); buste.rotation = q * buste.rotation; }
        if ((Time.time < muet || mage && Tu) && t > .35f) { float a = 15 * Mathf.Sin(Time.time * 21) * (.5f + .5f * Mathf.Sin(Time.time * 3.1f)); tete.rotation = Quaternion.AngleAxis(a, Vector3.up) * Quaternion.AngleAxis(a * .5f, transform.forward) * tete.rotation; }
    }

    void Awake()
    {
        corps = GetComponent<CapsuleCollider>(); bloc = new(); lueurPortee = lueur.range; peau.renderingLayerMask |= ProfondeurHorde.Plein;
        var os = peau.bones; Transform Os(string n) => System.Array.Find(os, b => b.name == n); buste = Os(rodeur ? "thorax" : "chest"); tete = Os("tete"); mains = new[] { Os("main_R"), Os("main_L") }; epaules[0] = Os("bras_R"); epaules[1] = Os("bras_L");
        var limbe = System.Array.ConvertAll(os, b => b.IsChildOf(epaules[0]) ? 1 : b.IsChildOf(epaules[1]) ? 2 : 0); membre = System.Array.ConvertAll(peau.sharedMesh.boneWeights, w => limbe[w.boneIndex0]); Cacher();
    }
    /// One graph for all of them: Unity works their poses out together, spread over the cores. One graph each, evaluated one after the other, made the processor wait a hundred times per frame.
    void Brancher()
    {
        if (!troupe.IsValid()) { troupe = PlayableGraph.Create("Ecorces"); troupe.SetTimeUpdateMode(DirectorUpdateMode.Manual); troupe.Play(); }
        melange = AnimationMixerPlayable.Create(troupe, 3); var L = new[] { repos, marche, attaque }; for (int i = 0; i < 3; i++) { clips[i] = AnimationClipPlayable.Create(troupe, L[i]); clips[i].SetApplyFootIK(false); troupe.Connect(clips[i], 0, melange, i); }
        sortie = AnimationPlayableOutput.Create(troupe, "Corps", animator); sortie.SetSourcePlayable(melange);
    }
    void Debrancher() { if (!troupe.IsValid()) return; troupe.DestroyOutput(sortie); troupe.DestroySubgraph(melange); if (Tous.Count == 0) { troupe.Destroy(); enAttente = false; } }      // statics outlive the game in this editor
    /// The poses of this frame, once they have all decided what they do: called by Arene after every Update, and before that only if a body is about to be cut in the pose of now.
    public static void Animer()
    {
        if (!enAttente) return; using var _ = ANIMER.Auto(); enAttente = false; troupe.Evaluate(); foreach (var e in Tous) { if (!e.vivant) continue; e.aPoser = false; if (e.calcul == null && e.mort == null) e.Secouer(); else e.Tenir(); }
    }
    readonly Quaternion[] tenue = new Quaternion[4];
    /// It is about to fall apart: the clips no longer move, and what Secouer had bent stays as it was.
    void Tenir() { buste.localRotation = tenue[0]; tete.localRotation = tenue[1]; epaules[0].localRotation = tenue[2]; epaules[1].localRotation = tenue[3]; }
    void Noter() { tenue[0] = buste.localRotation; tenue[1] = tete.localRotation; tenue[2] = epaules[0].localRotation; tenue[3] = epaules[1].localRotation; }
    void OnEnable() { if (Tous.Count == 0) leves = 0; Tous.Add(this); Brancher(); while (morceaux.Count > 0) Retirer(morceaux[0]); if (vivant) Cacher(); tAttaque = -1; }
    /// Those still in the mist come out one after the other: whatever their number, all are there in 12 s.
    public static void Etaler() { int i = 0; foreach (var e in Tous) if (!e.vivant) e.retour = .6f + 12f * i++ / Tous.Count * (Partie.En ? .35f : 1); }
    /// The orc has been put somewhere else: they all go, and come out of the mist one after the other around him.
    public static void Disperser() { foreach (var e in Tous.ToArray()) { e.gameObject.SetActive(false); e.gameObject.SetActive(true); } Etaler(); }
    void OnDisable() { Oublier(); Tous.Remove(this); lie = false; Debrancher(); }
    void Cacher() { Montrer(false); Vitesse = Vector3.zero; }
    void Montrer(bool b) { lie = traine = false; faible = 1; vivant = peau.enabled = corps.enabled = lueur.enabled = b; foreach (var y in yeux) y.enabled = b; }

    static Vector3 Plat(Vector3 v) { v.y = 0; return v; }
    /// Three out of four come from where the player is looking; never next to another one, nor behind a rock.
    public void Naitre()
    {
        Ech = 1; Elite = eveille = false; bool petit = false; if (Partie.En) { if (rodeur) { Surgir(); return; } Ech = Partie.I.Espece(this, out bool chef, out poste); petit = Ech < .6f; if (Gueule.Crache(this, chef, poste != Vector3.zero)) return; if (chef || poste != Vector3.zero) { Elite = chef; Placer(poste); if (!chef) { leve = 0; Ondes.Percer(poste, .55f, .12f); } return; } }
        bool devant = leves++ % 4 != 3; Vector3 orc = Orc.I.transform.position, place = orc; float note = -1;
        bool lance = petit && Partie.Lance(this); for (int i = 0; i < 16; i++)
        {
            Vector3 d = Quaternion.Euler(0, devant ? Orc.I.cap + Random.Range(-38f, 38f) * (petit ? 1.6f : 1) : Random.Range(0f, 360f), 0) * Vector3.forward, p = Porte.Naissance(orc + d * (lance ? Random.Range(6f, 9.5f) : petit ? Random.Range(3.4f, 7.5f) : NAISSANCE), orc); float n = NAISSANCE; if (Partie.En && Racines.Separe(p, orc) || petit && Acte1.I.Bord(p) < .5f) continue; if (Acte1.I && !petit) { p = Acte1.Naissance(p, orc, devant); d = Plat(p - orc); n = Mathf.Min(n, d.magnitude); } foreach (var e in Tous) if (e != this && e.vivant) n = Mathf.Min(n, Vector3.Distance(p, e.ici)); foreach (var r in Arene.I.Rochers) { var x = new Vector3(r.x - orc.x, 0, r.y - orc.z); if (x.sqrMagnitude < 180 && Vector3.Angle(d, x) < 9) n *= .5f; } if (n > note) { note = n; place = p; }
        }
        if (note < 0) place = Acte1.Naissance(orc - Plat(Orc.I.transform.forward) * 5, orc, false);      // all of them were outside: he stands in a corner
        Placer(place); if (Partie.En) { if (petit) { leve = 0; Ondes.Percer(place, .20f, .05f); } Enchanter(petit ? lance : !Tous.Exists(e => e.Mage && e.Ech > .6f) && leves % 2 == 0); return; } Enchanter(leves % 4 == 2 && Tous.FindAll(e => e.Mage).Count <= Tous.Count / 8);
    }
    /// For the test bench: a common one of that height, in metres.
    public void Placer(Vector3 p, float metres) { Ech = metres / HAUT; Elite = false; Placer(p); }
    public void Placer(Vector3 p)
    {
        Oublier(); fente = -1; while (morceaux.Count > 0) Retirer(morceaux[0]); transform.SetPositionAndRotation(p, Quaternion.LookRotation(Plat(Orc.I.transform.position - p))); ici = transform.position; transform.localScale = Vector3.one * Ech; lueur.range = lueurPortee * Ech; vie = .27f * H * H * H * (Elite ? 2 : 1); leve = jet = 1; pousse = saut = Vector3.zero; chasse = false; guette = Random.Range(1f, 4f); passe = 0; if (nPlaies > 0) bloc.SetFloat(PLAIE_N, nPlaies = 0); bloc.SetFloat(LUNE, Elite ? 1 : 0); if (Elite) Anneau.Ceindre(this); Montrer(true); mage = false; rage = muet = tu = feu = ardent = ton = vent = plie = tire = haut = incline = vIncline = 0; tSort = -1; tSursaut = -9; tAttaque = -1; pause = pMarche = pAttaque = presence = 0; pas = Random.value; tRepos = Random.value * 2; Poser();
    }
    /// Draws a living body, then its pieces, in a tiny picture: the graphics card builds its programs now, not in the middle of the first fight.
    public static void Preparer(Camera cam) { Preparer(cam, Tous[0]); var x = Arene.I.UnRodeur; if (!x) return; x.gameObject.SetActive(true); Preparer(cam, x); x.gameObject.SetActive(false); }
    static void Preparer(Camera cam, Ecorce e)
    {
        float r = e.retour; e.Placer(Orc.I.transform.position + Orc.I.transform.forward * 3); Animer(); e.peau.forceMatrixRecalculationPerRender = true; cam.Render(); e.peau.forceMatrixRecalculationPerRender = false; var m = e.Cuire();      // a skin that has not lived through a frame yet is not drawn at all otherwise
        Decoupe.Chauffer(m, ENSEMBLE); Destroy(m); e.acheve = true; e.Trancher(1, e.buste.position, Vector3.up, Quaternion.identity); e.acheve = false; cam.Render(); foreach (var x in e.morceaux) x.r.sharedMaterials = e.matieres; cam.Render(); foreach (var x in e.morceaux) x.r.sharedMaterials = new[] { e.Eclate }; cam.Render(); while (e.morceaux.Count > 0) e.Retirer(e.morceaux[0]); e.retour = r;
    }
    float guet, detour, lueurPortee; Vector3 repere;
    void Vivre(float dt)
    {
        Vector3 avant = transform.position, d = Plat(Orc.I.transform.position - avant); float dist = d.magnitude, allure = 0; presence = Mathf.MoveTowards(presence, 1, dt); tRepos += dt; bool enrage = Provoque; ton = Mathf.MoveTowards(ton, enrage ? 1 : 0, dt / .22f);
        if (fige) { Vitesse = Vector3.zero; Poser(); return; } if (Elite) { if (!eveille) { eveille = dist < 7; if (dist < 14) Tourner(d, 40 * dt); Vitesse = Vector3.zero; Poser(); return; } if (dist > PERDU) { Placer(poste); eveille = false; return; } } else if (jet >= 1 && dist > (rodeur ? PERDU : PERDU * Mathf.Lerp(.6f, 1, Ech)) || Partie.En && !rodeur && jet >= 1 && Ech < .6f && dist > 8.5f && Vector3.Dot(avant - Arene.I.cam.transform.position, Arene.I.cam.transform.forward) < 0) { Naitre(); return; }      // he runs away from the small ones: those he no longer sees come up again ahead of him
        if (jet < 1) { Jaillir(dt); return; }
        if (leve < 1) { leve = Mathf.Min(1, leve + dt / .8f); animator.transform.localPosition = Vector3.up * (-HAUT * Mathf.Pow(1 - leve, 2)); Vitesse = Vector3.zero; Poser(); return; } float vif = Vif;      // it comes up out of the black water
        if (rodeur) allure = Roder(dt, d, dist, enrage);
        else if (tAttaque >= 0)
        {
            float t0 = tAttaque; tAttaque += dt * vif; if (tAttaque < ARME) Tourner(d, 120 * dt); if (t0 < .84f && tAttaque >= .84f) souffle.Play();
            if (!griffe && tAttaque >= IMPACT) { griffe = true; if (dist < TOUCHE * Ech && Vector3.Angle(transform.forward, d) < 55) Orc.I.Encaisser(d / Mathf.Max(dist, .01f), this); if (!vivant) return; }
            if (tAttaque >= attaque.length) { tAttaque = -1; pause = Random.Range(.3f, 1.2f); }
        }
        else if (mage && !enrage && !Muet && !Tu && (tSort >= 0 || dist < VISEE * Mathf.Lerp(.55f, 1, Ech))) Incanter(dt, d);
        else
        {
            if (!(detour > 0 && Acte1.Contourner(avant, out var par))) par = Acte1.Vers(avant, Orc.I.transform.position); Vector3 va = Plat(par - avant), cap = va.normalized;                      // straight to the orc, or along the road when it bends; but apart from the others and around the rocks
            foreach (var e in Tous) { if (!e.vivant) continue; float ex = avant.x - e.ici.x, ez = avant.z - e.ici.z; if (ex * ex + ez * ez > 3.62f || e == this) continue; var x = new Vector3(ex, 0, ez); float k = (Ech + e.Ech) / 2, l = x.magnitude / k; if (l < 1.9f) cap += x / Mathf.Max(l * k, .05f) * (1.9f - l) * 1.3f; }
            foreach (var r in Arene.I.Rochers) { var x = new Vector3(avant.x - r.x, 0, avant.z - r.y); float l = x.magnitude, bord = (l - r.z) / Ech; if (bord < .9f && Vector3.Dot(x, va) < 0) { x /= l; var c = Vector3.Cross(Vector3.up, x); cap += (c * (Vector3.Dot(c, va) < 0 ? -1 : 1) + x * .6f) * (1 - Mathf.Clamp01(bord / .9f)) * 1.6f; } }
            // it walks and gets nowhere, caught between two obstacles or behind a long one: for a while it takes the way round. If there is none, it goes back to the mist
            detour -= dt; if (Acte1.I && (guet += dt) > 1) { if (pause <= 0 && dist >= PORTEE * Ech && (avant - repere).sqrMagnitude < .16f * Ech) { if (Acte1.Contourner(avant, out _)) detour = 6; else if (Acte1.I.Ouvert) { guet = 0; Naitre(); return; } } repere = avant; guet = 0; }
            bool attend = false, cache = false, petit = Ech < .6f; if (Partie.En && !Elite)      // a pack: six press on him, the others wait their turn in a ring; and nobody, small or big, stands between him and the camera
            {
                int devant = 0; if (petit) foreach (var e in Tous) if (e.vivant && e != this && Plat(Orc.I.transform.position - e.ici).sqrMagnitude < dist * dist) devant++; Vector3 x = -d / Mathf.Max(dist, .01f), c = Plat(Arene.I.cam.transform.position - Orc.I.transform.position).normalized; float vue = Vector3.Dot(x, c); attend = devant >= 6 && dist < PORTEE * Ech + 1.1f;
                if (vue > (petit ? .70f : .50f) && dist < (petit ? 3.4f : 4.2f)) { var co = Vector3.Cross(Vector3.up, c); cap = co * (Vector3.Dot(co, x) < 0 ? -1 : 1) + va.normalized * (dist > (petit ? 1.3f : 2.2f) ? .1f : -.6f); attend = false; cache = !petit; }
            }
            pause -= dt; bool pret = dist < PORTEE * Ech && !cache; if (pret) { Tourner(d, 150 * dt); if (pause <= 0 && Vector3.Angle(transform.forward, d) < 25 && Griffent < (enrage ? 6 : Partie.En ? 4 : 2)) { tAttaque = 0; griffe = false; } }
            else if (attend) Tourner(d, 110 * dt);
            else if (pause <= 0) { Tourner(cap, (enrage ? 300 : 110) * dt); allure = Mathf.Lerp(1.5f, 2f, Mathf.InverseLerp(3 * Ech, 7 * Ech, dist)) * (1 + .75f * ton) * (Ech < .6f ? 1.25f * vif : vif); }   // two claw at the same time at most, six when provoked
        }
        pMarche = Mathf.MoveTowards(pMarche, allure > 0 ? 1 : 0, dt / .3f); pAttaque = Mathf.MoveTowards(pAttaque, tAttaque >= 0 || tSort >= 0 ? 1 : 0, dt / .16f); if (allure == 0) allure = 1.5f;
        pas = Mathf.Repeat(pas + dt * allure * pMarche / marche.length, 1); Vector3 la = transform.position + transform.forward * (vMarche * Ech * allure * pMarche * (1 - pAttaque) * dt) + (pousse + saut) * dt, o = Orc.I.transform.position;
        foreach (var e in Tous) { if (!e.vivant) continue; float ex = la.x - e.ici.x, ez = la.z - e.ici.z; if (ex * ex + ez * ez > 1.33f || e == this) continue; var x = new Vector3(ex, 0, ez); float l = x.magnitude, r = 1.15f * (Ech + e.Ech) / 2; if (l < r && (dist > Plat(o - e.ici).magnitude || e.Ech > 1.5f * Ech)) la += x / Mathf.Max(l, .05f) * Mathf.Min(r - l, 2 * dt); } transform.position = la; pousse *= Mathf.Exp(-9 * dt);   // a crowd never walks through itself: the one further from the orc gives way
        plie = Mathf.MoveTowards(plie, vent, dt * 4); if (vent > 0) { Vector3 x = Plat(oeil - transform.position); float l = Mathf.Max(x.magnitude, .1f); x /= l; transform.position += (x * Mathf.Clamp((l - 2.2f * Orc.I.sorts.Ech) / dt, -5, 8.5f * vent) + new Vector3(x.z, 0, -x.x) * (5.5f * vent)) * dt; vent = 0; }
        if (traine) { transform.position = but; Tourner(d, 1200 * dt); } float pd = Mathf.Min(dt, .03f); vIncline += ((44 * tire - incline) * 320 - vIncline * 12) * pd; incline += vIncline * pd; animator.transform.SetLocalPositionAndRotation(Vector3.up * (haut / Ech), Quaternion.Euler(incline, 0, 0)); traine = false; tire = haut = 0;      // a spring: it leans, comes back too far, settles
        transform.position = Acte1.Retenir(Porte.Retenir(transform.position), .5f * Ech); ici = transform.position; Vitesse = dt > 0 ? (ici - avant) / dt : Vector3.zero; Poser();
    }
    static int Griffent { get { int n = 0; foreach (var e in Tous) if (e.Attaque && !e.rodeur) n++; return n; } }
    void Tourner(Vector3 vers, float max) { if (vers.sqrMagnitude > 1e-4f) transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(Plat(vers)), max); }
    void Poser()
    {
        if (calcul != null) return;
        float a = Mathf.SmoothStep(0, 1, pAttaque), m = Mathf.SmoothStep(0, 1, pMarche) * (1 - a); melange.SetInputWeight(0, 1 - a - m); melange.SetInputWeight(1, m); melange.SetInputWeight(2, a);
        clips[0].SetTime(tRepos % repos.length); clips[1].SetTime(pas * marche.length); clips[2].SetTime(tSort >= 0 ? .80f * Mathf.SmoothStep(0, 1, tSort / .8f) + .02f * Mathf.Sin(tSort * 17) * Mathf.Clamp01(tSort - .6f) : tAttaque >= 0 ? tAttaque : attaque.length); aPoser = enAttente = true;      // see Animer
        float c = tSort >= 0 ? 1 + 2 * tSort / Incantation : tAttaque >= 0 ? 1 + 1.6f * Mathf.SmoothStep(0, 1, tAttaque / .8f) * (1 - Mathf.InverseLerp(.9f, 1.15f, tAttaque)) : 1 + .35f * Mathf.Pow(Mathf.Max(0, Mathf.Sin((pas * 2 - .1f) * Mathf.PI * 2)), 3) * pMarche;   // the heart races while it winds up
        if (rodeur && tAttaque >= 0) c = 1 + 2.6f * Mathf.SmoothStep(0, 1, tAttaque / .3f) * (1 - Mathf.InverseLerp(BOND1, BOND1 + .3f, tAttaque));      // the only warning before it leaps
        c += .9f * ton; bloc.SetFloat(COEUR, c); bloc.SetFloat(RAGE, ton); bloc.SetFloat(VISE, vise); bloc.SetFloat(ARDENT, ardent); peau.SetPropertyBlock(bloc); vise = Mathf.MoveTowards(vise, 0, Time.deltaTime * 8); lueur.intensity = (Elite ? .06f : .17f) * c * c * presence * Ech * Ech; lueur.color = Color.Lerp(FROID, ROUGE, ton); bloc.SetVector(TEINTE, Vector4.Lerp(Vector4.one, new Vector4(9, .14f, .06f, 1), ton)); foreach (var y in yeux) y.SetPropertyBlock(bloc);
    }
    /// The eyes shine through the mist before anything else shows: two soft points turned to the camera, wider with distance, gone when the skull looks away.
    void LateUpdate()
    {
        if (!vivant) return; Saigner(); var cam = Arene.I.cam.transform; Vector3 ecart = cam.position - transform.position; bool dehors = ecart.y > 2.1f * Ech || Plat(ecart).sqrMagnitude > .8f * Ech * Ech; if (peau.enabled != dehors) { peau.enabled = lueur.enabled = dehors; foreach (var y in yeux) y.enabled = dehors; }      // not drawn while the camera is inside it
        foreach (var y in yeux)
        {
            var t = y.transform; Vector3 v = cam.position - t.parent.position; float d = v.magnitude; v /= d; float vu = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-.15f, .45f, Vector3.Dot(transform.forward, v))) * presence;
            t.SetPositionAndRotation(t.parent.position + v * (.13f * Ech), cam.rotation); t.localScale = Vector3.one * ((.08f + .011f * d) * vu * (1 + .7f * ton));
        }
    }
    // ------------------------------------------------------------------ mist
    static readonly int CORPS = Shader.PropertyToID("_Horde"), LUEUR = Shader.PropertyToID("_HordeLueur"), NOMBRE = Shader.PropertyToID("_HordeN"), CASES = Shader.PropertyToID("_HordeCases"), COIN = Shader.PropertyToID("_HordeCoin"), VUE = Shader.PropertyToID("_HordeVue"); public const int MAX = 100; static readonly Vector4[] mCorps = new Vector4[MAX], mLueur = new Vector4[MAX]; static readonly float[] mTaille = new float[MAX]; static readonly int TAILLE = Shader.PropertyToID("_HordeTaille");
    const int COTE = 31; const float CASE = 1.25f, AUTOUR = 2.6f, PIED = 2; static readonly Vector4[] cases = new Vector4[COTE * COTE]; static readonly int[] pleins = new int[COTE * COTE];   // grid around the orc: each cell names the husks that can touch its mist, twelve at most, three to a number
    /// Tells the mist where the bodies are, where they come from and how bright their eyes are. The living come first; MAX at most: see Brume.shader and Sol.shader.
    public static void Brumer()
    {
        using var _ = BRUMER.Auto(); int i = 0; foreach (var e in Tous)
        {
            if (!e.vivant) continue;
            Vector3 p = e.buste.position, l = e.tete.position + e.transform.forward * (.28f * e.Ech), s = e.Vitesse * -.95f; mCorps[i] = new(p.x, p.z, s.x, s.z); mLueur[i++] = new(l.x, l.y, l.z, e.lueur.intensity * (e.ton > .5f ? -.20f : .20f)); mTaille[i - 1] = e.Ech;   // below zero: red
        }
        Shader.SetGlobalVectorArray(CORPS, mCorps); Shader.SetGlobalVectorArray(LUEUR, mLueur); Shader.SetGlobalFloatArray(TAILLE, mTaille); Shader.SetGlobalInteger(NOMBRE, i);
        Vector3 ou = Orc.I.transform.position; Shader.SetGlobalVector(VUE, new Vector4(Mathf.Round(ou.x * 2) / 2 - 32, Mathf.Round(ou.z * 2) / 2 - 32, 1 / 64f, 0));      // table of their far light, 64 m wide: moves by whole cells of 50 cm, or the mist would shimmer when he walks
        System.Array.Clear(cases, 0, cases.Length); System.Array.Clear(pleins, 0, pleins.Length); Vector3 o = Orc.I.transform.position; var coin = new Vector2(o.x, o.z) - Vector2.one * (COTE * CASE / 2);
        for (int tour = 0; tour < 2; tour++) for (int k = 0; k < i; k++)                              // first the bodies next to a cell: in a tight crowd it is full before the end, and the shade they lay on the floor is read there too
        {
            Vector2 a = new Vector2(mCorps[k].x, mCorps[k].y) - coin, w = new(mCorps[k].z, mCorps[k].w); if (tour == 0) w = Vector2.zero; float pied = .9f + (PIED - .9f) * mTaille[k], bord = tour == 0 ? pied : .9f + (AUTOUR - .9f) * mTaille[k]; Vector2 lo = (Vector2.Min(a, a + w) - Vector2.one * bord) / CASE, hi = (Vector2.Max(a, a + w) + Vector2.one * bord) / CASE; float w2 = Mathf.Max(w.sqrMagnitude, 1e-4f);
            for (int y = Mathf.Max(0, (int)lo.y); y <= Mathf.Min(COTE - 1, (int)hi.y); y++) for (int x = Mathf.Max(0, (int)lo.x); x <= Mathf.Min(COTE - 1, (int)hi.x); x++)
            {
                Vector2 d = new Vector2(x + .5f, y + .5f) * CASE - a; int c = y * COTE + x, n = pleins[c]; if (n == 12 || d.sqrMagnitude <= pied * pied != (tour == 0) || tour == 1 && (d - w * Mathf.Clamp01(Vector2.Dot(d, w) / w2)).sqrMagnitude > bord * bord) continue;
                cases[c][n / 3] += (k + 1) << 7 * (n % 3); pleins[c]++;
            }
        }
        Shader.SetGlobalVectorArray(CASES, cases); Shader.SetGlobalVector(COIN, new Vector4(coin.x, coin.y, 1 / CASE, 0));
    }

    // ------------------------------------------------------------------ death: pieces on the video time, 30 frames per second
    class Morceau { public Transform t; public MeshRenderer r; public Mesh m; public Vector3 centre, vit, axe, p0; public Quaternion r0 = Quaternion.identity; public float coupe = -1e9f, lib = 1e9f, tour, sol = .12f, feu0 = 1e9f, feu1 = 1e9f, touche = -1e9f, arrivee = -1, angArr; public bool debout = true, bras; public Vector3 axeBerce; public float[] berceT, berceA; public MaterialPropertyBlock b = new(); public bool pris; public float flash = 3.4f; public float an, h, ray, k, vh; public Quaternion rm; public bool feu, eclat; }
    readonly List<Morceau> morceaux = new(); float V;
    /// The materials of the pieces, without the cut: until its fire starts, a piece has nothing to lose, and the noise of the fire was worked out for each of its pixels three times per picture. 0.4 ms in a big fight, same picture.
    static readonly Dictionary<Material, Material[]> pleines = new();
    /// Never burns, or not yet: no cut in the shader, drawn with the solid things. See Ronger in Solide.shader.
    public static void Entier(Material m) { m.DisableKeyword("_DEVANT"); m.EnableKeyword("_ENTIER"); m.SetFloat("_ZTest", (float)UnityEngine.Rendering.CompareFunction.LessEqual); m.SetFloat("_ZWrite", 1); m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Geometry; }
    static readonly int BR = Shader.PropertyToID("_Brulure"), CH = Shader.PropertyToID("_Chaleur"), FL = Shader.PropertyToID("_Flash"), COEUR = Shader.PropertyToID("_Coeur"), CENDRE = Shader.PropertyToID("_Cendre"), LUNE = Shader.PropertyToID("_Lune");
    static readonly float[] FEU_T = { 0, 2, 6, 9 }, FEU_A = { 1, .8f, .1f, 0 };
    Morceau Creer(Mesh m, Vector3 p, Quaternion q)
    {
        var g = new GameObject("Morceau"); g.transform.SetParent(transform, false); g.transform.localPosition = p; g.transform.localRotation = q; g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); if (!pleines.TryGetValue(matieres[0], out var pl) || !pl[0]) pleines[matieres[0]] = pl = System.Array.ConvertAll(matieres, x => { var y = new Material(x); Entier(y); return y; }); r.sharedMaterials = pl; r.renderingLayerMask |= ProfondeurHorde.COUCHE; r.meshLodSelectionBias = peau.meshLodSelectionBias; var x = new Morceau { t = g.transform, r = r, m = m, centre = m.bounds.center, p0 = p, r0 = q }; x.b.SetFloat(ARDENT, ardent); if (Elite) { x.b.SetFloat(LUNE, 1); x.b.SetFloat(CENDRE, 1); } morceaux.Add(x); return x;
    }
    void Retirer(Morceau m) { Destroy(m.m); Destroy(m.t.gameObject); morceaux.Remove(m); }
    /// The living body becomes one still piece, in the pose of this very frame.
    void Mourir()
    {
        if (Musique.I) Musique.I.Tuer(); if (Partie.En) Partie.I.Tuer(this);
        var m = cuite ? cuite : Cuire(); cuite = null; var t = peau.transform; Creer(m, transform.InverseTransformPoint(t.position), Quaternion.Inverse(transform.rotation) * t.rotation); Cacher(); tAttaque = -1; retour = rodeur ? Random.Range(4f, 9f) : Random.Range(1f, 2.5f);
    }
    static readonly Unity.Profiling.ProfilerMarker CUIRE = new("Ecorce.Cuire"), ANIMER = new("Ecorce.Animer"), BRUMER = new("Ecorce.Brumer"), ATTENDRE = new("Ecorce.Attendre");
    /// Level of detail its pieces are cut in: the more husks, the coarser, and never coarser than what was on the screen a moment before. See Arene.Peupler.
    int Detail => Mathf.Max(0, Mathf.FloorToInt(peau.meshLodSelectionBias + (Ech < .6f ? 1 : 0)));
    Mesh Cuire() { using var _ = CUIRE.Auto(); if (aPoser) Animer(); var m = new Mesh(); peau.BakeMesh(m, true); m.subMeshCount = 2; return m; }
    /// Arms severed above the elbow by this plane.
    bool[] Bras(int coup, Vector3 point, Vector3 normale) { if (aPoser) Animer(); return new[] { false, coup < 2 && Vector3.Dot(epaules[0].position - point, normale) > 0, coup < 2 && Vector3.Dot(epaules[1].position - point, normale) > 0 }; }
    /// It dies in a few pictures: its cut is worked out meanwhile on another thread, in the pose of now, which it keeps.
    void Anticiper(int coup, Vector3 point, Vector3 normale)
    {
        if (!vivant || calcul != null) return; var t = peau.transform; var inv = Quaternion.Inverse(t.rotation); Vector3 p = inv * (point - t.position) / Ech, n = inv * normale; var bras = Bras(coup, point, normale); cuite = Cuire(); Noter(); var c = avance = Decoupe.Prendre(); c.Lire(cuite, Detail); calcul = System.Threading.Tasks.Task.Run(() => c.Calculer(p, n, membre, bras));
    }
    /// Its cut is worked out, or was never asked for.
    public bool Pret => calcul == null || calcul.IsCompleted;
    Decoupe.Coupe avance; Mesh cuite; System.Threading.Tasks.Task calcul;
    Mesh[] Finir() { using (ATTENDRE.Auto()) calcul.Wait(); calcul = null; return avance.Faire(); }
    void Oublier() { mort = null; file.Remove(this); if (calcul == null) return; calcul.Wait(); calcul = null; Destroy(cuite); cuite = null; }
    // ---- several deaths in the same frame
    System.Action mort; bool acheve; int mCoup; Vector3 mPoint, mNormale; static readonly List<Ecorce> file = new(); static readonly System.Diagnostics.Stopwatch montre = new(); const double PAR_IMAGE = 3; const int ENSEMBLE = 6; static readonly Unity.Profiling.ProfilerMarker ACHEVER = new("Ecorce.Achever");
    /// A death takes 2 ms of the main thread and its cut 6 more: six at once made a hole of 40 ms in the fight. So a husk that is hit stands still in the pose of the blow, its cut is worked out on another core and it falls apart a frame or two later. a: the death itself, called again by Achever. coup: -1, blown away whole, nothing to cut. True: it waits.
    bool Retarder(System.Action a, int coup = -1, Vector3 point = default, Vector3 normale = default)
    {
        if (!vivant || acheve) return false; if (mort != null) return true; mort = a; mCoup = coup; mPoint = point; mNormale = normale; if (calcul == null) { if (aPoser) Animer(); Noter(); } file.Add(this); return true;
    }
    /// Once per frame, first hit first served: as many as fit in PAR_IMAGE ms, one step at least. ENSEMBLE: cuts worked out at the same time, for which Decoupe has lists ready.
    public static void Achever()
    {
        if (file.Count == 0) return; using var _ = ACHEVER.Auto(); montre.Restart(); int faits = 0, cours = 0; foreach (var e in file) if (e.calcul != null) cours++;
        for (int i = 0; i < file.Count; i++)
        {
            if (faits > 0 && montre.Elapsed.TotalMilliseconds > PAR_IMAGE) return; var e = file[i]; if (e.mCoup >= 0 && e.calcul == null) { if (cours >= ENSEMBLE) continue; cours++; e.Anticiper(e.mCoup, e.mPoint, e.mNormale); faits++; continue; }
            if (!e.Pret) continue; file.RemoveAt(i--); var a = e.mort; e.acheve = true; a(); e.acheve = false; e.mort = null; faits++;
        }
    }
    /// coup 0, 1 or 2. q turns the recorded frame of the hit onto the real one.
    public void Trancher(int coup, Vector3 point, Vector3 normale, Quaternion q, float force = 1)
    {
        if (Partie.En && coup != 2) point.y = Mathf.Clamp(point.y, transform.position.y + .22f * H, transform.position.y + .80f * H); if (Tient(force, coup == 3 ? q * Vector3.forward : transform.position - Orc.I.transform.position, point, normale)) return;      // small or tall, the plane goes through it
        if (!acheve && lie) { var ecart = Vector3.up * (point.y - Buste.y); if (Retenue(e => e.Trancher(coup, e.Buste + ecart, normale, q, force), e => e.Anticiper(coup, e.Buste + ecart, (normale + Random.insideUnitSphere * .22f).normalized))) return; }
        if (Retarder(() => Trancher(coup, point, normale, q), coup, point, normale)) return; bool entier = vivant; bool[] tranche = entier ? Bras(coup, point, normale) : null; if (entier) Mourir();
        foreach (var x in morceaux.FindAll(m => m.debout))
        {
            var L = calcul != null ? Finir() : Decoupe.Couper(x.m, x.t.InverseTransformPoint(point), x.t.InverseTransformDirection(normale), entier ? membre : null, tranche, Detail); Vector3 p = x.t.localPosition; Quaternion r = x.t.localRotation; Retirer(x);
            for (int k = 0; k < L.Length; k++)
            {
                if (!L[k]) continue; var m = Creer(L[k], p, r); m.coupe = m.touche = V; if (Orc.I.sorts.lien is { Suite: true }) m.flash = 1.1f; float s = k == 0 ? 1 : -1;
                if (k > 1) { Vector3 c = transform.right * (k == 2 ? 1 : -1); Voler(m, 1, c * -.7f + q * Vector3.forward * .5f + Vector3.up * .9f, Vector3.Cross(Vector3.up, c), 140, 12, 32, .10f); }   // an arm cut off above the elbow
                else if (coup == 2) { Vector3 c = Vector3.ProjectOnPlane(normale, Vector3.up).normalized * s; Voler(m, 1, c * 3.2f + q * Vector3.forward * 1.3f + Vector3.up * 3.3f, Vector3.Cross(Vector3.up, c), 330, 9, 30, .22f); }
                else if (coup == 4 && Orc.I.sorts.tornade.P > .12f) Emporter(m);                                             // cut by the whirlwind: once there is a wind, the pieces leave with it
                else if (coup == 4) Voler(m, 0, q * new Vector3(k == 0 ? 2.5f : 1.2f, k == 0 ? 3.4f : 1.4f, k == 0 ? 5.5f : 3), q * Vector3.right, k == 0 ? 560 : 260, 9, 28, .2f);
                else if (coup == 3) Voler(m, 0, q * new Vector3(0, k == 0 ? 3.6f : 1.8f, k == 0 ? 6.5f : 4), q * Vector3.right, k == 0 ? 640 : 420, 8, 24, .2f);   // mown by the surf: both halves are thrown aside, q looks at that side
                else if (k == 0 && coup == 0) Voler(m, 1, q * new Vector3(-1.1f, 3.6f, 1.5f), q * new Vector3(.3f, -.4f, 1), 420, 8, 26, .22f);
                else if (k == 0) Voler(m, 1, q * new Vector3(-4.2f, 2.9f, .9f), q * new Vector3(.2f, -.1f, 1), 760, 16, 32, .22f);
                else if (coup == 0) { m.axeBerce = q * new Vector3(1, 0, .35f); m.berceT = new float[] { 0, 2, 6, 10, 21 }; m.berceA = new[] { 0, .05f, .34f, .30f, .36f }; m.feu0 = V + 6; m.feu1 = V + 26; m.debout = false; }
                else { m.axeBerce = q * Vector3.forward; m.berceT = new float[] { 0, 3, 5, 8, 12, 16, 20 }; m.berceA = new[] { 0, -.03f, -.20f, .10f, -.05f, .02f, 0 }; m.feu0 = V + 45; m.feu1 = V + 62; }
            }
        }
    }
    /// Taken up whole by the tornado.
    public void Prendre(float force = 1) { if (Tient(force, transform.position - Orc.I.transform.position, Buste, Vector3.up) || !acheve && Retenue(e => e.Prendre(force)) || Retarder(() => Prendre())) return; if (vivant) Mourir(); foreach (var m in morceaux) if (m.debout) Emporter(m); }
    void Emporter(Morceau m)
    {
        var tor = Orc.I.sorts.tornade; m.debout = false; m.berceT = null; m.pris = true; m.centre = m.m.bounds.center; Vector3 c = m.t.TransformPoint(m.centre), x = c - tor.Axe(c.y); m.touche = V - 3; m.an = Mathf.Atan2(x.x, x.z) * Mathf.Rad2Deg; m.ray = new Vector2(x.x, x.z).magnitude; m.h = c.y; m.k = Random.Range(.62f, 1.12f); m.vh = Random.Range(2.6f, 6f) * Orc.I.sorts.Ech; m.rm = m.t.rotation; m.axe = Random.onUnitSphere; m.tour = Random.Range(160f, 420f); m.lib = V; m.feu0 = V; m.feu1 = V + 260;
    }
    /// Round and round, higher and higher, on fire; thrown out when the orc lets go.
    void Tourner(Morceau m, float dt)
    {
        var tor = Orc.I.sorts.tornade; float brule = 1.05f * Mathf.InverseLerp(m.feu0, m.feu1, V); m.h += m.vh * dt * Mathf.Clamp01(3 - 3.4f * m.h / tor.Haut) * Mathf.Clamp(tor.P * 1.6f, .3f, 1); m.ray = Mathf.Lerp(m.ray, tor.Rayon(m.h) * m.k, 1 - Mathf.Exp(-dt * 4)); m.an -= dt * (430 - 190 * Mathf.Clamp01(m.h / tor.Haut)); float a = m.an * Mathf.Deg2Rad; Vector3 d = new(Mathf.Sin(a), 0, Mathf.Cos(a)), p = tor.Axe(m.h) + d * m.ray;
        var r = Quaternion.AngleAxis(m.tour * (V - m.lib) / 30, m.axe) * m.rm; m.t.SetPositionAndRotation(p - r * Vector3.Scale(m.centre, m.t.lossyScale), r); if (Random.value < dt * 24) Orc.I.sorts.Souffler(p, new Vector3(-d.z, .1f, d.x) * (m.ray * (7.5f - 3.3f * Mathf.Clamp01(m.h / tor.Haut))), 1, false, .95f, .22f, .5f, .42f);       // they keep up with it: a body on fire, not candles behind it
        if (tor.Porte) return; m.pris = false; m.p0 = m.t.localPosition; m.r0 = m.t.localRotation; Voler(m, 0, d * Random.Range(4f, 10f) + new Vector3(-d.z, 0, d.x) * Random.Range(5f, 9f) + Vector3.up * Random.Range(1f, 5f), m.axe, m.tour * 1.4f, 0, 46, .22f); m.feu0 = V - 46 * brule / (1.05f - brule);
    }
    public void Souffler(Vector3 centre, float force = 1)
    {
        if (Tient(force, transform.position - centre, Buste, Vector3.up + Random.insideUnitSphere * .6f) || !acheve && Retenue(e => e.Souffler(centre, force)) || Retarder(() => Souffler(centre))) return; if (vivant) Mourir();
        foreach (var m in morceaux) if (m.debout) { Vector3 d = Plat(transform.position - centre); d = d.sqrMagnitude < .01f ? Vector3.forward : d.normalized; m.p0 = m.t.localPosition; m.r0 = m.t.localRotation; m.touche = V; Voler(m, 0, d * Random.Range(6f, 9.5f) + Vector3.up * Random.Range(5f, 7.5f), Vector3.Cross(Vector3.up, d) + Random.insideUnitSphere * .5f, Random.Range(420, 700), 12, 40, .28f); }
    }
    int fente = -1; Vector3 fPoint, fSens;
    /// Burst by the moon beam: the body flies to pieces along the beam, and what is left burns silver. sens: where the beam goes. One cut per frame, or the game would stumble.
    public void Eclater(Vector3 point, Vector3 sens) { fPoint = point; fSens = sens; fente = 0; Fendre(); }
    void Fendre()
    {
        bool entier = vivant; if (entier) Mourir(); Vector3 cote = Vector3.Cross(Vector3.up, fSens); int i = fente++;        // across the chest with both arms off, then twice lengthwise
        Vector3 n = i == 0 ? (Vector3.up + cote * Random.Range(-.4f, .4f) + fSens * .3f).normalized : (cote * (i == 1 ? 1 : .55f) + Vector3.up * Random.Range(-.45f, .45f) + fSens * Random.Range(-.6f, .6f)).normalized, ou = fPoint + (i == 2 ? (cote * .16f + Vector3.up * .5f) * Ech : Vector3.zero);
        foreach (var x in morceaux.FindAll(m => m.debout && !m.bras)) { Vector3 p = x.t.localPosition; Quaternion r = x.t.localRotation; var L = Decoupe.Couper(x.m, x.t.InverseTransformPoint(ou), x.t.InverseTransformDirection(n), entier ? membre : null, entier ? new[] { false, true, true } : null, Detail); Retirer(x); for (int k = 0; k < L.Length; k++) if (L[k]) { var m = Creer(L[k], p, r); m.coupe = m.touche = V; m.bras = k > 1; m.b.SetFloat(CENDRE, 1); } }
        if (fente < 3) return; fente = -1; foreach (var m in morceaux) if (m.debout)
        {
            Vector3 c = transform.TransformPoint(m.p0 + m.r0 * m.m.bounds.center) - fPoint, d = (c - fSens * Vector3.Dot(c, fSens)).normalized; float f0 = Random.Range(5, 12); Voler(m, 0, fSens * Random.Range(3.5f, 8f) + d * Random.Range(1.6f, 4.2f) + Vector3.up * Random.Range(1.4f, 4.4f), Random.onUnitSphere, Random.Range(260, 760), f0, f0 + Random.Range(16, 26), .16f);
        }
    }
    void Voler(Morceau m, float delai, Vector3 vit, Vector3 axe, float tour, float f0, float f1, float sol) { m.debout = false; m.berceT = null; m.lib = V + delai; m.vit = vit; m.axe = axe; m.tour = tour; m.sol = sol; m.feu0 = V + f0; m.feu1 = V + f1; m.centre = m.m.bounds.center; }
    static float Courbe(float[] t, float[] a, float x) { if (x <= t[0]) return a[0]; for (int i = 1; i < t.Length; i++) if (x < t[i]) return Mathf.Lerp(a[i - 1], a[i], Mathf.InverseLerp(t[i - 1], t[i], x)); return a[^1]; }

    void Update()
    {
        V += Time.deltaTime * 30; if (mort != null) return; if (vivant) { Consumer(Time.deltaTime); if (vivant) Vivre(Time.deltaTime); return; } if (fente > 0) Fendre();
        if (morceaux.Count == 0) { if (!fige && !Partie.Fini && !Acte1.Calme && (retour -= Time.deltaTime) <= 0 && (!Partie.En || Partie.I.Place(this))) Naitre(); return; }
        for (int i = morceaux.Count - 1; i >= 0; i--)
        {
            var m = morceaux[i]; if (V > m.feu1) { Retirer(m); continue; }
            if (m.pris) Tourner(m, Time.deltaTime);
            else if (V >= m.lib)
            {
                // ballistic flight about the centre of the piece, settles on the floor
                float t = (V - m.lib) / 30 / Mathf.Sqrt(Ech), f = (1 - Mathf.Exp(-1.2f * t)) / 1.2f, ang = m.tour * t; Vector3 c0 = m.p0 + m.r0 * m.centre, d = new Vector3(m.vit.x * f, m.vit.y * t - 4.905f * t * t, m.vit.z * f);
                if (c0.y + d.y < m.sol && t > .05f && (m.arrivee >= 0 || !Acte1.Vide(transform.position + (transform.rotation * c0 + d) * Ech))) { if (m.arrivee < 0) { m.arrivee = V; m.angArr = ang; } float a = V - m.arrivee; d.y = m.sol - c0.y + .10f * Mathf.Abs(Mathf.Sin(a * .55f)) * Mathf.Exp(-a * .25f); ang = m.angArr + (ang - m.angArr) * Mathf.Exp(-a * .3f) * .3f; }
                var r = Quaternion.AngleAxis(ang, transform.InverseTransformDirection(m.axe)) * m.r0; m.t.localRotation = r; m.t.localPosition = c0 + transform.InverseTransformDirection(d) - r * m.centre;
            }
            else if (m.berceT != null) { var b = Quaternion.AngleAxis(Courbe(m.berceT, m.berceA, V - m.coupe) * Mathf.Rad2Deg, transform.InverseTransformDirection(m.axeBerce)); m.t.localRotation = b * m.r0; m.t.localPosition = b * m.p0; }
            if (!m.feu && V > m.feu0) { m.feu = true; m.r.sharedMaterials = matieres; } m.b.SetFloat(BR, 1.05f * Mathf.InverseLerp(m.feu0, m.feu1, V)); m.b.SetFloat(CH, Mathf.Lerp(1, .1f, (V - m.coupe - 3) / 11)); m.b.SetFloat(FL, Courbe(FEU_T, FEU_A, V - m.touche) * m.flash); m.b.SetFloat(COEUR, 1 - Mathf.InverseLerp(0, 14, V - m.touche)); if (m.eclat) m.b.SetFloat(ECLAT, (V - m.touche) / 30); m.r.SetPropertyBlock(m.b);
        }
    }
}
