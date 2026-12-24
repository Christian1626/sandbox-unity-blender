using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

/// Husk of bare wood under a stag skull. It walks out of the mist towards the orc, rears up and claws. The blade slices it along its real plane, the ground slam blows it away; the pieces burn to embers, then another one comes out of the mist.
public class Ecorce : MonoBehaviour
{
    public SkinnedMeshRenderer peau; public Animator animator; public AnimationClip repos, marche, attaque; public Material[] matieres; public Light lueur; public MeshRenderer[] yeux; public AudioSource souffle;
    [Tooltip("Vitesse mesurée sur l'animation : les pieds ne glissent pas.")] public float vMarche = 1 / 1.4f;
    public static readonly List<Ecorce> Tous = new();
    /// Set by a test: nobody moves, nobody comes back.
    public static bool fige;

    // ------------------------------------------------------------------ life
    const float PORTEE = 1.75f, TOUCHE = 2.15f, ARME = .70f, IMPACT = .985f, NAISSANCE = 12.4f, PERDU = 22;   // starts its blow, still reaches the orc; end of aiming and claws at their lowest, in seconds; comes out of the mist, left behind by the orc
    PlayableGraph graphe; AnimationMixerPlayable melange; readonly AnimationClipPlayable[] clips = new AnimationClipPlayable[3]; Transform buste, tete; readonly Transform[] epaules = new Transform[2]; int[] membre; CapsuleCollider corps; MaterialPropertyBlock bloc;
    bool vivant, griffe; float tAttaque = -1, pause, pas, tRepos, pMarche, pAttaque, retour, presence; static int leves;   // leves: how many have come out so far
    public bool Vivant => vivant; public bool Attaque => tAttaque >= 0; public bool Debout => fente < 0 && (vivant || morceaux.Exists(m => m.debout));
    /// Where the blade has to pass, and how fast that place moves.
    public Vector3 Buste => vivant ? buste.position : transform.position; public Vector3 Vitesse { get; private set; }

    void Awake()
    {
        corps = GetComponent<CapsuleCollider>(); bloc = new(); graphe = PlayableGraph.Create("Ecorce"); graphe.SetTimeUpdateMode(DirectorUpdateMode.Manual); melange = AnimationMixerPlayable.Create(graphe, 3); var L = new[] { repos, marche, attaque };
        for (int i = 0; i < 3; i++) { clips[i] = AnimationClipPlayable.Create(graphe, L[i]); clips[i].SetApplyFootIK(false); graphe.Connect(clips[i], 0, melange, i); } AnimationPlayableOutput.Create(graphe, "Corps", animator).SetSourcePlayable(melange); graphe.Play();
        var os = peau.bones; Transform Os(string n) => System.Array.Find(os, b => b.name == n); buste = Os("chest"); tete = Os("tete"); epaules[0] = Os("bras_R"); epaules[1] = Os("bras_L");
        var limbe = System.Array.ConvertAll(os, b => b.IsChildOf(epaules[0]) ? 1 : b.IsChildOf(epaules[1]) ? 2 : 0); membre = System.Array.ConvertAll(peau.sharedMesh.boneWeights, w => limbe[w.boneIndex0]); Cacher();
    }
    void OnEnable() { if (Tous.Count == 0) leves = 0; Tous.Add(this); while (morceaux.Count > 0) Retirer(morceaux[0]); if (vivant) Cacher(); tAttaque = -1; }
    /// Those still in the mist come out one after the other: whatever their number, all are there in 12 s.
    public static void Etaler() { int i = 0; foreach (var e in Tous) if (!e.vivant) e.retour = .6f + 12f * i++ / Tous.Count; }
    void OnDisable() => Tous.Remove(this);
    void OnDestroy() { if (graphe.IsValid()) graphe.Destroy(); }
    void Cacher() { Montrer(false); Vitesse = Vector3.zero; }
    void Montrer(bool b) { vivant = peau.enabled = corps.enabled = lueur.enabled = b; foreach (var y in yeux) y.enabled = b; }

