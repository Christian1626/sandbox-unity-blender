using System.Collections.Generic;
using UnityEngine;

/// The link of the orc (key 7). He cracks his necklace like a whip, with the left hand, on the monster under the mouse; a golden thread jumps from there to its neighbours, eight at most, ever faster; then he pulls and they are all dragged in front of him, dazed, within reach of the blade.
/// What kills one of them runs along the thread and kills the others the same way, one after the other: a cut takes about 10 ms, eight in one picture would freeze it.
/// By level (Partie.Palier): I, three monsters; II, eight; III, a blow on one is a blow on all, and it hurts them half as much again. Below III, a death stays alone.
/// The beads are his own, taken from his model by Editor/Liens.cs: one mesh, one bone each. They sit on curves computed here, then fly free and come home. The thread is one ribbon, Lien.shader.
/// Sorts calls Avancer before the orc takes his pose, Dessiner once it is taken: the whip then starts exactly in his hand.
public class Lien : MonoBehaviour
{
    public const int MAX = 8; const float ARME = .10f, SAUT = 7.5f, TENSION = .09f, TIRE = .42f, TENUE = 4, LAISSE = 5; const int FOUET = 46, ENTRE = 6, COLLIER = 9, NB = FOUET + (MAX - 1) * ENTRE + MAX * COLLIER;
    /// Where they land in front of him: degrees, metres. More than 1.15 m apart, the room a husk needs, and none hidden by his back.
    static readonly Vector2[] PLACES = { new(-26, 2.3f), new(26, 2.3f), new(0, 3.6f), new(-59, 2.6f), new(59, 2.6f), new(-33, 3.9f), new(33, 3.9f), new(0, 5) };
    /// One monster of the chain. pris, mort: seconds since the thread caught it, since it was cut (below zero: not yet).
    class Maillon { public Ecorce e; public Vector3 p; public float pris, mort = -1, angle, rayon, delai, saut, trace; public int place; public bool arrive, pret, passe; }
    float Ech => sorts.Ech;                 // beads, thread and reach follow the size of the orc; lengths along the thread are divided by it
    readonly List<Maillon> chaine = new(); Orc orc; Donnees d; Sorts sorts; Transform main, cou; Transform[] doigts; Quaternion[] ferme; Vector3 prise; float poing; Ecorce proie, suivant; float t = 99, vol, depart, prochain, tir = -1, fin = -1, cote; Vector3 but;
    System.Action<Ecorce> pareil, avant; int foyer; float coupe; Light lampe; bool vu;

    public bool Actif => t < 90; int niv = 3; bool partage; float relache;
    /// The camera steps back a little: the chain is wide.
    public float Recul => Actif && fin < 0 && tir < TIRE ? .45f : 0;
    /// The cut is running: those still tied are as good as dead, nothing else may hit them.
    public bool Court => pareil != null;
    /// One that dies because another did: its flash stays low, or eight of them would burn the picture out.
    public bool Suite => pareil != null && coupe > 0;
    /// For the test bench.
    public int Nombre => chaine.Count; public string Etat => $"t={t:0.00} tir={tir:0.00} lies={chaine.Count} vivants={chaine.FindAll(m => m.mort < 0).Count} fin={fin:0.00}";

