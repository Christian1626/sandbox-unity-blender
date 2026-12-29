using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

/// The chained guardian, the boss of act 1, on the forecourt of the gate: ten metres and a half of dried giant, a cage on his head, a block of the gate at the end of each chain. A first version to be tried, key P: he walks, brings a block down, stamps, throws it like a flail, and falls when his life is gone. See Partie.Affronter.
/// Model, clips and all the numbers: blender/monstres_acte1/gardien, and the table at the end of commun/LISEZMOI.md. His clips stay on the spot, chains and blocks included; walking moves this object at the speed of the feet.
/// He is struck like a heart, by the blade and by all the spells, wherever a part of him comes low enough: see Prise. A blow aims at where the orc is when he stops turning, never after: who leaves the shadow is safe. No sound of his own yet.
[DefaultExecutionOrder(40)] public class Gardien : MonoBehaviour
{
    public static Gardien I; public enum G { Repos, Marche, Attaque, Pietinement, Fleau, Mort }
    public Animator animator; public SkinnedMeshRenderer peau; public Light lueur; public MeshRenderer[] yeux; public AnimationClip[] gestes; public Effet cratere, fente, souffle; public MeshRenderer ombre;
    public const float HAUT = 10.54f; const float PAS = 1.5f, EVEIL = 24, TOUR = 42, VISE = 58, VIE = .27f * HAUT * HAUT * HAUT;      // metres; metres a second in Marche; how near he wakes; degrees a second while he walks, while he aims; same rule as the husks

    /// A blow on the floor. fige: when he stops turning; signe: when its shadow shows; t: when it lands; ou, r: where, in his frame, and how wide; force: the part of a life it takes; trou: where the floor breaks, if not in the middle.
    class Choc { public float fige, signe, t, r, force; public Vector3 ou; public Vector3? trou; }
    static readonly Dictionary<G, Choc> CHOCS = new()
    {
        [G.Attaque] = new() { fige = 1.2f, signe = .55f, t = 2.25f, r = 2.75f, force = .28f, ou = new(1.1f, 0, 6.85f) },
        [G.Pietinement] = new() { fige = .55f, signe = .10f, t = 1.34f, r = 2.9f, force = .20f, ou = new(-.7f, 0, 1.3f), trou = new(-1.48f, 0, 2.45f) },
        [G.Fleau] = new() { fige = 2.9f, signe = 3.9f, t = 5.20f, r = 3.1f, force = .34f, ou = new(0, 0, 16.8f) },
    };
    /// When his right block is dragged back over the floor, and hurts on its way.
    static readonly Dictionary<G, Vector2> RETOUR = new() { [G.Attaque] = new(4.05f, 5.5f), [G.Fleau] = new(9, 11.7f) };
    const float TAPE = 3.02f, FENTE = 14, LONG = 1.55f, LARGE = 2.5f;                                             // the foot opens the crack of the flail; how fast it runs; how much longer and wider than the gash of the giant steel, whose map it borrows

    PlayableGraph graphe; AnimationMixerPlayable melange; AnimationClipPlayable[] clips; readonly float[] parts = new float[6], temps = new float[6]; float fondu = .4f; public G Geste { get; private set; } public float T => temps[(int)Geste];
    Transform[] pieds, blocs, chaine, corps; readonly Vector3[] avant = new Vector3[2]; Vector3[] chaineAvant; readonly bool[] leve = new bool[2]; Prise[] prises; MaterialPropertyBlock bloc; Effet ouverte;
    float vie, coup, pause, dernier, prochainFleau, cire, ecart; bool eveille; readonly HashSet<int> passes = new(); static readonly int COEUR = Shader.PropertyToID("_Coeur"), FORCE = Shader.PropertyToID("_Force");
    /// What is left of his life, from 1 to 0.
    public float Vie => Mathf.Max(0, vie / VIE); public bool Tombe => Geste == G.Mort;
    /// What stops the feet around him: x, z, radius. Read by Acte1.Retenir.
    public static readonly List<Vector3> Appuis = new();
    /// Does he need the far camera? Until he lies on the floor.
    public static bool Cadre => I && I.isActiveAndEnabled && !(I.Tombe && I.T > 8);

    // ------------------------------------------------------------------ there, or not
    /// Made and drawn once while the game loads: six large textures are no thing to read in the middle of a fight.
    public static void Preparer(Camera cam)
    {
        var m = Resources.Load<Gardien>("Acte1/Gardien"); if (!m) return; I = Instantiate(m); Effet.Preparer(m.cratere, 2, cam); Effet.Preparer(m.fente, 1, cam); Effet.Preparer(m.souffle, 2, cam); I.transform.position = cam.transform.position + cam.transform.forward * 20 + Vector3.down * 6; I.ombre.enabled = true; cam.Render(); Venir(false);
    }
    /// On the forecourt, whole, as if nobody had ever come; or gone.
    public static void Venir(bool la)
    {
        if (!I) return; I.gameObject.SetActive(false); Appuis.Clear(); if (!la) return; var l = Acte1.TABLE[^1]; I.transform.SetPositionAndRotation(l.centre + l.sens * new Vector3(0, 0, -14), l.sens * Quaternion.Euler(0, 180, 0)); I.gameObject.SetActive(true);
    }
    void Awake()
    {
        bloc = new(); peau.renderingLayerMask |= ProfondeurHorde.Plein; var os = new Dictionary<string, Transform>(); foreach (var x in GetComponentsInChildren<Transform>()) os[x.name] = x; Transform[] Os(params string[] n) => System.Array.ConvertAll(n, x => os[x]);
        pieds = Os("patte_L", "patte_R"); blocs = Os("bloc_L", "bloc_R"); corps = Os("bassin", "dos2", "thorax", "tete"); var c = new List<Transform>(); for (int i = 0; os.TryGetValue($"long{i:00}_R", out var x); i += 2) c.Add(x); chaine = c.ToArray(); chaineAvant = new Vector3[chaine.Length];
        prises = System.Array.ConvertAll(Os("tete", "main_R", "main_L", "patte_R", "patte_L"), x => { var p = new GameObject("Prise " + x.name).AddComponent<Prise>(); p.os = x; p.transform.SetParent(transform); return p; });
    }
    void OnEnable()
    {
        graphe = PlayableGraph.Create("Gardien"); graphe.SetTimeUpdateMode(DirectorUpdateMode.Manual); melange = AnimationMixerPlayable.Create(graphe, gestes.Length); clips = new AnimationClipPlayable[gestes.Length]; for (int i = 0; i < clips.Length; i++) { clips[i] = AnimationClipPlayable.Create(graphe, gestes[i]); clips[i].SetApplyFootIK(false); graphe.Connect(clips[i], 0, melange, i); }
        AnimationPlayableOutput.Create(graphe, "Corps", animator).SetSourcePlayable(melange); graphe.Play(); System.Array.Clear(parts, 0, 6); parts[0] = 1; Geste = G.Repos; temps[0] = 0; vie = VIE; coup = 0; pause = 1; prochainFleau = ecart = 0; eveille = false; ouverte = null; ombre.enabled = false; cire = 1; Poser(0); for (int i = 0; i < 2; i++) avant[i] = blocs[i].position;
    }
    void OnDisable() { if (graphe.IsValid()) graphe.Destroy(); if (prises != null) foreach (var p in prises) Coeur.Tous.Remove(p); }
    void OnDestroy() { if (I == this) I = null; Appuis.Clear(); }

    // ------------------------------------------------------------------ what he does
    static Vector3 Plat(Vector3 v) { v.y = 0; return v; }
    public void Jouer(G g, float f = .35f) { if (Geste == g) return; Geste = g; temps[(int)g] = 0; fondu = f; }
    /// Turns so that this point of his frame comes over the orc.
    float Tourner(Vector3 vers, Vector3 ou, float pas) { float a = Mathf.DeltaAngle(transform.eulerAngles.y, (Mathf.Atan2(vers.x, vers.z) - Mathf.Atan2(ou.x, ou.z)) * Mathf.Rad2Deg); transform.Rotate(0, Mathf.Clamp(a, -pas, pas), 0); return Mathf.Abs(a); }
    void Update()
    {
        float dt = Time.deltaTime; if (dt <= 0) return; var v = Plat(Orc.I.transform.position - transform.position); float d = v.magnitude, t0 = T; Poser(dt); float t = T; bool Passe(float x) => t0 < x && t >= x;
        if (Geste == G.Mort) Tomber(Passe, t);
        else if (Geste <= G.Marche) Decider(dt, v, d);
        else
        {
            var c = CHOCS[Geste]; if (t < c.fige) Tourner(v, c.ou, VISE * dt); Signer(c, t); if (Geste == G.Fleau) Fendre(Passe, t);
            if (Passe(c.t)) { var p = transform.TransformPoint(c.ou); Briser(transform.TransformPoint(c.trou ?? c.ou), Mathf.Min(c.r, 3.1f), 1); Frapper(p, c.r, c.force); } if (RETOUR.TryGetValue(Geste, out var r) && t > r.x && t < r.y) Balayer(dt);
            if (t >= gestes[(int)Geste].length - .02f) { pause = Random.Range(.35f, .9f); if (Geste == G.Fleau) prochainFleau = Time.time + 13; if (Geste == G.Pietinement) { ecart = 3.4f; pause = 0; } Jouer(G.Repos, .25f); }
        }
        Marquer(dt);
    }
    /// After a stamp he walks a few steps away, his back to who stays at his feet: time to strike them, and room for his blocks. Towards the far end of the forecourt when he has no way ahead.
    void Decider(float dt, Vector3 v, float d)
    {
        if (!eveille) { eveille = d < EVEIL; if (!eveille) return; } if (Partie.Fini) { Jouer(G.Repos, .6f); return; } var l = Acte1.TABLE[^1]; var p = Quaternion.Inverse(l.sens) * (transform.position - l.centre); if (d > 7) ecart = 0;
        if ((ecart -= dt) > 0) { var u = Quaternion.Inverse(l.sens) * transform.forward; var but = p + u * 5; v = but.x is > -7 and < 7 && but.z is > -38 and < -7 ? transform.forward : l.sens * new Vector3(-p.x, 0, p.z > -22 ? -38 - p.z : -7 - p.z); Avancer(dt, v, l, p); return; } pause -= dt; float a = Mathf.Abs(Vector3.SignedAngle(transform.forward, v, Vector3.up)); G veut = d < 4.6f ? G.Pietinement : d < 9.6f ? G.Attaque : d is > 13.8f and < 20 && Time.time > prochainFleau ? G.Fleau : G.Marche;
        if (veut > G.Marche && pause <= 0 && (a < (veut == G.Fleau ? 100 : 70) || d < 2.4f)) { Jouer(veut); return; } if (pause > 0 && a < 40 && d < 9.6f) { Jouer(G.Repos); return; }
        Avancer(dt, v, l, p);
    }
    void Avancer(float dt, Vector3 v, Acte1.Place l, Vector3 p)
    {
        Jouer(G.Marche, .5f); float w = parts[1]; Tourner(v, Vector3.forward, TOUR * w * dt); p += Quaternion.Inverse(l.sens) * transform.forward * (PAS * w * dt); p.x = Mathf.Clamp(p.x, -7, 7); p.z = Mathf.Clamp(p.z, -38, -7); transform.position = l.centre + l.sens * p;
    }
    /// The orc is hurt if he stands there.
    void Frapper(Vector3 p, float r, float force) { var x = Plat(Orc.I.transform.position - p); if (x.magnitude < r + .25f * Orc.I.Taille) Orc.I.Encaisser(x.sqrMagnitude > .01f ? x.normalized : transform.forward, null, false, force); }
    /// The block and its chain come back over the floor.
    void Balayer(float dt)
    {
        var p = blocs[1].position; var u = Plat(p - avant[1]) / dt; if (u.magnitude > 3 && p.y < 4) { Frapper(p, 1.5f, .15f); if (Random.value < dt * 40) Poudrer(Plat(p), 1.2f, 2, u * .2f); }
        for (int i = 0; i < chaine.Length; i++) { var q = chaine[i].position; if (q.y < 1.1f && Plat(q - chaineAvant[i]).magnitude > 4 * dt) Frapper(q, .35f, .10f); }
    }

    // ------------------------------------------------------------------ the floor
    /// The shadow of what comes down, tighter as it nears.
    void Signer(Choc c, float t)
    {
        float f = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(c.signe, Mathf.Lerp(c.signe, c.t, .6f), t)); ombre.enabled = f > 0 && t < c.t; if (!ombre.enabled) return; ombre.transform.SetPositionAndRotation(transform.TransformPoint(c.ou) + Vector3.up * .06f, transform.rotation * Quaternion.Euler(90, 0, 0)); ombre.transform.localScale = Vector3.one * (c.r * 2 * Mathf.Lerp(1.45f, 1.12f, Mathf.InverseLerp(c.signe, c.t, t))); bloc.Clear(); bloc.SetFloat(FORCE, f); ombre.SetPropertyBlock(bloc);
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

    // ------------------------------------------------------------------ struck
    /// force, n: as in Coeur.Blesser. Twice as much on the head.
    public void Blesser(Prise p, float force, int n)
    {
        if (Tombe || (n == 0 ? Time.time < dernier + .3f : !passes.Add(n))) return; dernier = Time.time; eveille = true; coup = 1; bool tete = p == prises[0]; float avantCoup = Vie; vie -= force * Partie.Coup * (tete ? 2 : 1); Orc.I.Reprendre(.010f * force);
        Vector3 vers = Plat(Orc.I.transform.position - p.transform.position).normalized, q = p.transform.position + vers * .7f + Vector3.up * Mathf.Clamp(p.os.position.y, .6f, 1.2f * Orc.I.Taille + .3f); var o = Orc.I;
        Effet.Lancer(o.donnees.demesure[5], 3, q, Quaternion.LookRotation(vers), tete ? 1.1f : .8f); Partie.Eclats(q, vers, 1.3f); o.sorts.Souffler(q, vers * 1.4f, tete ? 16 : 7, true, .34f, .2f); if (n != 0) { o.sons.Entamer(); Arene.I.Percuter(q, .030f); Arene.I.Secouer(9, 18); Arene.I.Ralentir(.40f, .10f); } else o.sons.Toucher();
        if (vie <= 0) { Mourir(); return; } for (int i = 1; i < 3; i++) if (avantCoup > i / 3f && Vie <= i / 3f) { o.sons.Rompre(); Arene.I.Ralentir(.25f, .30f); Arene.I.Secouer(56, 74); foreach (var x in corps) { Partie.Eclats(x.position, transform.forward, 3); o.sorts.Souffler(x.position, transform.forward * 3, 22, true, .9f, .8f); } }
    }
    /// The parts of him that a blade can reach now, the head first. What stops the feet.
    void Marquer(float dt)
    {
        Appuis.Clear(); for (int i = 0; i < 2; i++)
        {
            var f = pieds[i].position + transform.forward * .5f; bool haut = pieds[i].position.y > transform.position.y + 1.45f; if (!haut) Appuis.Add(new(f.x, f.z, .85f)); if (leve[i] && !haut && Geste == G.Marche) { Poudrer(Plat(f), 1, 9, Vector3.zero); Arene.I.Secouer(9, 15); Orc.I.sons.Fouler(); } leve[i] = haut || leve[i] && pieds[i].position.y > 1.05f;
            var b = blocs[i].position; if (b.y < 4) Appuis.Add(new(b.x, b.z, 1.35f)); avant[i] = b;
        }
        for (int i = 0; i < chaine.Length; i++) chaineAvant[i] = chaine[i].position; if (Tombe && T > 6.2f) foreach (var x in corps) Appuis.Add(new(x.position.x, x.position.z, 1.1f));
        float portee = 1 + 1.6f * Orc.I.Taille; foreach (var p in prises) { Coeur.Tous.Remove(p); p.transform.position = Plat(p.os.position); if (!Tombe && p.os.position.y < portee) Coeur.Tous.Add(p); }
    }

    // ------------------------------------------------------------------ the end
    void Mourir() { vie = 0; ombre.enabled = false; Jouer(G.Mort, .6f); Orc.I.sons.Rompre(); Arene.I.Ralentir(.20f, .6f); Arene.I.Secouer(56, 74); }
    /// He heaves his blocks up one last time, his light goes out, and he comes down like a tree. The orc takes his size from him.
    void Tomber(System.Func<float, bool> Passe, float t)
    {
        if (t < 3.2f) { var l = Acte1.TABLE[^1]; var p = Quaternion.Inverse(l.sens) * (transform.position - l.centre); transform.rotation = Quaternion.RotateTowards(transform.rotation, l.sens * Quaternion.Euler(0, p.z > -26 ? 180 : 0, 0), VISE * Time.deltaTime); p.x = Mathf.MoveTowards(p.x, 0, 1.6f * Time.deltaTime); transform.position = l.centre + l.sens * p; }      // along the forecourt: elsewhere he would fall through the pillars or the gate
        cire = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(2.2f, 4.2f, t)); if (Passe(5.95f)) Briser(corps[0].position, 1.7f, .35f, false); if (Passe(6.04f)) Briser(corps[2].position, 2.6f, .6f, false); if (Passe(6.19f)) foreach (var b in blocs) Briser(b.position, 2.4f, 1);
        if (t > 7) Orc.I.Grandeur = Mathf.Max(Orc.I.Grandeur, Mathf.Lerp(Partie.BOSS / Orc.HAUT, 1, Mathf.SmoothStep(0, 1, (t - 7) / 1.9f)));
    }

    // ------------------------------------------------------------------ picture
    void Poser(float dt)
    {
        float somme = 0; for (int i = 0; i < 6; i++) { parts[i] = Mathf.MoveTowards(parts[i], i == (int)Geste ? 1 : 0, dt / fondu); somme += parts[i]; if (parts[i] <= 0) continue; float l = gestes[i].length; temps[i] += dt; temps[i] = i < 2 ? temps[i] % l : Mathf.Min(temps[i], l - .001f); clips[i].SetTime(temps[i]); }
        for (int i = 0; i < 6; i++) melange.SetInputWeight(i, Mathf.SmoothStep(0, 1, parts[i] / somme)); graphe.Evaluate();
    }
    /// His heart beats faster and brighter as he weakens; both eyes are two soft points turned to the camera, gone when they look away.
    void LateUpdate()
    {
        coup = Mathf.MoveTowards(coup, 0, Time.deltaTime * 4); float u = Mathf.Repeat(Time.time * Mathf.Lerp(1.7f, .7f, Vie), 1), f = (1 + .5f * Mathf.Exp(-u * 9) + 1.6f * (1 - Vie) + 1.8f * coup * coup) * cire; bloc.Clear(); bloc.SetFloat(COEUR, f); peau.SetPropertyBlock(bloc); lueur.intensity = 3.2f * f; var cam = Arene.I.cam.transform;
        foreach (var y in yeux) { var o = y.transform.parent; Vector3 v = cam.position - o.position; float d = v.magnitude; v /= d; float vu = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-.10f, .45f, Vector3.Dot(o.up, v))); y.transform.SetPositionAndRotation(o.position + v * .2f, cam.rotation); y.transform.localScale = Vector3.one * ((.30f + .012f * d) * vu * cire / o.lossyScale.x); y.SetPropertyBlock(bloc); }
    }
}

/// A part of the guardian that is low enough to be struck. It is a heart for the blade and for the spells, which already know how to hit one.
public class Prise : Coeur
{
    [System.NonSerialized] public Transform os; public override void Blesser(float force, int n = 0) => Gardien.I.Blesser(this, force, n);
    void Awake() { } void LateUpdate() { }
}