    static Vector3 Plat(Vector3 v) { v.y = 0; return v; }
    /// Three out of four come from where the player is looking; never next to another one, nor behind a rock.
    void Naitre()
    {
        bool devant = leves++ % 4 != 3; Vector3 orc = Orc.I.transform.position, ici = orc; float note = -1;
        for (int i = 0; i < 16; i++)
        {
            Vector3 d = Quaternion.Euler(0, devant ? Orc.I.cap + Random.Range(-38f, 38f) : Random.Range(0f, 360f), 0) * Vector3.forward, p = orc + d * NAISSANCE; float n = NAISSANCE; foreach (var e in Tous) if (e != this && e.vivant) n = Mathf.Min(n, Vector3.Distance(p, e.transform.position)); foreach (var r in Arene.I.Rochers) { var x = new Vector3(r.x - orc.x, 0, r.y - orc.z); if (x.sqrMagnitude < 180 && Vector3.Angle(d, x) < 9) n *= .5f; } if (n > note) { note = n; ici = p; }
        }
        Placer(ici);
    }
    public void Placer(Vector3 p)
    {
        fente = -1; while (morceaux.Count > 0) Retirer(morceaux[0]); transform.SetPositionAndRotation(p, Quaternion.LookRotation(Plat(Orc.I.transform.position - p))); Montrer(true); tAttaque = -1; pause = pMarche = pAttaque = presence = 0; pas = Random.value; tRepos = Random.value * 2; Poser();
    }
    /// Draws a living body, then its pieces, in a tiny picture: the graphics card builds its programs now, not in the middle of the first fight.
    public static void Preparer(Camera cam)
    {
        var e = Tous[0]; float r = e.retour; e.Placer(Orc.I.transform.position + Orc.I.transform.forward * 3); cam.Render(); e.Trancher(1, e.buste.position, Vector3.up, Quaternion.identity); cam.Render(); while (e.morceaux.Count > 0) e.Retirer(e.morceaux[0]); e.retour = r;
    }
    void Vivre(float dt)
    {
        Vector3 avant = transform.position, d = Plat(Orc.I.transform.position - avant); float dist = d.magnitude, allure = 0; presence = Mathf.MoveTowards(presence, 1, dt); tRepos += dt;
        if (fige) { Vitesse = Vector3.zero; Poser(); return; } if (dist > PERDU) { Naitre(); return; }
        if (tAttaque >= 0)
        {
            float t0 = tAttaque; tAttaque += dt; if (tAttaque < ARME) Tourner(d, 120 * dt); if (t0 < .84f && tAttaque >= .84f) souffle.Play();
            if (!griffe && tAttaque >= IMPACT) { griffe = true; if (dist < TOUCHE && Vector3.Angle(transform.forward, d) < 55) Orc.I.Encaisser(d / Mathf.Max(dist, .01f)); }
            if (tAttaque >= attaque.length) { tAttaque = -1; pause = Random.Range(.3f, 1.2f); }
        }
        else
        {
            Vector3 cap = d / Mathf.Max(dist, .01f);                                             // straight to the orc, but apart from the others and around the rocks
            foreach (var e in Tous) if (e != this && e.vivant) { var x = Plat(avant - e.transform.position); float l = x.magnitude; if (l < 1.9f) cap += x / Mathf.Max(l, .05f) * (1.9f - l) * 1.3f; }
            foreach (var r in Arene.I.Rochers) { var x = new Vector3(avant.x - r.x, 0, avant.z - r.y); float l = x.magnitude, bord = l - r.z; if (bord < .9f && Vector3.Dot(x, d) < 0) { x /= l; var c = Vector3.Cross(Vector3.up, x); cap += (c * (Vector3.Dot(c, d) < 0 ? -1 : 1) + x * .6f) * (1 - Mathf.Clamp01(bord / .9f)) * 1.6f; } }
            pause -= dt; bool pret = dist < PORTEE; if (pret) { Tourner(d, 150 * dt); if (pause <= 0 && Vector3.Angle(transform.forward, d) < 25 && Tous.FindAll(e => e.Attaque).Count < 2) { tAttaque = 0; griffe = false; } }
            else if (pause <= 0) { Tourner(cap, 110 * dt); allure = Mathf.Lerp(1.5f, 2f, Mathf.InverseLerp(3, 7, dist)); }   // two claw at the same time at most
        }
        pMarche = Mathf.MoveTowards(pMarche, allure > 0 ? 1 : 0, dt / .3f); pAttaque = Mathf.MoveTowards(pAttaque, tAttaque >= 0 ? 1 : 0, dt / .16f); if (allure == 0) allure = 1.5f;
        pas = Mathf.Repeat(pas + dt * allure * pMarche / marche.length, 1); transform.position += transform.forward * (vMarche * allure * pMarche * (1 - pAttaque) * dt);
        foreach (var e in Tous) if (e != this && e.vivant) { var x = Plat(transform.position - e.transform.position); float l = x.magnitude; if (l < 1.15f && dist > Plat(Orc.I.transform.position - e.transform.position).magnitude) transform.position += x / Mathf.Max(l, .05f) * Mathf.Min(1.15f - l, 2 * dt); }   // a crowd never walks through itself: the one further from the orc gives way
        Vitesse = dt > 0 ? (transform.position - avant) / dt : Vector3.zero; Poser();
    }
    void Tourner(Vector3 vers, float max) { if (vers.sqrMagnitude > 1e-4f) transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(Plat(vers)), max); }
    void Poser()
    {
        float a = Mathf.SmoothStep(0, 1, pAttaque), m = Mathf.SmoothStep(0, 1, pMarche) * (1 - a); melange.SetInputWeight(0, 1 - a - m); melange.SetInputWeight(1, m); melange.SetInputWeight(2, a);
        clips[0].SetTime(tRepos % repos.length); clips[1].SetTime(pas * marche.length); clips[2].SetTime(tAttaque >= 0 ? tAttaque : attaque.length); graphe.Evaluate();
        float c = tAttaque >= 0 ? 1 + 1.6f * Mathf.SmoothStep(0, 1, tAttaque / .8f) * (1 - Mathf.InverseLerp(.9f, 1.15f, tAttaque)) : 1 + .35f * Mathf.Pow(Mathf.Max(0, Mathf.Sin((pas * 2 - .1f) * Mathf.PI * 2)), 3) * pMarche;   // the heart races while it winds up
        bloc.SetFloat(COEUR, c); peau.SetPropertyBlock(bloc); lueur.intensity = .17f * c * c * presence;
    }
    /// The eyes shine through the mist before anything else shows: two soft points turned to the camera, wider with distance, gone when the skull looks away.
    void LateUpdate()
    {
        if (!vivant) return; var cam = Arene.I.cam.transform; foreach (var y in yeux)
        {
            var t = y.transform; Vector3 v = cam.position - t.parent.position; float d = v.magnitude; v /= d; float vu = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-.15f, .45f, Vector3.Dot(transform.forward, v))) * presence;
            t.SetPositionAndRotation(t.parent.position + v * .13f, cam.rotation); t.localScale = Vector3.one * ((.08f + .011f * d) * vu);
        }
    }
    // ------------------------------------------------------------------ mist
    static readonly int CORPS = Shader.PropertyToID("_Horde"), LUEUR = Shader.PropertyToID("_HordeLueur"), NOMBRE = Shader.PropertyToID("_HordeN"), CASES = Shader.PropertyToID("_HordeCases"), COIN = Shader.PropertyToID("_HordeCoin"); public const int MAX = 100; static readonly Vector4[] mCorps = new Vector4[MAX], mLueur = new Vector4[MAX];
    const int COTE = 31; const float CASE = 1.25f, AUTOUR = 2.6f; static readonly Vector4[] cases = new Vector4[COTE * COTE]; static readonly int[] pleins = new int[COTE * COTE];   // grid around the orc: each cell names the husks that can touch its mist, twelve at most, three to a number
    /// Tells the mist where the bodies are, where they come from and how bright their eyes are. The living come first; MAX at most: see Brume.shader and Sol.shader.
    public static void Brumer()
    {
        int i = 0; foreach (var e in Tous)
        {
            if (!e.vivant) continue;
            Vector3 p = e.buste.position, l = e.tete.position + e.transform.forward * .28f, s = e.Vitesse * -.95f; mCorps[i] = new(p.x, p.z, s.x, s.z); mLueur[i++] = new(l.x, l.y, l.z, e.lueur.intensity * .20f);
        }
        Shader.SetGlobalVectorArray(CORPS, mCorps); Shader.SetGlobalVectorArray(LUEUR, mLueur); Shader.SetGlobalInteger(NOMBRE, i);
        System.Array.Clear(cases, 0, cases.Length); System.Array.Clear(pleins, 0, pleins.Length); Vector3 o = Orc.I.transform.position; var coin = new Vector2(o.x, o.z) - Vector2.one * (COTE * CASE / 2);
        for (int k = 0; k < i; k++)
        {
            Vector2 a = new Vector2(mCorps[k].x, mCorps[k].y) - coin, w = new(mCorps[k].z, mCorps[k].w), lo = (Vector2.Min(a, a + w) - Vector2.one * AUTOUR) / CASE, hi = (Vector2.Max(a, a + w) + Vector2.one * AUTOUR) / CASE; float w2 = Mathf.Max(w.sqrMagnitude, 1e-4f);
            for (int y = Mathf.Max(0, (int)lo.y); y <= Mathf.Min(COTE - 1, (int)hi.y); y++) for (int x = Mathf.Max(0, (int)lo.x); x <= Mathf.Min(COTE - 1, (int)hi.x); x++)
            {
                Vector2 d = new Vector2(x + .5f, y + .5f) * CASE - a; int c = y * COTE + x, n = pleins[c]; if (n == 12 || (d - w * Mathf.Clamp01(Vector2.Dot(d, w) / w2)).sqrMagnitude > AUTOUR * AUTOUR) continue;
                cases[c][n / 3] += (k + 1) << 7 * (n % 3); pleins[c]++;
            }
        }
        Shader.SetGlobalVectorArray(CASES, cases); Shader.SetGlobalVector(COIN, new Vector4(coin.x, coin.y, 1 / CASE, 0));
    }

    // ------------------------------------------------------------------ death: pieces on the video time, 30 frames per second
    class Morceau { public Transform t; public MeshRenderer r; public Mesh m; public Vector3 centre, vit, axe, p0; public Quaternion r0 = Quaternion.identity; public float coupe = -1e9f, lib = 1e9f, tour, sol = .12f, feu0 = 1e9f, feu1 = 1e9f, touche = -1e9f, arrivee = -1, angArr; public bool debout = true, bras; public Vector3 axeBerce; public float[] berceT, berceA; public MaterialPropertyBlock b = new(); }
    readonly List<Morceau> morceaux = new(); float V;
    static readonly int BR = Shader.PropertyToID("_Brulure"), CH = Shader.PropertyToID("_Chaleur"), FL = Shader.PropertyToID("_Flash"), COEUR = Shader.PropertyToID("_Coeur"), CENDRE = Shader.PropertyToID("_Cendre");
    static readonly float[] FEU_T = { 0, 2, 6, 9 }, FEU_A = { 1, .8f, .1f, 0 };
    Morceau Creer(Mesh m, Vector3 p, Quaternion q)
    {
        var g = new GameObject("Morceau"); g.transform.SetParent(transform, false); g.transform.localPosition = p; g.transform.localRotation = q; g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterials = matieres; var x = new Morceau { t = g.transform, r = r, m = m, centre = m.bounds.center, p0 = p, r0 = q }; morceaux.Add(x); return x;
    }
    void Retirer(Morceau m) { Destroy(m.m); Destroy(m.t.gameObject); morceaux.Remove(m); }
    /// The living body becomes one still piece, in the pose of this very frame.
    void Mourir()
    {
        if (Musique.I) Musique.I.Tuer();
        var m = new Mesh(); peau.BakeMesh(m, true); m.subMeshCount = 2; var t = peau.transform; Creer(m, transform.InverseTransformPoint(t.position), Quaternion.Inverse(transform.rotation) * t.rotation); Cacher(); tAttaque = -1; retour = Random.Range(1f, 2.5f);
    }
    /// coup 0, 1 or 2. q turns the recorded frame of the hit onto the real one.
    public void Trancher(int coup, Vector3 point, Vector3 normale, Quaternion q)
    {
        bool entier = vivant; bool[] tranche = entier ? new[] { false, coup < 2 && Vector3.Dot(epaules[0].position - point, normale) > 0, coup < 2 && Vector3.Dot(epaules[1].position - point, normale) > 0 } : null; if (entier) Mourir();
        foreach (var x in morceaux.FindAll(m => m.debout))
        {
            var L = Decoupe.Couper(x.m, x.t.InverseTransformPoint(point), x.t.InverseTransformDirection(normale), entier ? membre : null, tranche); Vector3 p = x.t.localPosition; Quaternion r = x.t.localRotation; Retirer(x);
            for (int k = 0; k < L.Length; k++)
            {
                if (!L[k]) continue; var m = Creer(L[k], p, r); m.coupe = m.touche = V; float s = k == 0 ? 1 : -1;
                if (k > 1) { Vector3 c = transform.right * (k == 2 ? 1 : -1); Voler(m, 1, c * -.7f + q * Vector3.forward * .5f + Vector3.up * .9f, Vector3.Cross(Vector3.up, c), 140, 12, 32, .10f); }   // an arm cut off above the elbow
                else if (coup == 2) { Vector3 c = Vector3.ProjectOnPlane(normale, Vector3.up).normalized * s; Voler(m, 1, c * 3.2f + q * Vector3.forward * 1.3f + Vector3.up * 3.3f, Vector3.Cross(Vector3.up, c), 330, 9, 30, .22f); }
                else if (k == 0 && coup == 0) Voler(m, 1, q * new Vector3(-1.1f, 3.6f, 1.5f), q * new Vector3(.3f, -.4f, 1), 420, 8, 26, .22f);
                else if (k == 0) Voler(m, 1, q * new Vector3(-4.2f, 2.9f, .9f), q * new Vector3(.2f, -.1f, 1), 760, 16, 32, .22f);
                else if (coup == 0) { m.axeBerce = q * new Vector3(1, 0, .35f); m.berceT = new float[] { 0, 2, 6, 10, 21 }; m.berceA = new[] { 0, .05f, .34f, .30f, .36f }; m.feu0 = V + 6; m.feu1 = V + 26; m.debout = false; }
                else { m.axeBerce = q * Vector3.forward; m.berceT = new float[] { 0, 3, 5, 8, 12, 16, 20 }; m.berceA = new[] { 0, -.03f, -.20f, .10f, -.05f, .02f, 0 }; m.feu0 = V + 45; m.feu1 = V + 62; }
            }
        }
    }
    public void Souffler(Vector3 centre)
    {
        if (vivant) Mourir();
        foreach (var m in morceaux) if (m.debout) { Vector3 d = Plat(transform.position - centre); d = d.sqrMagnitude < .01f ? Vector3.forward : d.normalized; m.p0 = m.t.localPosition; m.r0 = m.t.localRotation; m.touche = V; Voler(m, 0, d * Random.Range(6f, 9.5f) + Vector3.up * Random.Range(5f, 7.5f), Vector3.Cross(Vector3.up, d) + Random.insideUnitSphere * .5f, Random.Range(420, 700), 12, 40, .28f); }
    }
    int fente = -1; Vector3 fPoint, fSens;
    /// Burst by the moon beam: the body flies to pieces along the beam, and what is left burns silver. sens: where the beam goes. One cut per frame, or the game would stumble.
    public void Eclater(Vector3 point, Vector3 sens) { fPoint = point; fSens = sens; fente = 0; Fendre(); }
    void Fendre()
    {
        bool entier = vivant; if (entier) Mourir(); Vector3 cote = Vector3.Cross(Vector3.up, fSens); int i = fente++;        // across the chest with both arms off, then twice lengthwise
        Vector3 n = i == 0 ? (Vector3.up + cote * Random.Range(-.4f, .4f) + fSens * .3f).normalized : (cote * (i == 1 ? 1 : .55f) + Vector3.up * Random.Range(-.45f, .45f) + fSens * Random.Range(-.6f, .6f)).normalized, ou = fPoint + (i == 2 ? cote * .16f + Vector3.up * .5f : Vector3.zero);
        foreach (var x in morceaux.FindAll(m => m.debout && !m.bras)) { Vector3 p = x.t.localPosition; Quaternion r = x.t.localRotation; var L = Decoupe.Couper(x.m, x.t.InverseTransformPoint(ou), x.t.InverseTransformDirection(n), entier ? membre : null, entier ? new[] { false, true, true } : null); Retirer(x); for (int k = 0; k < L.Length; k++) if (L[k]) { var m = Creer(L[k], p, r); m.coupe = m.touche = V; m.bras = k > 1; m.b.SetFloat(CENDRE, 1); } }
        if (fente < 3) return; fente = -1; foreach (var m in morceaux) if (m.debout)
        {
            Vector3 c = transform.TransformPoint(m.p0 + m.r0 * m.m.bounds.center) - fPoint, d = (c - fSens * Vector3.Dot(c, fSens)).normalized; float f0 = Random.Range(5, 12); Voler(m, 0, fSens * Random.Range(3.5f, 8f) + d * Random.Range(1.6f, 4.2f) + Vector3.up * Random.Range(1.4f, 4.4f), Random.onUnitSphere, Random.Range(260, 760), f0, f0 + Random.Range(16, 26), .16f);
        }
    }
    void Voler(Morceau m, float delai, Vector3 vit, Vector3 axe, float tour, float f0, float f1, float sol) { m.debout = false; m.berceT = null; m.lib = V + delai; m.vit = vit; m.axe = axe; m.tour = tour; m.sol = sol; m.feu0 = V + f0; m.feu1 = V + f1; m.centre = m.m.bounds.center; }
    static float Courbe(float[] t, float[] a, float x) { if (x <= t[0]) return a[0]; for (int i = 1; i < t.Length; i++) if (x < t[i]) return Mathf.Lerp(a[i - 1], a[i], Mathf.InverseLerp(t[i - 1], t[i], x)); return a[^1]; }

    void Update()
    {
        V += Time.deltaTime * 30; if (vivant) { Vivre(Time.deltaTime); return; } if (fente > 0) Fendre();
        if (morceaux.Count == 0) { if (!fige && (retour -= Time.deltaTime) <= 0) Naitre(); return; }
        for (int i = morceaux.Count - 1; i >= 0; i--)
        {
            var m = morceaux[i]; if (V > m.feu1) { Retirer(m); continue; }
            if (V >= m.lib)
            {
                // ballistic flight about the centre of the piece, settles on the floor
                float t = (V - m.lib) / 30, f = (1 - Mathf.Exp(-1.2f * t)) / 1.2f, ang = m.tour * t; Vector3 c0 = m.p0 + m.r0 * m.centre, d = new Vector3(m.vit.x * f, m.vit.y * t - 4.905f * t * t, m.vit.z * f);
                if (c0.y + d.y < m.sol && t > .05f) { if (m.arrivee < 0) { m.arrivee = V; m.angArr = ang; } float a = V - m.arrivee; d.y = m.sol - c0.y + .10f * Mathf.Abs(Mathf.Sin(a * .55f)) * Mathf.Exp(-a * .25f); ang = m.angArr + (ang - m.angArr) * Mathf.Exp(-a * .3f) * .3f; }
                var r = Quaternion.AngleAxis(ang, transform.InverseTransformDirection(m.axe)) * m.r0; m.t.localRotation = r; m.t.localPosition = c0 + transform.InverseTransformDirection(d) - r * m.centre;
            }
            else if (m.berceT != null) { var b = Quaternion.AngleAxis(Courbe(m.berceT, m.berceA, V - m.coupe) * Mathf.Rad2Deg, transform.InverseTransformDirection(m.axeBerce)); m.t.localRotation = b * m.r0; m.t.localPosition = b * m.p0; }
            m.b.SetFloat(BR, 1.05f * Mathf.InverseLerp(m.feu0, m.feu1, V)); m.b.SetFloat(CH, Mathf.Lerp(1, .1f, (V - m.coupe - 3) / 11)); m.b.SetFloat(FL, Courbe(FEU_T, FEU_A, V - m.touche) * 3.4f); m.b.SetFloat(COEUR, 1 - Mathf.InverseLerp(0, 14, V - m.touche)); m.r.SetPropertyBlock(m.b);
        }
    }
}
