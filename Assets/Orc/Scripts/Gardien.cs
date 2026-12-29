using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

/// The chained guardian, the boss of act 1, on the forecourt of the gate: ten metres and a half of dried giant, a cage on his head, a block of the gate at the end of each chain. To be tried, key P. He walks, brings a block down, stamps, and between two of these blows he casts one of his five spells, see GardienSorts.cs; who stays behind him makes him turn about, or sit down. The player lives at his feet: every move has to hurt there too, and leave a way out. The less life he has left, the faster he goes and the more he casts. See Partie.Affronter.
/// Model, clips and all the numbers: blender/monstres_acte1/gardien, and the table at the end of commun/LISEZMOI.md. His clips stay on the spot, chains and blocks included; walking moves this object at the speed of the feet.
/// The blade has to meet him: his limbs are solid, see Rencontrer. It drags in him, the limb gives way, the gash stays. Spells find him as they find a heart, see Prise. A blow aims at where the orc is when he stops turning, never after: who leaves the shadow is safe. No sound of his own yet.
[DefaultExecutionOrder(40)] public partial class Gardien : MonoBehaviour
{
    public static Gardien I; public enum G { Repos, Marche, Attaque, Pietinement, Fleau, Mort, Moulinet, Herse, Cage, Chute, Volte, Assise } const int NB = 12;
    public Animator animator; public SkinnedMeshRenderer peau; public Light lueur; public MeshRenderer[] yeux; public AnimationClip[] gestes; public Effet cratere, fente, souffle; public MeshRenderer ombre;
    public const float HAUT = 10.54f; const float PAS = 1.5f, EVEIL = 24, TOUR = 56, VISE = 62, VIE = .44f * HAUT * HAUT * HAUT;      // metres; metres a second in Marche; how near he wakes; degrees a second while he walks, while he aims; the husks have .27 for the same rule

    /// Something that lands on the floor. signe: when its shadow shows, negative for none; t: when it lands; ou, or os, whose place is read in the clip: where, in his frame; r: how wide, allonge: how many times longer than wide; force: the part of a life it takes, nothing at 0, a warning; trou: where the floor breaks, if not in the middle; poids: how much it breaks, no hole under 1, only dust at 0: the wind of the blocks that sweep. eclat: light bursts out of the floor. anneau: in the middle of the ring of bars.
    class Choc { public float signe = -1, t, r, force, poids = 1, allonge = 1; public Vector3 ou; public Vector3? trou; public string os; public bool anneau, eclat; }
    static readonly Dictionary<G, Choc[]> CHOCS = new()
    {
        [G.Attaque] = new Choc[] { new() { signe = .55f, t = 2.25f, r = 2.75f, force = .28f, ou = new(1.1f, 0, 6.85f) } },
        [G.Pietinement] = new Choc[] { new() { signe = .10f, t = 1.34f, r = 2.9f, force = .20f, ou = new(-.7f, 0, 1.3f), trou = new(-1.48f, 0, 2.45f) } },
        // the foot he plants before the throw, then both when he tears the block out
        [G.Fleau] = new Choc[] { new() { signe = 1.7f, t = TAPE, r = 2.5f, force = .16f, ou = new(-1.6f, 0, 2.9f), poids = .4f }, new() { signe = 7.4f, t = 9.02f, r = 3.6f, force = .18f, ou = new(-.2f, 0, -.5f), poids = .5f }, new() { signe = 3.9f, t = 5.20f, r = 3.1f, force = .34f, ou = new(0, 0, 16.8f) } },
        // all the ground the blocks are about to sweep, while he holds, coiled; the foot he plants, which hurts nobody; then the other one each time it comes down
        [G.Moulinet] = new Choc[] { new() { signe = .10f, t = 3.4f, r = 7.8f, force = 0, ou = new(-1.48f, 0, 1.69f), poids = 0 }, new() { t = 1.24f, r = 2.4f, force = 0, ou = new(-1.48f, 0, 1.69f), poids = 0 }, new() { signe = 4.2f, t = 5.39f, r = 2.5f, force = .18f, ou = new(-3.71f, 0, 2.93f), poids = .5f }, new() { signe = 5.3f, t = 6.69f, r = 3.6f, force = .18f, ou = new(.75f, 0, .45f), poids = .5f }, new() { signe = 7.3f, t = 8.53f, r = 2.6f, force = .18f, ou = new(-1.44f, 0, -.86f), poids = .5f }, new() { signe = 9.2f, t = 10.46f, r = 2.6f, force = .18f, ou = new(-1.88f, 0, -.83f), poids = .5f }, new() { t = 11.40f, r = 2.9f, force = .30f, os = "bloc_R" }, new() { t = 11.56f, r = 2.4f, force = .26f, os = "bloc_L" } },
        [G.Herse] = new Choc[] { new() { signe = .9f, t = 1.80f, r = 2.0f, force = .20f, os = "bloc_R" }, new() { signe = .9f, t = 1.86f, r = 1.9f, force = .20f, os = "bloc_L", poids = .8f }, new() { signe = 5, t = 8, r = 3.3f, force = .30f, anneau = true, poids = .9f } },
        // the light bursts at his feet when the mask opens; his hands, when he bends down to look behind him
        [G.Cage] = new Choc[] { new() { signe = 3.4f, t = 5.34f, r = 3.5f, force = .20f, ou = new(0, 0, 1.1f), poids = .5f, eclat = true }, new() { signe = 8.5f, t = 9.33f, r = 1.7f, force = .16f, ou = new(-2.9f, 0, 4.9f), poids = .4f }, new() { signe = 8.5f, t = 9.33f, r = 1.7f, force = .16f, ou = new(2.9f, 0, 4.9f), poids = .4f }, new() { signe = 1.2f, t = 2.0f, r = 2.2f, force = .24f, os = "bloc_R" }, new() { signe = 1.3f, t = 2.12f, r = 2.2f, force = .24f, os = "bloc_L" } },
        // three heavy steps before he falls, and the blast behind him: the way out is between his legs
        [G.Chute] = new Choc[] { new() { signe = .2f, t = 1.15f, r = 2.5f, force = .16f, ou = new(-1.93f, 0, 1.19f), poids = .4f }, new() { signe = 2.2f, t = 3.34f, r = 2.4f, force = .16f, ou = new(1.73f, 0, -.66f), poids = .5f }, new() { signe = 3.0f, t = 4.02f, r = 2.4f, force = .16f, ou = new(1.93f, 0, .89f), poids = .5f }, new() { signe = 4.4f, t = 6.02f, r = 3.6f, allonge = .85f, force = .20f, ou = new(0, 0, -4.6f), poids = .3f }, new() { signe = 3.2f, t = 6.02f, r = 2.6f, allonge = 2, force = .42f, ou = new(0, 0, 7.4f), poids = .7f }, new() { signe = 4.2f, t = 6.19f, r = 2.5f, force = .30f, os = "bloc_R" }, new() { signe = 4.2f, t = 6.21f, r = 2.5f, force = .30f, os = "bloc_L" } },
        // where he ends, his face to who was behind: first the ground his left block sweeps, then his foot
        [G.Volte] = new Choc[] { new() { signe = .10f, t = 2, r = 3.4f, force = .22f, poids = 0, ou = new(-1.48f, 0, 6) }, new() { signe = .9f, t = 2.33f, r = 2.3f, force = .18f, ou = new(1.43f, 0, .09f), poids = .5f } },
        [G.Assise] = new Choc[] { new() { signe = .15f, t = 2, r = 3, allonge = 1.1f, force = .34f, ou = new(0, 0, -3.4f) }, new() { signe = 1.1f, t = 2.17f, r = 1.7f, force = .18f, ou = new(1.58f, 0, 2.6f), poids = .4f }, new() { signe = 1.1f, t = 2.2f, r = 1.7f, force = .18f, ou = new(-1.6f, 0, 3.2f), poids = .4f } },
    };
    /// Until when he turns to the orc, and which point of his frame he brings over him.
    internal static readonly Dictionary<G, (float fige, Vector3 vers)> VISEES = new() { [G.Attaque] = (1.2f, new(1.1f, 0, 6.85f)), [G.Pietinement] = (.55f, new(-.7f, 0, 1.3f)), [G.Fleau] = (2.9f, Vector3.forward), [G.Moulinet] = (.8f, Vector3.forward), [G.Herse] = (1.5f, Vector3.forward), [G.Cage] = (1.2f, Vector3.forward), [G.Chute] = (3.2f, Vector3.forward), [G.Volte] = (0, Vector3.forward), [G.Assise] = (.9f, Vector3.back) };
    /// When his blocks scrape the floor or fly low, and hurt on their way: from, to, both of them or the right one, the part of a life.
    static readonly Dictionary<G, (float de, float a, bool deux, float force)> BALAIS = new() { [G.Attaque] = (4.05f, 5.5f, false, .15f), [G.Fleau] = (9, 11.7f, false, .15f), [G.Moulinet] = (3.45f, 11.6f, true, .24f), [G.Herse] = (10.4f, 11.45f, true, .10f), [G.Chute] = (14.35f, 17.25f, true, .12f), [G.Volte] = (1.35f, 2.75f, true, .24f) };
    /// How fast each clip goes, up to which second: what falls keeps its true speed, waiting and getting up again do not.
    static readonly Dictionary<G, (float a, float vite)[]> RYTHME = new()
    {
        [G.Marche] = new (float, float)[] { (99, 1.4f) }, [G.Attaque] = new (float, float)[] { (1.2f, 1.3f), (2.3f, 1), (4.05f, 1.35f), (99, 1.75f) }, [G.Pietinement] = new (float, float)[] { (.5f, 1.1f), (1.4f, 1), (99, 1.7f) }, [G.Fleau] = new (float, float)[] { (3, 1.45f), (5.3f, 1), (7.8f, 1.25f), (11.7f, 1.35f), (99, 2) },
        [G.Moulinet] = new (float, float)[] { (3.4f, 1), (6, 1.1f), (8.5f, 1.35f), (14.2f, 1.1f), (99, 2) }, [G.Herse] = new (float, float)[] { (1.8f, 1.35f), (7.9f, 1), (99, 2) }, [G.Cage] = new (float, float)[] { (2.15f, 1.25f), (5.2f, 1.5f), (8.7f, 1.35f), (12.9f, 1), (15.4f, .6f), (16.7f, 1), (19.8f, 1.25f), (99, 2) }, [G.Chute] = new (float, float)[] { (3.2f, 1.4f), (6.3f, 1), (12.25f, 1.3f), (99, 2) },
        [G.Volte] = new (float, float)[] { (1.2f, 1.15f), (2.75f, 1), (99, 1.7f) }, [G.Assise] = new (float, float)[] { (1, 1.15f), (4.1f, 1), (99, 1.6f) },
    };
    /// His spells: from how near, from how far he casts each, and the seconds before the same one again.
    static readonly Dictionary<G, Vector3> SORTS = new() { [G.Moulinet] = new(0, 13, 14), [G.Herse] = new(0, 17, 14), [G.Cage] = new(0, 18, 14), [G.Chute] = new(0, 14, 14), [G.Fleau] = new(13.5f, 20, 12) };
    const float DOS = .4f, PRES = 7;                                                                               // seconds he bears someone at his back; nearer than this the bars close around him too
    const float TAPE = 3.02f, FENTE = 14, LONG = 1.55f, LARGE = 2.5f;                                             // the foot opens the crack of the flail; how fast it runs; how much longer and wider than the gash of the giant steel, whose map it borrows

    PlayableGraph graphe; AnimationMixerPlayable melange; AnimationClipPlayable[] clips; readonly float[] parts = new float[NB], temps = new float[NB], pret = new float[NB]; float fondu = .4f; public G Geste { get; private set; } public float T => temps[(int)Geste];
    Transform[] pieds, blocs, corps, maillons; readonly Vector3[] avant = new Vector3[2], vitesses = new Vector3[2]; Vector3[] avantMaillons; readonly bool[] leve = new bool[2]; Prise[] prises; MaterialPropertyBlock bloc; Effet ouverte; MeshRenderer[] ombres; readonly Dictionary<Choc, Vector3> reperes = new();
    float vie, coup, pause, dernier, cire, ecart, dos; int petits; bool eveille; G dernierSort, dernierDos, forcer; readonly HashSet<G> vus = new(); readonly HashSet<int> passes = new(); static readonly int COEUR = Shader.PropertyToID("_Coeur"), FORCE = Shader.PropertyToID("_Force"), CERCLE = Shader.PropertyToID("_Cercle");
    /// The shadows on the floor of what is about to land.
    public MeshRenderer[] Ombres => ombres;
    /// What is left of his life, from 1 to 0.
    public float Vie => Mathf.Max(0, vie / VIE); public bool Tombe => Geste == G.Mort;
    /// He is there, and alive.
    public static bool La => I && I.isActiveAndEnabled && !I.Tombe; public static bool Combat => La && I.eveille;
    /// How much faster he goes as his life runs out.
    float Ardeur => Tombe ? 1 : Vie > .75f ? 1 : Vie > .5f ? 1.10f : Vie > .25f ? 1.20f : 1.32f;
    /// What stops the feet around him: x, z, radius. Read by Acte1.Retenir.
    public static readonly List<Vector3> Appuis = new();
    /// May the far camera be used? Until he lies on the floor.
    public static bool Cadre => I && I.isActiveAndEnabled && !(I.Tombe && I.T > 8);

    // ------------------------------------------------------------------ there, or not
    /// Made and drawn once while the game loads: six large textures are no thing to read in the middle of a fight.
    public static void Preparer(Camera cam)
    {
        var m = Resources.Load<Gardien>("Acte1/Gardien"); if (!m) return; I = Instantiate(m); Effet.Preparer(m.cratere, 2, cam); Effet.Preparer(m.fente, 1, cam); Effet.Preparer(m.souffle, 3, cam); I.transform.position = cam.transform.position + cam.transform.forward * 20 + Vector3.down * 6; I.Montrer(cam); cam.Render(); Venir(false);
    }
    /// On the forecourt, whole, as if nobody had ever come; or gone.
    public static void Venir(bool la)
    {
        if (!I) return; I.gameObject.SetActive(false); Appuis.Clear(); if (Porte.I) Porte.I.Relever(); if (!la) return; var l = Acte1.TABLE[^1]; I.transform.SetPositionAndRotation(l.centre + l.sens * new Vector3(0, 0, -19), l.sens * Quaternion.Euler(0, 180, 0)); I.gameObject.SetActive(true);
    }
    void Awake()
    {
        bloc = new(); peau.renderingLayerMask |= ProfondeurHorde.Plein; var os = new Dictionary<string, Transform>(); foreach (var x in GetComponentsInChildren<Transform>()) os[x.name] = x; Transform[] Os(params string[] n) => System.Array.ConvertAll(n, x => os[x]);
        pieds = Os("patte_L", "patte_R"); blocs = Os("bloc_L", "bloc_R"); corps = Os("bassin", "dos2", "thorax", "tete"); var c = new List<Transform>(); foreach (var cote in new[] { "L", "R" }) for (int i = 0; os.TryGetValue($"long{i:00}_{cote}", out var x); i += 2) c.Add(x); maillons = c.ToArray(); avantMaillons = new Vector3[maillons.Length];
        prises = System.Array.ConvertAll(Os("tete", "main_R", "main_L", "patte_R", "patte_L", "thorax"), x => { var p = new GameObject("Prise " + x.name).AddComponent<Prise>(); p.os = x; p.transform.SetParent(transform); return p; }); ombres = new MeshRenderer[8 + averses.Length]; for (int i = 0; i < ombres.Length; i++) ombres[i] = i == 0 ? ombre : Instantiate(ombre, transform);
        void M(int prise, string a, Vector3 da, string b, Vector3 db, float r) => membres.Add(new() { prise = prise, a = os[a], da = da, b = os[b], db = db, r = r }); Vector3 V(float x, float y, float z) => new(x, y, z);
        for (int k = 0; k < 2; k++) { string s = k == 0 ? "_R" : "_L"; M(3 + k, "jambe" + s, V(0, .1f, 0), "jambe" + s, V(0, 2.75f, -.14f), .47f); M(3 + k, "patte" + s, V(0, 0, 0), "orteil2" + s, V(0, .75f, 0), .56f); M(3 + k, "cuisse" + s, V(0, .4f, 0), "cuisse" + s, V(0, 2.8f, 0), .66f); M(1 + k, "avant" + s, V(0, 0, 0), "main" + s, V(0, .7f, 0), .36f); }
        M(0, "tete", V(0, 0, .35f), "tete", V(0, .30f, .80f), .82f); M(5, "bassin", V(0, -.7f, .2f), "dos3", V(0, 0, 0), 1.05f); M(5, "dos3", V(0, 0, 0), "thorax", V(0, .9f, 0), 1.2f); foreach (var s in new[] { "_R", "_L" }) M(PIERRE, "bloc" + s, V(0, .95f, 0), "bloc" + s, V(0, 1.85f, 0), 1.30f); foreach (var x in maillons) M(FER, x.name, V(0, 0, 0), x.name, V(0, .3f, 0), .20f);
        Forger();
    }
    void OnEnable()
    {
        graphe = PlayableGraph.Create("Gardien"); graphe.SetTimeUpdateMode(DirectorUpdateMode.Manual); melange = AnimationMixerPlayable.Create(graphe, NB); clips = new AnimationClipPlayable[NB]; for (int i = 0; i < NB; i++) { clips[i] = AnimationClipPlayable.Create(graphe, gestes[i]); clips[i].SetApplyFootIK(false); graphe.Connect(clips[i], 0, melange, i); }
        AnimationPlayableOutput.Create(graphe, "Corps", animator).SetSourcePlayable(melange); graphe.Play(); Reperer(); System.Array.Clear(parts, 0, NB); System.Array.Clear(pret, 0, NB); parts[0] = 1; Geste = dernierSort = dernierDos = G.Repos; forcer = G.Herse; vus.Clear(); dos = 0; System.Array.Clear(averses, 0, averses.Length); temps[0] = 0; vie = VIE; coup = 0; pause = 1; ecart = 0; petits = 0; eveille = false; ouverte = null; foreach (var x in ombres) x.enabled = false; cire = 1; Guerir(); Ranger(); Poser(0); for (int i = 0; i < 2; i++) avant[i] = Bloc(i);
    }
    /// Reads in the clips where what has no fixed place will land.
    void Reperer()
    {
        if (reperes.Count > 0) return; foreach (var (g, l) in CHOCS) foreach (var c in l) if (c.os != null) { for (int i = 0; i < NB; i++) melange.SetInputWeight(i, i == (int)g ? 1 : 0); clips[(int)g].SetTime(c.t); graphe.Evaluate(); reperes[c] = Plat(transform.InverseTransformPoint(Bloc(c.os == "bloc_L" ? 0 : 1))); }
    }
    void OnDisable() { if (graphe.IsValid()) graphe.Destroy(); if (prises != null) foreach (var p in prises) Coeur.Tous.Remove(p); Geste = G.Repos; Ranger(); }
    void OnDestroy() { if (I == this) I = null; Appuis.Clear(); }

    // ------------------------------------------------------------------ what he does
    static Vector3 Plat(Vector3 v) { v.y = 0; return v; }
    /// The middle of a block, left then right.
    Vector3 Bloc(int i) => blocs[i].TransformPoint(0, 1.4f, 0);
    /// His place and a direction in the frame of the forecourt: the gate at 0, the way in towards -50, pillars at 9.2 on both sides.
    static Vector3 Place(Vector3 p) { var l = Acte1.TABLE[^1]; return Quaternion.Inverse(l.sens) * (p - l.centre); } static Vector3 Monde(Vector3 p) { var l = Acte1.TABLE[^1]; return l.centre + l.sens * p; }
    public void Jouer(G g, float f = .35f) { if (Geste == g) return; Geste = g; temps[(int)g] = 0; fondu = f; }
    float Allure(G g, float t) { if (RYTHME.TryGetValue(g, out var l)) foreach (var (a, v) in l) if (t < a) return v * (g == G.Cage && t is > 12 and < 16 ? 1 : Ardeur); return 1; }      // however angry he is, the way to his blocks takes as long
    /// Turns so that this point of his frame comes over the orc.
    float Tourner(Vector3 vers, Vector3 ou, float pas) { float a = Mathf.DeltaAngle(transform.eulerAngles.y, (Mathf.Atan2(vers.x, vers.z) - Mathf.Atan2(ou.x, ou.z)) * Mathf.Rad2Deg); transform.Rotate(0, Mathf.Clamp(a, -pas, pas), 0); return Mathf.Abs(a); }
    void Update()
    {
        float dt = Time.deltaTime; if (dt <= 0) return; var v = Plat(Orc.I.transform.position - transform.position); float d = v.magnitude, t0 = T; Poser(dt); float t = T; bool Passe(float x) => t0 < x && t >= x; for (int i = 0; i < 2; i++) vitesses[i] = (Bloc(i) - avant[i]) / dt;
        if (Geste == G.Mort) Tomber(Passe, t);
        else if (Geste <= G.Marche) Decider(dt, v, d);
        else
        {
            if (Geste == G.Volte) Pivoter(t); if (t < VISEES[Geste].fige) Tourner(v, VISEES[Geste].vers, VISE * Ardeur * dt); int k = 0; foreach (var c in CHOCS[Geste]) { Signer(ombres[k++], c, t); if (Passe(c.t)) Abattre(c); } if (BALAIS.TryGetValue(Geste, out var b) && t > b.de && t < b.a) Balayer(dt, b.deux, b.force);
            if (Geste == G.Fleau) Fendre(Passe, t); else if (Geste == G.Moulinet) Tournoyer(Passe, t); else if (Geste == G.Herse) Resserrer(Passe, t); else if (Geste == G.Cage) Eclairer(Passe, t); else if (Geste == G.Chute) Choir(Passe, t); else if (Geste == G.Assise) Repousser(t);
            if (t >= gestes[(int)Geste].length - .02f) Finir();
        }
        Renverser(); Marquer(dt); Rouler(dt); Pleuvoir(dt, Geste == G.Moulinet && t is > 6.9f and < 10.9f);
    }
    void Finir()
    {
        pause = Random.Range(.05f, .40f) / Ardeur; if (SORTS.TryGetValue(Geste, out var s)) { pret[(int)Geste] = Time.time + s.z / Ardeur; petits = 0; dernierSort = Geste; if (Geste != G.Fleau) vus.Add(Geste); } else petits++; if (Geste >= G.Volte) dernierDos = Geste; if (Geste == G.Pietinement) { ecart = .8f; pause = 0; } if (Geste == G.Volte) pause = 0; Ranger(); Jouer(G.Repos, .25f);
    }
    /// After a stamp he walks a few steps away, his back to who stays at his feet: time to strike them, and room for his blocks. Towards the far end of the forecourt when he has no way ahead.
    void Decider(float dt, Vector3 v, float d)
    {
        if (!eveille) { eveille = d < EVEIL; if (!eveille) return; } if (Partie.Fini) { Jouer(G.Repos, .6f); return; } var l = Acte1.TABLE[^1]; var p = Place(transform.position); if (d > 7) ecart = 0; float a = Mathf.Abs(Vector3.SignedAngle(transform.forward, v, Vector3.up)); dos = a > 100 && d < 7 ? dos + dt : 0;
        if (dos > DOS / Ardeur || pause <= dt && ecart <= dt && (a < 95 || d < 7)) { var g = Choisir(d, a, p, Quaternion.Inverse(l.sens) * v / Mathf.Max(d, .1f)); if (g > G.Marche) { if (g == forcer) forcer = G.Repos; dos = 0; Jouer(g); return; } }
        if ((ecart -= dt) > 0) { var u = Quaternion.Inverse(l.sens) * transform.forward; var but = p + u * 5; v = but.x is > -7 and < 7 && but.z is > -38 and < -7 ? transform.forward : l.sens * new Vector3(-p.x, 0, p.z > -22 ? -38 - p.z : -7 - p.z); Avancer(dt, v, l, p); return; }
        if ((pause -= dt) > 0 && a < 40 && d < 9.6f) Jouer(G.Repos); else Avancer(dt, v, l, p);
    }
    /// A spell after each plain blow, or as soon as the orc is out of their reach; none comes back before he has shown the others. To those behind him he answers there. p, u: his place and the way to the orc, in the frame of the forecourt.
    G Choisir(float d, float a, Vector3 p, Vector3 u)
    {
        if (forcer != G.Repos && Libre(forcer, p, u, d)) return forcer; var veut = G.Marche; int n = 0; if (vus.Count > 3) { vus.Clear(); vus.Add(dernierSort); }
        if (petits > 0 || d > 9.6f) foreach (var (s, q) in SORTS) if (s != dernierSort && !vus.Contains(s) && d > q.x && d < q.y && (d > 9.6f ? Time.time > pret[(int)s] : s != G.Fleau) && Libre(s, p, u, d) && Random.Range(0, ++n) == 0) veut = s;
        return veut != G.Marche ? veut : a > 100 && d < 7 ? dernierDos == G.Volte ? G.Assise : G.Volte : a > 70 && d > 2.4f ? veut : d < 4.6f ? G.Pietinement : d < 9.6f ? G.Attaque : G.Marche;
    }
    /// Is there room for it? Not through the gate; pillars are no obstacle, he breaks them.
    static bool Libre(G g, Vector3 p, Vector3 u, float d) => g switch { G.Moulinet => p.z is < -16.5f and > -40, G.Herse => d < PRES || d < 17 && Mathf.Abs(p.x + u.x * d) < 3.2f && p.z + u.z * d is < -5 and > -43, G.Cage => p.z + u.z * 10 < -4, G.Chute => p.z + u.z * 12 is < -2.5f and > -52, G.Fleau => p.z + u.z * 17 < -1, _ => true };
    void Avancer(float dt, Vector3 v, Acte1.Place l, Vector3 p)
    {
        Jouer(G.Marche, .4f); float w = parts[1]; { float a = Vector3.Angle(transform.forward, v); Tourner(v, Vector3.forward, TOUR * (a > 60 ? 1.7f : 1) * Ardeur * w * dt); } p += Quaternion.Inverse(l.sens) * transform.forward * (PAS * Allure(G.Marche, 0) * w * dt); p.x = Mathf.Clamp(p.x, -7, 7); p.z = Mathf.Clamp(p.z, -38, Place(Orc.I.transform.position).z > -7 ? -7 : -17); transform.position = Monde(p);
    }
    /// The orc is hurt if he stands there. allonge: how much longer than wide, along his own heading.
    void Frapper(Vector3 p, float r, float force, float allonge = 1) { var x = Plat(Orc.I.transform.position - p); float bord = .25f * Orc.I.Taille; var l = Quaternion.Inverse(transform.rotation) * x; l.x /= r + bord; l.z /= r * allonge + bord; if (Temoin != null) Dire(p, r, allonge); if (l.x * l.x + l.z * l.z < 1) Orc.I.Encaisser(x.sqrMagnitude > .01f ? x.normalized : transform.forward, null, false, force); }
    /// For the test bench: told of all that hurts, whoever stands there.
    public static System.Action<System.Func<Vector3, bool>> Temoin; void Dire(Vector3 p, float r, float allonge) { var q = Quaternion.Inverse(transform.rotation); float b = .25f * Orc.I.Taille; Temoin(x => { var l = q * Plat(x - p); l.x /= r + b; l.z /= r * allonge + b; return l.x * l.x + l.z * l.z < 1; }); }
    Vector3 Ou(Choc c) => c.anneau ? anneau : Geste == G.Volte ? pivot + depart * (Quaternion.AngleAxis(-180 * ampleur, Vector3.up) * (c.ou - AXE)) : transform.TransformPoint(c.os != null ? reperes[c] : c.ou);
    void Abattre(Choc c) { var p = Ou(c); if (c.eclat) { Effet.Lancer(Orc.I.donnees.sorts[5], 0, p, Quaternion.LookRotation(Vector3.up), 1.6f); Orc.I.sorts.Souffler(p, Vector3.up * 2, 26, true, 1.4f, .6f); } if (c.poids <= 0) Poudrer(p, c.r, 40, Vector3.zero); else Briser(transform.TransformPoint(c.trou ?? transform.InverseTransformPoint(p)), Mathf.Min(c.r, 3.1f), c.poids, c.poids >= 1); if (c.force > 0) Frapper(p, c.r, c.force, c.allonge); }
    /// The blocks and their chains sweep the floor.
    void Balayer(float dt, bool deux, float force)
    {
        for (int i = deux ? 0 : 1; i < 2; i++) { var p = Bloc(i); var u = Plat(vitesses[i]); if (u.magnitude < 3 || p.y > 3.2f) continue; Frapper(p, 1.5f, force); if (p.y < 2.1f && Random.value < dt * 45) { Poudrer(Plat(p), 1.2f, 2, u * .2f); Caillasser(Plat(p), .9f, 3, 5); } }
        for (int i = deux ? 0 : maillons.Length / 2; i < maillons.Length; i++) { var q = maillons[i].position; if (q.y < .3f + 1.2f * Orc.I.Taille && Plat(q - avantMaillons[i]).magnitude > 4 * dt) Frapper(q, .35f, force * .6f); }
    }

    // ------------------------------------------------------------------ the floor
    /// The shadow of what comes down, tighter as it nears.
    void Signer(MeshRenderer o, Choc c, float t)
    {
        float f = c.signe < 0 ? 0 : Mathf.SmoothStep(0, 1, Mathf.InverseLerp(c.signe, Mathf.Lerp(c.signe, c.t, .6f), t)); o.enabled = f > 0 && t < c.t; if (!o.enabled) return; o.transform.SetPositionAndRotation(Ou(c) + Vector3.up * .06f, transform.rotation * Quaternion.Euler(90, 0, 0)); float u = Mathf.InverseLerp(c.signe, c.t, t), l = c.r * 2 * (c.force > 0 ? Mathf.Lerp(1.45f, 1.12f, u) : 1.05f); o.transform.localScale = new(l, l * c.allonge, 1); bloc.Clear(); bloc.SetFloat(FORCE, c.force > 0 ? f : Mathf.Clamp01(u * 8)); if (c.force <= 0) bloc.SetFloat(CERCLE, u); o.SetPropertyBlock(bloc);
    }
    /// His foot opens the paving, and the crack runs towards where the block will land.
    void Fendre(System.Func<float, bool> Passe, float t)
    {
        Vector3 a = transform.TransformPoint(new(-1.75f, 0, 4.6f)), b = transform.TransformPoint(new(.2f, 0, 18)), s = (b - a).normalized; if (Passe(TAPE)) { ouverte = Effet.Lancer(fente, 0, a - s * (.9f * LONG), Quaternion.LookRotation(s), LONG); ouverte.transform.localScale = new(LARGE, LONG, LONG); Poudrer(transform.TransformPoint(new(-1.5f, 0, 2.9f)), 1.6f, 26, Vector3.zero); Arene.I.Secouer(26, 40); Orc.I.sons.FrapperSol(); }
        if (!ouverte || t > 5.2f) return; float l = Mathf.Min(FENTE * (t - TAPE), 13.4f); var k = ouverte.GetComponent<Crevasse>(); k.avance = l / LONG + .9f; k.profond = .8f; if (l < 13.4f) { var p = a + s * l; Poudrer(p, .5f, 1, Vector3.zero); Caillasser(p, .35f, 4, 4); }
    }
    /// The floor gives way: a real hole, slabs and stones that fly, a wall of dust. force: 1 for a block that falls from fifteen metres.
    void Briser(Vector3 p, float r, float force, bool trou = true)
    {
        p.y = 0; var d = Orc.I.donnees; var q = Quaternion.Euler(0, Random.Range(0, 360f), 0); if (trou) { float e = r / 1.05f; var c = Effet.Lancer(cratere, 0, p - q * Plat(d.impact) * e, q, e).GetComponent<Crevasse>(); c.avance = .16f; c.profond = .42f * force; }
        float f = r / 1.9f; Effet.Lancer(souffle, 55.8f, p - q * Plat(d.impact) * f, q, f);
        Poudrer(p, r, (int)(60 * force), Vector3.zero); Caillasser(p, r, (int)(110 * force), 9); Arene.I.Secouer(56, 74); Arene.I.Percuter(p + Vector3.up, .035f * force); Orc.I.sons.FrapperSol(); Ondes.Percer(p, r, .3f);
    }
    static ParticleSystem poudre, pierres; static ParticleSystem Copier(ParticleSystem m, string nom) { var p = Instantiate(m); p.name = nom; p.transform.SetParent(null); p.gameObject.SetActive(true); return p; }
    static readonly Color POUSSIERE = new(.46f, .50f, .58f, .30f);
    /// Low heavy dust that rolls outwards.
    static void Poudrer(Vector3 p, float r, int n, Vector3 v) { if (!poudre) poudre = Copier(Veuve.Poudre, "Poussiere du Gardien"); for (int i = 0; i < n; i++) { var u = Quaternion.Euler(0, Random.Range(0, 360f), 0) * Vector3.forward; Rayon.Jeter(poudre, p + u * (r * Random.Range(.3f, 1.1f)) + Vector3.up * Random.Range(.1f, .6f), v + u * (r * Random.Range(.6f, 2.6f)) + Vector3.up * Random.Range(.2f, 1.6f), Random.Range(1.1f, 2.4f), Random.Range(.7f, 1.6f) * Mathf.Sqrt(r), POUSSIERE); } }
    static void Caillasser(Vector3 p, float r, int n, float v) { if (!pierres) pierres = Copier(Veuve.Pierres, "Pierres du Gardien"); for (int i = 0; i < n; i++) { var u = Quaternion.Euler(0, Random.Range(0, 360f), 0) * Vector3.forward; float k = Random.value; Rayon.Jeter(pierres, p + u * (r * Random.value) + Vector3.up * .15f, u * (v * Random.Range(.1f, .7f)) + Vector3.up * (v * Random.Range(.35f, 1.15f)), Random.Range(1f, 2.4f), Mathf.Lerp(.05f, .34f, k * k * k), Color.white); } }

    // ------------------------------------------------------------------ the blade meets him
    /// A part of him that is solid: a segment between two bones, and how thick it is. prise: which hold it belongs to, or stone, or iron, that the blade rings on and does not hurt.
    public class Membre { public Transform a, b; public Vector3 da, db; public float r; public int prise; public Vector3 A => a.TransformPoint(da); public Vector3 B => b.TransformPoint(db); }
    readonly List<Membre> membres = new(); const int PIERRE = -1, FER = -2;
    /// Where and when a blade meets him: the place on his skin, outwards, the way the blade goes, along the blade.
    public struct Touche { public Membre membre; public float v; public Vector3 p, n, sens, lame; }
    /// The closest points of two segments.
    static float Proche(Vector3 a, Vector3 b, Vector3 c, Vector3 d, out Vector3 p, out Vector3 q)
    {
        Vector3 u = b - a, v = d - c, w = a - c; float uu = Vector3.Dot(u, u) + 1e-6f, vv = Vector3.Dot(v, v) + 1e-6f, uv = Vector3.Dot(u, v), uw = Vector3.Dot(u, w), vw = Vector3.Dot(v, w), k = uu * vv - uv * uv, s = k > 1e-6f ? Mathf.Clamp01((uv * vw - vv * uw) / k) : 0, t = Mathf.Clamp01((uv * s + vw) / vv); s = Mathf.Clamp01((uv * t - uw) / uu); p = a + u * s; q = c + v * t; return (p - q).magnitude;
    }
    /// The first moment of this blow when the blade enters his flesh; else, when it passes a hand's breadth away from it, for he is a wall and no one aims to the centimetre; else when it rings on a block or a chain. chemin: every fiftieth of a video frame from v0; portee: how much of the blade counts.
    public Touche Rencontrer(List<(Vector3 a, Vector3 b)> chemin, float v0, float portee)
    {
        Vector3 ici = Orc.I.transform.position; for (int essai = 0; essai < 3; essai++)
        {
            float marge = essai == 1 ? .55f : .08f; for (int i = 0; i < chemin.Count; i += 3)
            {
                var (a, b) = chemin[i]; b = a + (b - a) * portee; var t = default(Touche); float best = marge; foreach (var m in membres) { if (m.prise >= 0 != essai < 2) continue; Vector3 A = m.A; if ((A - ici).sqrMagnitude > 36) continue; float e = Proche(a, b, A, m.B, out var p, out var q) - m.r; if (e >= best) continue; best = e; t.membre = m; t.n = p - q; t.p = q; }
                if (t.membre == null) continue; int j = Mathf.Min(i + 3, chemin.Count - 1), h = Mathf.Max(j - 6, 0); t.v = v0 + i * .02f; t.lame = (b - a).normalized; t.sens = (chemin[j].b - chemin[h].b).normalized; var vers = Vector3.ProjectOnPlane(ici - t.p, Vector3.up).normalized; t.n = t.n.sqrMagnitude < .01f ? vers : (t.n.normalized + vers * .6f).normalized; t.p += t.n * t.membre.r; return t;
            }
        }
        return default;
    }
    /// The blade enters. How long it is held there, in seconds.
    public float Entailler(Touche t, int coup, int passe)
    {
        var o = Orc.I; if (coup < 2) o.Etinceler(t.p, t.sens); if (t.membre.prise >= 0) { Blesser(prises[t.membre.prise], coup == 2 ? 2 : 1, passe, t); return coup == 2 ? .11f : .09f; }
        o.sons.Toucher(); Arene.I.Percuter(t.p, .026f); Arene.I.Secouer(9, 16); Arene.I.Ralentir(.45f, .10f); if (t.membre.prise == PIERRE) { if (!pierres) Caillasser(t.p, .1f, 1, 1); for (int i = 0; i < 16; i++) Rayon.Jeter(pierres, t.p, (t.n + Random.onUnitSphere * .8f + Vector3.up * .5f) * Random.Range(1.5f, 4.5f), Random.Range(.6f, 1.4f), Random.Range(.03f, .11f), Color.white); Poudrer(t.p, .3f, 5, t.n); } return .05f;
    }
    /// The leap falls next to him: its blast counts as the blow, if the blade has not met him.
    public void Souffler(Vector3 p, float r, int passe) { foreach (var m in membres) if (m.prise >= 0 && Proche(p, p + Vector3.up * 1.5f, m.A, m.B, out _, out _) < r + m.r) { Blesser(prises[m.prise], 2, passe); return; } }
    /// A step towards the closest limb when it stands just out of reach in front of him: the speed that brings him there.
    public Vector3 Appeler(Orc o)
    {
        Vector3 ici = o.transform.position, mieux = Vector3.zero; float best = 2.3f * o.Taille + 1; foreach (var m in membres) { if (m.prise < 0) continue; float e = Proche(ici, ici + Vector3.up * (1.5f * o.Taille), m.A, m.B, out var p, out var q) - m.r; var v = Plat(q - p); if (e < best && Vector3.Dot(o.transform.forward, v.normalized) > .35f) { best = e; mieux = v.normalized * Mathf.Clamp(e - .85f * o.Taille, 0, 1.4f); } } return mieux * 7;
    }

    // ------------------------------------------------------------------ struck
    /// force, n: as in Coeur.Blesser. ou: where the blade entered; a spell takes the skin that is closest to the orc. Twice as much on the head.
    public void Blesser(Prise p, float force, int n, Touche? ou = null)
    {
        if (Tombe || (n == 0 ? Time.time < dernier + .3f : !passes.Add(n))) return; dernier = Time.time; eveille = true; coup = 1; bool tete = p == prises[0], lame = ou.HasValue; float avantCoup = Vie; vie -= force * Partie.Coup * (tete ? 2 : 1); var o = Orc.I; o.Reprendre(.004f * force); var t = ou ?? Peau(System.Array.IndexOf(prises, p));
        Effet.Lancer(o.donnees.demesure[5], 3, t.p, Quaternion.LookRotation(t.n), tete ? 1.2f : .95f); Partie.Eclats(t.p, t.n, lame ? 1.9f : 1.3f); o.sorts.Souffler(t.p, t.n * 1.6f, tete ? 18 : 10, true, .36f, .22f); Poudrer(t.p + Vector3.down * .3f, .35f, lame ? 7 : 3, t.n * 1.2f); Balafrer(t.membre, t.p - t.n * .12f, Vector3.Cross(t.lame, t.sens), (.7f + 1.5f * t.membre.r) * Mathf.Sqrt(Mathf.Clamp(force, .6f, 2.2f))); Ebranler(t, force);
        if (n != 0) { o.sons.Entamer(); Arene.I.Percuter(t.p, .042f); Arene.I.Secouer(26, 36); Arene.I.Ralentir(.26f, .15f); } else o.sons.Toucher();
        if (vie <= 0) { Mourir(); return; } for (int i = 1; i < 4; i++) if (avantCoup > i / 4f && Vie <= i / 4f) Ceder(i);
    }
    /// A quarter of his life is gone: his chest splits open, and he answers at once with a great spell he has not shown yet.
    void Ceder(int i)
    {
        var o = Orc.I; o.sons.Rompre(); Arene.I.Ralentir(.22f, .34f); Arene.I.Secouer(56, 74); vPenche += Plat(-transform.forward) * 90; foreach (var x in corps) { Partie.Eclats(x.position, transform.forward, 3); o.sorts.Souffler(x.position, transform.forward * 3, 22, true, .9f, .8f); } var m = membres.Find(x => x.prise == 5 && x.a == corps[2].parent); for (int k = 0; k < 2; k++) Balafrer(m, corps[2 - k].position + transform.forward * .8f, Quaternion.AngleAxis(Random.Range(25f, 65f) * (k * 2 - 1), transform.forward) * Vector3.up, 3.8f); forcer = System.Array.Find(new[] { G.Moulinet, G.Cage, G.Chute, G.Herse }, s => s != Geste && !vus.Contains(s));
    }
    /// The skin of this part that is closest to the orc.
    Touche Peau(int prise)
    {
        var c = Orc.I.transform.position + Vector3.up * (.9f * Orc.I.Taille); var t = default(Touche); float best = 1e9f; foreach (var m in membres) if (m.prise == prise) { float e = Proche(c, c + Vector3.up * .3f, m.A, m.B, out var p, out var q) - m.r; if (e < best) { best = e; t.membre = m; t.n = (p - q).normalized; t.p = q + t.n * m.r; } } t.lame = (Vector3.Cross(t.n, Vector3.up).normalized + Vector3.up * Random.Range(-.8f, .8f)).normalized; t.sens = -t.n; return t;
    }
    // ---- the gashes stay, each on its bone, see Solide.shader
    const int PLAIES = 16; readonly (Transform os, Vector3 p, Vector3 n, float t, float e)[] plaies = new (Transform, Vector3, Vector3, float, float)[PLAIES]; int nPlaies; float goutte; readonly Vector4[] plaieOu = new Vector4[PLAIES], plaieSens = new Vector4[PLAIES]; static readonly int PLAIE_N = Shader.PropertyToID("_PlaieN"), PLAIE_OU = Shader.PropertyToID("_PlaieOu"), PLAIE_SENS = Shader.PropertyToID("_PlaieSens");
    void Guerir() { nPlaies = 0; aTape = vTape = 0; penche = vPenche = Vector3.zero; osTape = null; }
    void Balafrer(Membre m, Vector3 p, Vector3 n, float e) { n = n.sqrMagnitude < .01f ? Vector3.up : (n.normalized + Random.insideUnitSphere * .25f).normalized; var os = (p - m.A).sqrMagnitude < (p - m.B).sqrMagnitude ? m.a : m.b; plaies[nPlaies++ % PLAIES] = (os, os.InverseTransformPoint(p), os.InverseTransformDirection(n), Time.time, e); }
    void Saigner()
    {
        int n = Mathf.Min(nPlaies, PLAIES); if (n == 0) return; for (int i = 0; i < n; i++) { var x = plaies[i]; Vector3 p = x.os.TransformPoint(x.p), s = x.os.TransformDirection(x.n); plaieOu[i] = new(p.x, p.y, p.z, Time.time - x.t); plaieSens[i] = new(s.x, s.y, s.z, x.e); } bloc.SetFloat(PLAIE_N, n); bloc.SetVectorArray(PLAIE_OU, plaieOu); bloc.SetVectorArray(PLAIE_SENS, plaieSens);
        if (!Tombe && (goutte -= Time.deltaTime * n) < 0) { goutte = 1.1f; Orc.I.sorts.Escarbiller(plaieOu[Random.Range(0, n)], Vector3.down * .4f, 2, .25f); }
    }
    // ---- and he gives way under the blow: the limb that is struck, then his back
    Transform osTape; Vector3 axeTape, penche, vPenche; float aTape, vTape;
    void Ebranler(Touche t, float force) { var d = Plat(-t.n * .7f + t.sens * .6f).normalized; float k = Mathf.Sqrt(Mathf.Clamp(force, .4f, 3)); if (t.membre.prise != 5) { osTape = t.membre.prise == 0 ? prises[0].os : t.membre.prise > 2 ? t.membre.a.name.StartsWith("cuisse") ? t.membre.a : pieds[t.membre.prise == 4 ? 0 : 1].parent : t.membre.a; axeTape = Vector3.Cross(Vector3.up, d) * (t.membre.prise == 0 ? 1 : -1); vTape = (t.membre.prise == 0 ? 190 : 125) * k; } vPenche += d * (24 * k); }
    void Flechir(float dt)
    {
        float h = Mathf.Min(dt, .03f); vTape += (-aTape * 420 - vTape * 15) * h; aTape += vTape * h; vPenche += (-penche * 150 - vPenche * 10) * h; penche += vPenche * h; if (osTape && Mathf.Abs(aTape) > .02f) osTape.rotation = Quaternion.AngleAxis(aTape, axeTape) * osTape.rotation;
        if (penche.sqrMagnitude > .001f) { var q = Quaternion.AngleAxis(penche.magnitude, Vector3.Cross(Vector3.up, penche)); for (int i = 1; i < 4; i++) corps[i].rotation = q * corps[i].rotation; }
    }
    /// Is he on the floor, all of him?
    bool Couche => Tombe && T > 6.2f || Geste == G.Chute && T is > 6.2f and < 13.2f;
    /// The parts of him that the spells can reach now, the head first. What stops the feet.
    void Marquer(float dt)
    {
        Appuis.Clear(); for (int i = 0; i < 2; i++)
        {
            var f = pieds[i].position + transform.forward * .5f; bool haut = pieds[i].position.y > transform.position.y + 1.45f; if (!haut) Appuis.Add(new(f.x, f.z, .85f)); if (leve[i] && !haut && Geste == G.Marche) { Poudrer(Plat(f), 1, 9, Vector3.zero); Arene.I.Secouer(9, 15); Orc.I.sons.Fouler(); } leve[i] = haut || leve[i] && pieds[i].position.y > 1.05f;
            var b = Bloc(i); if (b.y < 2.6f) Appuis.Add(new(b.x, b.z, 1.35f)); avant[i] = b;
        }
        for (int i = 0; i < maillons.Length; i++) avantMaillons[i] = maillons[i].position; if (Couche) foreach (var x in corps) Appuis.Add(new(x.position.x, x.position.z, 1.1f)); if (Geste == G.Assise && T is > 2.7f and < 4.6f) Appuis.Add(new(corps[0].position.x, corps[0].position.z, 1.4f)); Barrer();
        float portee = .5f + 1.5f * Orc.I.Taille; for (int i = 0; i < prises.Length; i++) { var p = prises[i]; Coeur.Tous.Remove(p); p.transform.position = Plat(p.os.position); if (!Tombe && p.os.position.y - (i == 0 ? .85f : i == 5 ? 1.2f : .5f) < portee) Coeur.Tous.Add(p); }
    }

    // ------------------------------------------------------------------ the end
    void Mourir() { vie = 0; System.Array.Clear(averses, 0, averses.Length); foreach (var x in ombres) x.enabled = false; Ranger(); Jouer(G.Mort, .6f); Orc.I.sons.Rompre(); Arene.I.Ralentir(.20f, .6f); Arene.I.Secouer(56, 74); }
    /// He heaves his blocks up one last time, his light goes out, and he comes down like a tree. The orc takes his size from him.
    void Tomber(System.Func<float, bool> Passe, float t)
    {
        if (t < 3.2f) { var p = Place(transform.position); transform.rotation = Quaternion.RotateTowards(transform.rotation, Acte1.TABLE[^1].sens * Quaternion.Euler(0, p.z > -26 ? 180 : 0, 0), VISE * Time.deltaTime); p.x = Mathf.MoveTowards(p.x, 0, 1.6f * Time.deltaTime); transform.position = Monde(p); }      // along the forecourt: elsewhere he would fall through the pillars or the gate
        cire = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(2.2f, 4.2f, t)); if (Passe(5.95f)) Briser(corps[0].position, 1.7f, .35f, false); if (Passe(6.04f)) Briser(corps[2].position, 2.6f, .6f, false); if (Passe(6.19f)) for (int i = 0; i < 2; i++) Briser(Bloc(i), 2.4f, 1);
        if (t > 7) Orc.I.Grandeur = Mathf.Max(Orc.I.Grandeur, Mathf.Lerp(Partie.BOSS / Orc.HAUT, 1, Mathf.SmoothStep(0, 1, (t - 7) / 1.9f)));
    }

    // ------------------------------------------------------------------ picture
    void Poser(float dt)
    {
        float somme = 0; for (int i = 0; i < NB; i++) { parts[i] = Mathf.MoveTowards(parts[i], i == (int)Geste ? 1 : 0, dt / fondu); somme += parts[i]; if (parts[i] <= 0) continue; float l = gestes[i].length; temps[i] += dt * Allure((G)i, temps[i]); temps[i] = i < 2 ? temps[i] % l : Mathf.Min(temps[i], l - .001f); clips[i].SetTime(temps[i]); }
        for (int i = 0; i < NB; i++) melange.SetInputWeight(i, Mathf.SmoothStep(0, 1, parts[i] / somme)); graphe.Evaluate(); Flechir(dt);
    }
    /// His heart beats faster and brighter as he weakens; both eyes are two soft points turned to the camera, gone when they look away.
    void LateUpdate()
    {
        coup = Mathf.MoveTowards(coup, 0, Time.deltaTime * 4); float u = Mathf.Repeat(Time.time * Mathf.Lerp(1.7f, .7f, Vie), 1), f = (1 + .5f * Mathf.Exp(-u * 9) + 1.6f * (1 - Vie) + 2.6f * coup * coup) * cire; bloc.Clear(); Saigner(); bloc.SetFloat(COEUR, f); peau.SetPropertyBlock(bloc); lueur.intensity = 3.2f * f; var cam = Arene.I.cam.transform;
        foreach (var y in yeux) { var o = y.transform.parent; Vector3 v = cam.position - o.position; float d = v.magnitude; v /= d; float vu = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-.10f, .45f, Vector3.Dot(o.up, v))); y.transform.SetPositionAndRotation(o.position + v * .2f, cam.rotation); y.transform.localScale = Vector3.one * ((.30f + .012f * d) * vu * cire / o.lossyScale.x); y.SetPropertyBlock(bloc); }
    }
}

/// A part of the guardian that is low enough to be struck. It is a heart for the spells, which already know how to hit one.
public class Prise : Coeur
{
    [System.NonSerialized] public Transform os; public override void Blesser(float force, int n = 0) => Gardien.I.Blesser(this, force, n);
    void Awake() { } void LateUpdate() { }
}