    public void Preparer(Orc o, Sorts s, Camera cam)
    {
        orc = o; sorts = s; d = o.donnees; var T = o.animator.GetComponentsInChildren<Transform>(); main = System.Array.Find(T, x => x.name == "L_hand"); cou = System.Array.Find(T, x => x.name == "neck"); Serrer(T); Enfiler(); Tisser();
        lampe = new GameObject("Lumiere du lien").AddComponent<Light>(); lampe.type = LightType.Point; lampe.color = new Color(1, .74f, .30f); lampe.range = 8; lampe.enabled = false; paillettes = Sorts.Feu("Paillettes d'or", d.paillette, 900); var pm = paillettes.main; pm.gravityModifier = .5f; var vue = paillettes.GetComponent<ParticleSystemRenderer>(); vue.minParticleSize = .0009f; vue.renderMode = ParticleSystemRenderMode.Stretch; vue.lengthScale = 1.5f; vue.velocityScale = .035f;
        // drawn once now, or the first one would stutter
        for (int i = 0; i < d.liens.Length; i++) Effet.Preparer(d.liens[i], i == 2 ? 30 : i == 1 ? 1 : MAX, cam); for (int i = 0; i < NB; i++) perles[i].position = o.transform.position + Vector3.up; peau.enabled = ruban.enabled = true; Briller(o.transform.position + Vector3.up, Vector3.up, 4); paillettes.Simulate(.05f, true, false); Shader.SetGlobalFloat(SANS, 1); cam.Render(); Shader.SetGlobalFloat(SANS, 0); cam.Render(); paillettes.Clear(); paillettes.Play(); peau.enabled = ruban.enabled = false;
    }
    /// His fist around the beads: how each finger bends, and the middle of the palm, both found once from the bones.
    void Serrer(Transform[] T)
    {
        Transform Os(string x) => System.Array.Find(T, y => y.name == "L_" + x); string[] noms = { "index", "middle", "ring", "thumb" }; doigts = new Transform[8]; for (int i = 0; i < 8; i++) doigts[i] = Os(noms[i / 2] + "_0" + (1 + i % 2)); var avant = System.Array.ConvertAll(doigts, x => x.localRotation);
        Vector3 long_ = doigts[2].position - main.position, axe = (doigts[4].position - doigts[0].position).normalized, dir = Vector3.ProjectOnPlane(long_, axe).normalized, paume = Vector3.Cross(axe, dir); if (Vector3.Dot(paume, doigts[3].position - doigts[2].position) < 0) { paume = -paume; axe = -axe; }
        for (int i = 0; i < 6; i += 2) { var x = Vector3.ProjectOnPlane(doigts[i + 1].position - doigts[i].position, axe); doigts[i].rotation = Quaternion.AngleAxis(80 - Vector3.SignedAngle(dir, x, axe), axe) * doigts[i].rotation; doigts[i + 1].rotation = Quaternion.AngleAxis(55, axe) * doigts[i + 1].rotation; }
        doigts[6].rotation = Quaternion.FromToRotation(doigts[7].position - doigts[6].position, dir * .5f + paume * .7f + (doigts[4].position - doigts[0].position).normalized * .5f) * doigts[6].rotation;
        ferme = System.Array.ConvertAll(doigts, x => x.localRotation); for (int i = 0; i < 8; i++) doigts[i].localRotation = avant[i]; prise = main.InverseTransformPoint(main.position + long_ * .92f + paume * (long_.magnitude * .38f));
    }
    void OnDisable() => Shader.SetGlobalFloat(SANS, 0);

    // ------------------------------------------------------------------ what happens
    public void Commencer(Ecorce e) { niv = Partie.Palier(6); foreach (var m in chaine) m.e.lie = false; chaine.Clear(); proie = e; suivant = null; pareil = null; t = 0; tir = fin = -1; vol = .2f; cote = Random.value < .5f ? -1 : 1; System.Array.Fill(libre, -1); Shader.SetGlobalFloat(SANS, 1); var pm = paillettes.main; pm.gravityModifier = .5f * Ech; Briller(cou.position, Vector3.zero, 14, .25f); sorts.Gester(Sorts.CLAQUE, 0); }
    public void Avancer(float dt)
    {
        if (dt <= 0 || !Actif) return; float t0 = t; t += dt; if (fin >= 0) { fin += dt; if (fin > 1.6f || !vu && fin > .1f) Ranger(); return; }
        foreach (var m in chaine) { m.pris += dt; if (m.mort >= 0) m.mort += dt; else if (!m.e.lie) m.mort = 0; else m.p = m.e.Buste; }
        if (chaine.Count == 0) { if (!proie.Vivant) { Lacher(); return; } but = proie.Buste; if (t0 < ARME && t >= ARME) { vol = Mathf.Clamp(Vector3.Distance(main.position, but) / (62 * Ech), .12f, .22f); orc.sons.Balancer(); } }
        else but = chaine[0].p; sorts.Vers(but);
        if (pareil != null) { if (tir >= 0) { tir += dt; Tirer(dt); } Courir(dt); return; }
        if (tir < 0) Lier(); else { tir += dt; Tirer(dt); if (tir > TIRE + TENUE || !chaine.Exists(m => m.mort < .3f)) Lacher(); }
    }
    /// The crack, then the thread that jumps from one to the next, ever faster.
    void Lier()
    {
        if (chaine.Count == 0) { if (t >= ARME + vol) Nouer(proie); return; }
        foreach (var m in chaine) if (m.mort < 0) m.e.Saisir(.3f); if (t < prochain) return; if (!suivant) { Partir(); return; } if (suivant.Vivant && !suivant.lie) Nouer(suivant); else Viser(chaine[^1].p);
    }
    void Jouer(int i, Vector3 p, Quaternion r, float taille = 1) => Effet.Lancer(d.liens[i], 0, p, r, taille * Ech);
    void Nouer(Ecorce e)
    {
        var m = new Maillon { e = e, p = e.Buste }; Vector3 de = chaine.Count > 0 ? chaine[^1].p : main.position, v = Vector3.ProjectOnPlane(m.p - de, Vector3.up); bool premier = chaine.Count == 0; chaine.Add(m); e.lie = true; e.faible = Partie.En && niv > 2 ? 1.5f : 1; e.Saisir(.5f); e.Sursauter(premier ? -v : v, premier ? 1.5f : .9f);
        Jouer(premier ? 1 : 0, m.p, Quaternion.LookRotation(v + Vector3.up * .01f)); if (premier) { orc.sons.Claquer(); Arene.I.Percuter(m.p, .022f); Arene.I.Secouer(4, 9); Arene.I.Ralentir(.45f, .12f); } else orc.sons.Nouer(chaine.Count); Viser(m.p);
    }
    /// The closest one that is still free, or nobody: then he pulls. They stand as far apart whatever his size.
    void Viser(Vector3 p)
    {
        suivant = null; float n = SAUT * Mathf.Max(Ech, .6f); if (chaine.Count < (niv > 1 ? MAX : 3)) foreach (var e in Ecorce.Tous) if (e.Vivant && !e.lie) { float l = Vector3.Distance(e.Buste, p); if (l < n) { n = l; suivant = e; } }
        depart = t; prochain = t + (suivant ? Mathf.Max(.036f, .080f - .008f * chaine.Count) : TENSION);
    }
    /// The pull. Each one gets the free place closest to its own bearing, and goes there in polar coordinates: one that stood behind him swings around him instead of going through him.
    void Partir()
    {
        tir = 0; Vector3 ici = orc.transform.position; var reste = chaine.FindAll(m => m.mort < 0); foreach (var m in reste) { var x = m.e.transform.position - ici; m.angle = Mathf.DeltaAngle(orc.cap, Mathf.Atan2(x.x, x.z) * Mathf.Rad2Deg); m.rayon = new Vector2(x.x, x.z).magnitude; m.trace = m.rayon; }
        reste.Sort((a, b) => a.rayon.CompareTo(b.rayon)); for (int i = 0; i < reste.Count; i++) reste[i].delai = .018f * i;
        for (int k = 0, n = reste.Count; k < n; k++) { Maillon best = null; float e = 1e9f; foreach (var m in reste) { float a = Mathf.Abs(Mathf.DeltaAngle(m.angle, PLACES[k].x)); if (a < e) { e = a; best = m; } } best.place = k; reste.Remove(best); best.saut = Sauter(best, ici); }
        orc.sons.Tirer(); sorts.Gester(Sorts.TIRER, 0); sorts.Vers(but); Arene.I.Ralentir(.40f, .14f); Arene.I.Secouer(26, 38); Arene.I.Percuter(ici + Vector3.up * (1.4f * Ech), .040f); Jouer(2, ici, orc.transform.rotation, 1.7f);
    }
    /// How high it is thrown: just off the floor, over the rocks on its way.
    float Sauter(Maillon m, Vector3 ici)
    {
        float h = .30f; Vector3 a = m.e.transform.position, b = Place(m, ici, 1), ab = b - a; foreach (var r in Arene.I.Rochers) { var c = new Vector3(r.x, 0, r.y); float u = Mathf.Clamp01(Vector3.Dot(c - a, ab) / Mathf.Max(ab.sqrMagnitude, .01f)); if (Vector3.Distance(a + ab * u, c) < r.z + .3f) h = Mathf.Max(h, Mathf.Min(r.z * 1.2f, 2.4f)); } return h;
    }
    Vector3 Place(Maillon m, Vector3 ici, float k)
    {
        var P = PLACES[m.place]; Vector3 p = ici + Quaternion.Euler(0, orc.cap + m.angle + Mathf.DeltaAngle(m.angle, P.x) * k, 0) * Vector3.forward * Mathf.Lerp(m.rayon, P.y * Ech, k);
        if (k > .8f) foreach (var r in Arene.I.Rochers) { var x = new Vector3(p.x - r.x, 0, p.z - r.y); float l = x.magnitude; if (l < r.z + .4f) p += x / Mathf.Max(l, .01f) * (r.z + .4f - l); } return p;      // nobody lands in a rock
    }
    void Tirer(float dt)
    {
        Vector3 ici = orc.transform.position; foreach (var m in chaine)
        {
            if (m.mort >= 0) continue; float u = Mathf.Clamp01((tir - m.delai) / TIRE);
            if (m.arrive) { var x = m.e.transform.position - ici; float l = x.magnitude; if (l > LAISSE * Ech) m.e.Trainer(ici + x * (LAISSE * Ech / l), Mathf.Clamp01(orc.Vitesse.magnitude / 9), 0); continue; }      // he walks away: they follow on the leash
            float k = Mathf.Lerp(Mathf.SmoothStep(0, 1, u), 1 - Mathf.Pow(1 - u, 3), .6f), r = Mathf.Lerp(m.rayon, PLACES[m.place].y * Ech, k); m.e.Trainer(Place(m, ici, k), Mathf.Clamp01(u * 9) * Mathf.Clamp01((1 - u) * 2.2f) + .01f, m.saut * 4 * k * (1 - k)); m.p = m.e.Buste;
            for (; m.trace > r; m.trace -= 1.7f * Ech) Jouer(2, m.e.transform.position, orc.transform.rotation);
            if (u >= 1) { m.arrive = true; m.e.Saisir(1.7f); m.e.Sursauter(m.e.transform.position - ici, .7f); Jouer(2, m.e.transform.position, orc.transform.rotation, 1.3f); orc.sons.Poser(m.place); }
        }
    }
    /// Called by a linked monster about to die. The first one starts the run and dies now. True: this one waits for its turn. f: the death of the others, g: what can be got ready for it a few pictures before.
    public bool Retenir(Ecorce e, System.Action<Ecorce> f, System.Action<Ecorce> g)
    {
        if (pareil != null) return true; if (niv < 3) return false; foyer = chaine.FindIndex(m => m.e == e); if (foyer < 0) return false; pareil = f; avant = g; coupe = 0; suivant = null; Trancher(foyer); return false;
    }
    /// Level III, a blow that e survives: the others take it too, once, even if the blade meets five of them on its way. Those it kills leave the thread first, or their death would run back along it.
    public void Partager(Ecorce e, float force)
    {
        if (partage || niv < 3 || pareil != null || Time.time < relache) return; partage = true; relache = Time.time + .15f; foreach (var m in chaine) if (m.mort < 0 && m.e != e) { if (m.e.Tombe(force)) m.e.lie = false; Jouer(0, m.p, Quaternion.LookRotation(Vector3.ProjectOnPlane(m.p - e.Buste, Vector3.up) + Vector3.up * .01f)); m.e.Souffler(e.Buste, force); } orc.sons.Nouer(chaine.Count); partage = false;
    }
    void Trancher(int i)
    {
        var m = chaine[i]; m.p = m.e.Buste; m.mort = 0; m.passe = true; m.e.lie = false; int reste = chaine.FindAll(x => x.mort < 0).Count; float gros = reste == 0 && chaine.Count > 2 ? 1.7f : .75f + .06f * (chaine.Count - reste); Jouer(3, m.p, Quaternion.LookRotation(Vector3.ProjectOnPlane(m.p - orc.transform.position, Vector3.up) + Vector3.up * .01f), gros); if (gros > 1.6f) { Arene.I.Ralentir(.35f, .10f); Arene.I.Secouer(18, 30); } orc.sons.Egrener(chaine.Count - reste - 1, Mathf.Abs(i - foyer), gros > 1.6f); Arene.I.Percuter(m.p, .02f);
    }
    /// The cut runs both ways along the thread, one monster per picture at most.
    void Courir(float dt)
    {
        coupe += dt; int k = Proche(false); if (avant != null) { int a = Proche(true); if (a >= 0 && coupe > Rang(Mathf.Abs(a - foyer)) - .09f) { chaine[a].pret = true; avant(chaine[a].e); } }
        if (k < 0) { if (coupe <= Rang(chaine.Count) + .12f) return; if (!chaine.Exists(m => m.mort < 0)) { Lacher(); return; } pareil = avant = null; foreach (var m in chaine) m.passe = m.pret = false; return; } int n = Mathf.Abs(k - foyer); if (coupe < Rang(n) || !chaine[k].e.Pret && coupe < Rang(n) + .15f) return; var e = chaine[k].e; Trancher(k); pareil(e); if (!e.Perdu) { chaine[k].mort = -1; e.lie = true; }      // a big one holds: it stays tied
    }
    /// The living one closest to where the cut started, among those not ready yet if asked.
    int Proche(bool neuf) { int k = -1; for (int i = 0; i < chaine.Count; i++) if (chaine[i].mort < 0 && !chaine[i].passe && !(neuf && chaine[i].pret) && (k < 0 || Mathf.Abs(i - foyer) < Mathf.Abs(k - foyer))) k = i; return k; }
    static float Rang(int n) => .062f * n - .0025f * n * n;
    public void Rompre() { if (Actif && fin < 0) Lacher(); }
    void Lacher() { orc.sons.Rentrer(); fin = 0; suivant = null; foreach (var m in chaine) { m.e.lie = false; m.e.faible = 1; } for (int i = 0; i < NB; i++) if (libre[i] < 0 && perles[i].localScale.x > .01f) Liberer(i, Random.insideUnitSphere * 1.2f + Vector3.up * Random.Range(.5f, 2.5f)); }
    void Ranger() { t = 99; chaine.Clear(); peau.enabled = ruban.enabled = lampe.enabled = false; Shader.SetGlobalFloat(SANS, 0); }

    // ------------------------------------------------------------------ the beads
    Transform[] perles; SkinnedMeshRenderer peau; readonly float[] libre = new float[NB]; readonly Vector3[] vit = new Vector3[NB]; ParticleSystem paillettes; static readonly int SANS = Shader.PropertyToID("_SansCollier");
    void Enfiler()
    {
        var g = new GameObject("Perles"); perles = new Transform[NB]; for (int i = 0; i < NB; i++) { perles[i] = new GameObject("Perle").transform; perles[i].SetParent(g.transform, false); perles[i].localScale = Vector3.zero; }
        var c = new CombineInstance[NB]; for (int i = 0; i < NB; i++) c[i] = new() { mesh = d.perle, transform = Matrix4x4.identity }; var m = new Mesh { name = "Perles", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; m.CombineMeshes(c); int n = d.perle.vertexCount; var w = new BoneWeight[n * NB]; for (int i = 0; i < w.Length; i++) w[i] = new() { boneIndex0 = i / n, weight0 = 1 }; m.boneWeights = w; var b = new Matrix4x4[NB]; System.Array.Fill(b, Matrix4x4.identity); m.bindposes = b;
        peau = g.AddComponent<SkinnedMeshRenderer>(); peau.sharedMesh = m; peau.bones = perles; peau.sharedMaterial = d.matPerle; peau.quality = SkinQuality.Bone1; peau.localBounds = new Bounds(Vector3.zero, Vector3.one * 80); peau.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; System.Array.Fill(libre, -1);
    }
    void Mettre(int i, Vector3 p, Vector3 vers, float taille) { perles[i].SetPositionAndRotation(p, vers.sqrMagnitude > 1e-6f ? Quaternion.LookRotation(vers) : Quaternion.identity); perles[i].localScale = Vector3.one * (taille * Ech); }
    void Liberer(int i, Vector3 v) { libre[i] = 0; vit[i] = v * Ech; }
    /// Glints of gold that fall.
    void Briller(Vector3 p, Vector3 v, int nb, float ecart = .08f)
    {
        var e = new ParticleSystem.EmitParams(); for (int i = 0; i < nb; i++) { e.position = p + Random.insideUnitSphere * (ecart * Ech); e.velocity = v + Random.insideUnitSphere * (1.1f * Ech); float x = Random.Range(.012f, .034f) * Ech; e.startSize3D = new Vector3(x, x, 1); e.startLifetime = Random.Range(.25f, .8f); paillettes.Emit(e, 1); }
    }
    /// Loose beads fall, bounce, then fly home to his neck.
    void Voler(int i, float dt)
    {
        float a = libre[i] += dt; if (a > 90) return; Vector3 p = perles[i].position, chez = cou.position; float rappel = .22f + .30f * Mathf.Repeat(i * .618f, 1); if (a < rappel) vit[i].y -= 15 * Ech * dt; else { vit[i] = Vector3.Lerp(vit[i], (chez - p).normalized * ((9 + 60 * (a - rappel)) * Ech), 1 - Mathf.Exp(-dt * 12)); if (Random.value < dt * 16) Briller(p, vit[i] * .1f, 1, .02f); }
        p += vit[i] * dt; if (p.y < .06f * Ech && !Acte1.Vide(p)) { p.y = .06f * Ech; vit[i] = new Vector3(vit[i].x * .7f, Mathf.Abs(vit[i].y) * .45f, vit[i].z * .7f); } if ((chez - p).sqrMagnitude < .12f * Ech * Ech || a > 1.4f) { libre[i] = 99; perles[i].localScale = Vector3.zero; return; }
        perles[i].SetPositionAndRotation(p, Quaternion.AngleAxis(700 * dt, new Vector3(vit[i].z, .1f, -vit[i].x).normalized) * perles[i].rotation);
    }

    // ------------------------------------------------------------------ the thread: one ribbon that faces the camera, pieces separated by points without width
    const int PF = 60, PL = 20, PC = 18, PTS = (PF + 2) + (MAX - 1) * (PL + 2) + MAX * (PC + 2); readonly Vector3[] v = new Vector3[2 * PTS], n = new Vector3[2 * PTS]; readonly Vector4[] u = new Vector4[2 * PTS]; Mesh fil; MeshRenderer ruban; int np; MaterialPropertyBlock bloc; static readonly int T = Shader.PropertyToID("_T"), C1 = Shader.PropertyToID("_C1"); float defile;
    void Tisser()
    {
        var q = new int[6 * (PTS - 1)]; for (int i = 0, k = 0; i < PTS - 1; i++) { int a = 2 * i; q[k++] = a; q[k++] = a + 2; q[k++] = a + 1; q[k++] = a + 1; q[k++] = a + 2; q[k++] = a + 3; }
        fil = new Mesh { name = "Fil d'or", vertices = v, triangles = q, bounds = new Bounds(Vector3.zero, Vector3.one * 200) }; fil.MarkDynamic(); ruban = Tornade.Objet("Fil d'or", fil, d.fil, 320); bloc = new();
    }
    void Point(Vector3 p, Vector3 tg, float m, float force, float large) { if (np >= PTS) return; int i = 2 * np++; v[i] = v[i + 1] = p; n[i] = n[i + 1] = tg; u[i] = new(m, -1, force, large); u[i + 1] = new(m, 1, force, large); }
    /// A piece of thread through nb points of the curve f, s from 0 to 1. m0: length from the hand, so that the light runs from one piece to the next.
    float Coudre(System.Func<float, Vector3> f, int nb, float m0, float force, float large)
    {
        Vector3 a = f(0); Point(a, Vector3.up, m0, 0, 0); for (int i = 0; i < nb; i++) { float s = i / (nb - 1f); Vector3 p = f(s), b = f(Mathf.Min(s + .5f / nb, 1)), c = f(Mathf.Max(s - .5f / nb, 0)); m0 += Vector3.Distance(p, a) / Ech; a = p; Point(p, (b - c).normalized, m0, force * Mathf.Min(1, Mathf.Min(i, nb - 1 - i) / 2.5f), large); } Point(a, Vector3.up, m0, 0, 0); return m0;
    }
    /// Between two places: tight, it hums after every jerk (age); loose, it hangs (mou).
    Vector3 Tendre(Vector3 a, Vector3 b, float s, float age, float mou, float g)
    {
        Vector3 x = b - a; float l = x.magnitude, e = Mathf.Sin(s * Mathf.PI), vib = Mathf.Exp(-age * 7) * Mathf.Min(l * .07f, .45f * Ech); var c = Vector3.Cross(Vector3.up, x).normalized; var p = a + x * s + c * (vib * e * Mathf.Sin(s * 9.4f + g) * Mathf.Cos(age * 62)) + Vector3.up * (vib * e * .7f * Mathf.Sin(s * 6.3f + g * 2) * Mathf.Sin(age * 55) - mou * e * (l * .16f + .03f * Ech * Mathf.Sin(Time.time * 5 + g)));
        p.y = Mathf.Max(p.y, .06f * Ech); return p;
    }
    /// The whip in the air. A real one is a loop that runs from the hand to the tip and speeds up as it shrinks: what it has passed is straight, the rest still trails behind, above. a: length from the hand.
    Vector3 Claquer(float a, Vector3 h, Vector3 b, float q, float traine)
    {
        Vector3 x = b - h; float D = x.magnitude, av = D / Ech * q, r = Mathf.Lerp(.95f, .14f, q), tour = Mathf.PI * r; x /= D; var c = Vector3.Cross(Vector3.up, x).normalized; var haut = (Vector3.up + c * (.45f * cote)).normalized;
        if (a < av) return h + (x * a + haut * (.10f * Mathf.Sin(a * 2.2f - t * 40) * Mathf.Sin(Mathf.PI * a / Mathf.Max(av, .1f)) * (1 - q))) * Ech; a -= av; if (a < tour) { float o = a / r; return h + (x * (av + r * Mathf.Sin(o)) + haut * (r * (1 - Mathf.Cos(o)))) * Ech; } a -= tour;
        return h + (x * (av - a * .92f) + haut * (2 * r + a * .22f + .16f * a * Mathf.Sin(a * 1.9f - t * 34)) + c * (.12f * a * Mathf.Sin(a * 1.4f - t * 27))) * Ech;
    }
    const float D0 = .165f, G = .036f; static float Rangee(float j) => D0 / G * (Mathf.Exp(G * j) - 1);       // beads touch in the hand, then leave more and more thread bare

    // ------------------------------------------------------------------ picture
    public void Dessiner(float dt)
    {
        if (!Actif) return; poing = Mathf.MoveTowards(poing, fin < 0 ? 1 : 0, dt * 14); for (int i = 0; i < 8; i++) doigts[i].localRotation = Quaternion.Slerp(doigts[i].localRotation, ferme[i], poing); vu = false; peau.enabled = ruban.enabled = true; np = 0; float tendu = tir < 0 ? 0 : tir, mou = tir < 0 ? 0 : Mathf.SmoothStep(0, 1, (tir - TIRE) / .35f), ageTir = tir < 0 ? 9 : tir, m0 = 0; Vector3 h = main.TransformPoint(prise); peau.localBounds = new(h, Vector3.one * 80); fil.bounds = new(h, Vector3.one * 200); var lum = Vector3.zero; float eclat = 0;
        if (fin < 0)
        {
            bool pris = chaine.Count > 0; float q = pris ? 1 : Mathf.Pow(Mathf.Clamp01((t - ARME) / vol), 1.7f), traine = Mathf.Min(3.2f, Vector3.Distance(h, but) / Ech) * Mathf.SmoothStep(0, 1, t / ARME) * (1 - q), L; System.Func<float, Vector3> F; bool mort0 = pris && chaine[0].mort >= 0; Vector3 b = pris ? chaine[0].p : but;
            if (pris) { float age = Mathf.Min(chaine[0].pris, ageTir); L = Vector3.Distance(h, b) / Ech; F = a => Tendre(h, b, a / L, age, mou, 0); } else { L = Vector3.Distance(h, b) / Ech * q + Mathf.PI * Mathf.Lerp(.95f, .14f, q) + traine; F = a => Claquer(a, h, b, q, traine); }
            defile = Mathf.Repeat(defile + dt * (tir is >= 0 and < TIRE ? 34 : pris ? 1.5f : 0), 1); float f0 = mort0 ? Mathf.Exp(-chaine[0].mort * 9) : 1; m0 = Coudre(s => F(s * L), PF, 0, f0, .34f);
            for (int i = 0; i < FOUET; i++) { if (libre[i] >= 0) continue; if (mort0) { if (perles[i].localScale.x > .01f) Liberer(i, Random.insideUnitSphere * 2 + Vector3.up * Random.Range(0, 2f)); else libre[i] = 99; continue; } float a = Rangee(i + 1 - defile); if (a > L) { perles[i].localScale = Vector3.zero; continue; } var p = F(a); Mettre(i, p, F(Mathf.Min(a + .05f, L)) - F(Mathf.Max(a - .05f, 0)), Mathf.Lerp(1.45f, .85f, a / 9)); }
            lum = pris ? b : F(L); eclat = 1; if (!pris && t > ARME) Briller(F(L), Vector3.zero, 3);
            for (int k = 0; k < MAX; k++)
            {
                bool la = k < chaine.Count; if (k < MAX - 1)                             // from this one to the next, or to the one the thread is running to
                {
                    bool deux = k + 1 < chaine.Count, court = la && !deux && suivant && k == chaine.Count - 1; int i0 = FOUET + k * ENTRE;
                    if (deux || court)
                    {
                        var A = chaine[k]; var B = deux ? chaine[k + 1] : null; Vector3 pa = A.p, pb = deux ? B.p : suivant.Buste; float w = deux ? 1 : Mathf.Clamp01((t - depart) / (prochain - depart)), age = Mathf.Min(deux ? B.pris : 0, ageTir), l = Vector3.Distance(pa, pb) / Ech, g = k * 1.7f; bool casse = A.mort >= 0 || deux && B.mort >= 0; float bosse = (1 - w) * l * Ech * .20f * (k % 2 * 2 - 1); var x = Vector3.Cross(Vector3.up, pb - pa).normalized;
                        Vector3 f(float s) { float o = s * w; return Tendre(pa, pb, o, age, mou, g) + (x + Vector3.up * .6f) * (bosse * Mathf.Sin(o * Mathf.PI)); } float force = casse ? Mathf.Exp(-Mathf.Max(A.mort, deux ? B.mort : 0) * 10) : 1; m0 = Coudre(f, PL, m0, force, .30f); if (court) { Briller(f(1), Vector3.zero, 2); lum = f(1); }
                        for (int i = 0; i < ENTRE; i++) { int j = i0 + i; if (libre[j] >= 0) continue; if (casse) { if (perles[j].localScale.x > .01f) Liberer(j, Random.insideUnitSphere * 3 + Vector3.up * Random.Range(1, 3.5f)); else libre[j] = 99; continue; } float s = i < ENTRE / 2 ? (.50f + .125f * i) / l : 1 - (.50f + .125f * (i - ENTRE / 2)) / l; if (s > w || l < 1.6f && i % 3 > 0) { perles[j].localScale = Vector3.zero; continue; } var p = f(s / w); Mettre(j, p, pb - pa, .95f); }
                    }
                }
                if (!la) continue; var M = chaine[k]; int c0 = FOUET + (MAX - 1) * ENTRE + k * COLLIER; float serre = 1 - Mathf.Exp(-M.pris * 22), ray = Mathf.Lerp(1.1f, .40f, serre) * M.e.Ech; var R = Quaternion.AngleAxis(M.pris * (30 + 900 * (1 - serre)), Vector3.up) * Quaternion.AngleAxis(16, Vector3.right);
                Vector3 C(float s) { float o = s * 2 * Mathf.PI; return M.p + R * new Vector3(Mathf.Cos(o) * ray, .05f * Mathf.Sin(o * 2 + k), Mathf.Sin(o) * ray); }                     // his necklace, around its chest
                if (M.mort < 0) Coudre(C, PC, m0, .7f, .10f); for (int i = 0; i < COLLIER; i++) { int j = c0 + i; if (libre[j] >= 0) continue; float s = i / (float)COLLIER; if (M.mort >= 0) { Liberer(j, (C(s) - M.p) * Random.Range(5f, 13f) + Vector3.up * Random.Range(1f, 5f)); continue; } Mettre(j, C(s), C(s + .02f) - C(s), 1.05f); }
            }
            if (Suite) { int nb = 0; lum = Vector3.zero; foreach (var m in chaine) if (m.mort is >= 0 and < .09f) { lum += m.p; nb++; } lum = nb > 0 ? lum / nb : h; eclat = nb > 0 ? 1.4f : 0; } else if (tir > 0) { lum = Vector3.zero; foreach (var m in chaine) lum += m.p / chaine.Count; lum = Vector3.Lerp(lum, h, .45f); eclat = .6f; }
        }
        for (int i = 0; i < NB; i++) if (libre[i] >= 0 && libre[i] < 90) { vu = true; Voler(i, dt); } if (fin >= 0 && !vu && Shader.GetGlobalFloat(SANS) > 0) { Shader.SetGlobalFloat(SANS, 0); Briller(cou.position, Vector3.zero, 24, .28f); }
        for (int i = np; i < PTS; i++) { v[2 * i] = v[2 * i + 1] = Vector3.zero; u[2 * i] = u[2 * i + 1] = Vector4.zero; } fil.SetVertices(v); fil.SetNormals(n); fil.SetUVs(0, u);
        float onde = pareil != null && fin < 0 ? coupe : -1, mf = 0; if (onde >= 0) { mf = Vector3.Distance(h, chaine[0].p); for (int k = 1; k <= foyer; k++) mf += Vector3.Distance(chaine[k - 1].p, chaine[k].p); mf /= Ech; }
        bloc.SetFloat(T, tir is >= 0 and < TIRE ? -t * 2.4f : t); bloc.SetVector(C1, new(mf - onde * 26, mf + onde * 26, onde >= 0 ? 1 : 0, 0)); ruban.SetPropertyBlock(bloc);
        lampe.enabled = eclat > 0; if (eclat > 0) { lampe.transform.position = lum + Vector3.up * (.3f * Ech); lampe.range = 8 * Ech; lampe.intensity = 5 * Ech * Ech * eclat * (.8f + .4f * Mathf.PerlinNoise(Time.time * 12, 5)); }
    }
}
