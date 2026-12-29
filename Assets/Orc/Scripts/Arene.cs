using UnityEngine;
using UnityEngine.Rendering.Universal;

/// Camera, lights and screen effects around the fight, on the same curves as the Blender render.
[DefaultExecutionOrder(100)] public class Arene : MonoBehaviour
{
    public static Arene I;
    public Donnees donnees; public Camera cam; public Transform cible; public Light[] studio; public Renderer[] decor; public ParticleSystem poussieres;
    [Tooltip("Caméra du jeu : distance (molette), inclinaison (clic droit), champ vertical.")] public float distance = 9, inclinaison = 16, champJeu = 50; const float PRES = 2, LOIN = 28;
    /// Framing of the video, for the comparisons.
    [System.NonSerialized] public float distanceVideo = 13.6f;
    public Vector3 recul = new(-.6303f, .5299f, .5673f);   // direction from the target to the camera
    [Range(10, Ecorce.MAX), Tooltip("Monstres présents en même temps : chaque mort est remplacé. En jeu : touches B et N.")] public int monstres = 10; Ecorce[] horde;
    [System.NonSerialized] public Effet slam; [System.NonSerialized] public Vector3? viseeFixe;
    /// The guardian of the gate is ten metres tall. The camera stays the player's, as everywhere; key C, or Options, gives another one to compare: that far behind the orc and looking that high. It hardly rises with the spells then: it has no need to, and would see over the edge of the world.
    const float RECUL = 15, VISE = 5.4f; float geant, geantVit;
    float epaule, epauleVit, secV = 1e9f, secFin, zoomVu, zoomVit; Vector3 point, vit; Color fond; float champ; Quaternion[] poses; static readonly int ECRAN = Shader.PropertyToID("_ChocEcran"), ORC = Shader.PropertyToID("_OrcVue"), FEU = Shader.PropertyToID("_BrumeFeu"), SOUFFLE = Shader.PropertyToID("_BrumeSouffle"), BRUME = Shader.PropertyToID("_BrumeForce"), TAILLE = Shader.PropertyToID("_OrcT");
    Light lune; Color teinteStudio; bool enVideo = true; Sillage sillage;
    int rodeurs; public Ecorce UnRodeur => System.Array.Find(horde, e => e.rodeur);
    void Awake()
    {
        I = this; cam.GetUniversalAdditionalCameraData().dithering = true; fond = cam.backgroundColor; champ = cam.fieldOfView; point = cible.position; zoomVu = distance;
        poses = System.Array.ConvertAll(studio, l => l.transform.rotation); lune = RenderSettings.sun; teinteStudio = lune.color;
        sillage = new Sillage(poussieres); Semer(); for (int i = Ecorce.Tous.Count; i < Ecorce.MAX; i++) Instantiate(Ecorce.Tous[0], Ecorce.Tous[0].transform.parent); var ro = Acte1.Voulu ? Resources.Load<Ecorce>("Acte1/Rodeur") : null; if (ro) for (int i = 0; i < 8; i++) Instantiate(ro, Ecorce.Tous[0].transform.parent); horde = Ecorce.Tous.ToArray(); Peupler(monstres);
    }
    /// After every other Update: the husks have moved, their poses are worked out all at once, then those that were hit fall apart.
    void Update() { Ecorce.Animer(); Ecorce.Achever(); }
    /// Changes how many monsters there are at the same time. The ones too many leave at once, those still in the mist first, then the furthest.
    /// r: how many of them are prowlers; none given, as many as before.
    public void Peupler(int n, int r = -1)
    {
        monstres = Mathf.Clamp(n, 10, Ecorce.MAX); if (r >= 0) rodeurs = r; float Loin(Ecorce e) => e.Debout ? Vector3.Distance(e.transform.position, cible.position) : 99;
        foreach (bool quatre in new[] { true, false })
        {
            int veut = quatre ? rodeurs : monstres - rodeurs, y = Ecorce.Tous.FindAll(e => e.rodeur == quatre).Count; for (; y > veut; y--) { Ecorce x = null; foreach (var e in Ecorce.Tous) if (e.rodeur == quatre && (!x || Loin(e) >= Loin(x))) x = e; x.gameObject.SetActive(false); }
            foreach (var e in horde) if (y < veut && e.rodeur == quatre && !e.gameObject.activeSelf) { e.gameObject.SetActive(true); y++; }
        }
        Ecorce.Etaler();
        Affiner();
    }
    /// The more they are, the sooner the far ones lose triangles; at ten nothing changes, unless the player asks for less.
    public void Affiner() { foreach (var e in Ecorce.Tous) e.peau.meshLodSelectionBias = Mathf.Log(monstres / 10f, 4) + Options.Monstres; }
    /// While the game stands still: what is drawn by its number, and would be gone from the next picture.
    public void Redessiner() { nature.Etaler(); if (Acte1_Ramures.I) Acte1_Ramures.I.Dessiner(); }

    // ------------------------------------------------------------------ endless ground
    const float MAILLE = 64; Transform[] sol; int rocs; Nature nature; public Vector3[] Rochers { get; private set; }   // the ground repeats every 64 m, much further than the mist lets see; rocks, then trunks: x, z, radius
    /// The copy of p closest to c, in a world that repeats.
    public static Vector3 Replier(Vector3 p, Vector3 c, float maille) => new(p.x + maille * Mathf.Round((c.x - p.x) / maille), p.y, p.z + maille * Mathf.Round((c.z - p.z) / maille));
    /// More rocks around those of the video, always the same ones.
    void Semer()
    {
        var L = new System.Collections.Generic.List<Renderer>(decor); var h = new System.Random(5578); float Alea(float a, float b) => a + (b - a) * (float)h.NextDouble();
        for (int i = 0; i < 60; i++)
        {
            Vector3 p; do p = new(Alea(-MAILLE / 2, MAILLE / 2), 0, Alea(-MAILLE / 2, MAILLE / 2)); while (p.magnitude < 12);
            var r = Instantiate(decor[1 + i % (decor.Length - 1)], transform); float e = i % 5 == 0 ? Alea(2, 2.8f) : Alea(.7f, 1.7f); p.y = r.transform.position.y * e; r.transform.SetPositionAndRotation(p, Quaternion.Euler(0, Alea(0, 360), 0) * r.transform.rotation); r.transform.localScale *= e; L.Add(r);
        }
        // dead roots, half of them from under a rock, and skulls of husks against the rocks: nobody walks there
        rocs = L.Count - 1; Renderer Jeter(Mesh m, Material x) { var g = new GameObject(m.name); g.transform.SetParent(transform); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = x; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; L.Add(r); return r; }
        for (int i = 0; i < 36; i++) { var p = i % 2 == 0 ? L[1 + h.Next(rocs)].bounds.center : new(Alea(-MAILLE / 2, MAILLE / 2), 0, Alea(-MAILLE / 2, MAILLE / 2)); p.y = 0; var t = Jeter(donnees.racines[i / 2 % donnees.racines.Length], donnees.bois).transform; t.SetPositionAndRotation(p, Quaternion.Euler(0, Alea(0, 360), 0)); t.localScale = Vector3.one * Alea(.85f, 1.3f); }
        for (int i = 0; i < 16; i++)
        {
            var b = L[1 + h.Next(rocs)].bounds; var t = Jeter(donnees.crane, donnees.os).transform; float a = Alea(0, 360); var q = Quaternion.Euler(Alea(-8, 24), Alea(0, 360), i % 3 == 0 ? Alea(-12, 12) : Alea(60, 105) * (i % 2 * 2 - 1)); float bas = 9; foreach (var v in donnees.crane.vertices) bas = Mathf.Min(bas, (q * v).y);
            t.SetPositionAndRotation(new Vector3(b.center.x, -bas - .11f, b.center.z) + Quaternion.Euler(0, a, 0) * Vector3.forward * (Mathf.Max(b.extents.x, b.extents.z) + .18f), q);
        }
        decor = L.ToArray(); sol = System.Array.ConvertAll(decor, r => r.transform); var porte = Resources.Load<Porte>("Porte"); if (porte && Acte1.Voulu) new GameObject("Acte 1").AddComponent<Acte1>(); if (porte) porte = Instantiate(porte); nature = gameObject.AddComponent<Nature>(); nature.Planter(this, rocs); piliers = porte ? System.Array.ConvertAll(porte.piliers, p => new Vector3(p.transform.position.x, p.transform.position.z, Porte.PILIER)) : new Vector3[0]; Rochers = new Vector3[rocs]; for (int i = 1; i < decor.Length; i++) decor[i].gameObject.SetActive(Libre(i, sol[i].position)); for (int i = 0; i < rocs; i++) Cerner(i); Cerner();
    }
    Vector3[] piliers;
    /// All that a husk has to walk around: rocks, trunks, what stands in the places of act 1, pillars of the gate.
    public void Cerner() { var autres = Acte1.I ? Acte1.I.Obstacles : System.Array.Empty<Vector3>(); int n = rocs + nature.Troncs.Length, m = n + autres.Length; if (Rochers.Length != m + piliers.Length) { var l = Rochers; System.Array.Resize(ref l, m + piliers.Length); Rochers = l; } nature.Troncs.CopyTo(Rochers, rocs); autres.CopyTo(Rochers, n); piliers.CopyTo(Rochers, m); }
    /// May this rock, root or skull lie there? On the road of act 1 only what is low, and nothing in the water of the lake.
    bool Libre(int i, Vector3 p) => Porte.Libre(p) && Acte1.Libre(p, i <= rocs ? sol[i].localScale.x + .6f : 0);
    void Cerner(int i) { var b = decor[i + 1].bounds; Rochers[i] = new(b.center.x, b.center.z, decor[i + 1].gameObject.activeSelf ? Mathf.Max(b.extents.x, b.extents.z) : -99); }
    public bool fixe;
    /// Act 1: a floor for the whole act, that has a hole in it and stays where it is.
    public void Paver(Mesh m, Vector3 p, Quaternion q) { fixe = true; decor[0].GetComponent<MeshFilter>().sharedMesh = m; decor[0].forceMeshLod = 0; sol[0].SetPositionAndRotation(p, q); sol[0].localScale = Vector3.one; }
    void Suivre(Vector3 c)
    {
        for (int i = fixe ? 1 : 0; i < sol.Length; i++) { Vector3 p = sol[i].position, q = Replier(p, c, MAILLE); if (q != p) { sol[i].position = q; if (i > 0) sol[i].gameObject.SetActive(Libre(i, q)); if (i > 0 && i <= rocs) Cerner(i - 1); } }
        nature.Troncs.CopyTo(Rochers, rocs);
    }
    void Eclairer(float v, bool video)
    {
        if (video != enVideo)
        {
            // The sky draws the moon at a slope of .36 (Ciel.shader). Keep the fill fixed at its initial game angle.
            var repere = Quaternion.AngleAxis(-Quaternion.LookRotation(-recul).eulerAngles.y, Vector3.up);
            for (int i = 0; i < studio.Length; i++)
            {
                var l = studio[i];
                if (video) l.transform.rotation = poses[i];
                else if (l == lune) l.transform.rotation = Quaternion.Euler(Mathf.Atan(.36f) * Mathf.Rad2Deg, poses[i].eulerAngles.y, 0);
                else l.transform.rotation = repere * poses[i];
            }
            lune.color = video ? teinteStudio : new Color(.75f, .86f, 1);
            enVideo = video;
        }
        for (int i = 0; i < studio.Length; i++)
        {
            float gain = video ? 1 : studio[i] == lune ? 1.85f : .10f;
            studio[i].intensity = Mathf.Max(donnees.studio[i].Lire(v), .01f) * gain / Mathf.PI;      // never quite out: without its moon URP changes the program of everything in sight, and the picture that fell on V 56 took seconds
        }
    }
    public void Zoomer(float crans) { if (crans == 0) return; distance = Mathf.Clamp(distance * Mathf.Pow(.88f, Mathf.Clamp(crans, -3, 3)), PRES, LOIN); if (Acte1.I) Acte1.I.Regarder(); }
    public void Incliner(float degres) => inclinaison = Mathf.Clamp(inclinaison + degres, -20, 80);
    /// Free look around the orc, added to the view from behind: yaw and pitch. Rentrer brings it back behind, by the shortest way.
    public Vector2 Orbite { get; private set; } Vector2 orbiteVit; bool rentre;
    public void Orbiter(Vector2 d) { Orbite = new(Mathf.DeltaAngle(0, Orbite.x + d.x), Mathf.Clamp(inclinaison + Orbite.y - d.y, -20, 80) - inclinaison); orbiteVit = Vector2.zero; rentre = false; }
    public void Rentrer() => rentre = true;
    /// The orc has been put somewhere else: the camera is there at once.
    public void Rejoindre() { point = cible.position; vit = Vector3.zero; zoomVu = distance; Orbite = orbiteVit = Vector2.zero; rentre = false; }
    void OnDisable() { Time.timeScale = 1; Shader.SetGlobalVector(ECRAN, Vector4.zero); sillage.Effacer(); }
    /// Plays the recorded shake between two video frames.
    public void Secouer(float v0, float v1) { secV = v0; secFin = v1; }

    // ------------------------------------------------------------------ weight of the blows
    float rT = 1e9f, rFin = 1, rBas = 1, ampleur, ampVit, large, largeVit, ample, ampleVit, coupForce, tourne, tourneVit; Vector3 coupPoint, cadre, cadreVit;
    /// Slows time down at once, then lets it go back to normal. Never a freeze: it looked like a stutter. Seconds of real time.
    public void Ralentir(float bas, float duree) { if (!Options.Ralentis || rT < rFin && bas >= rBas) return; rT = 0; rFin = duree; rBas = bas; }
    /// Short pull of the picture towards a hit.
    public void Percuter(Vector3 p, float force) { coupPoint = p; coupForce = force * Options.Secousses; }

    void LateUpdate()
    {
        float reel = Time.timeScale > 0 ? Time.deltaTime / Time.timeScale : 0; if (rT < rFin && Time.timeScale > 0) { rT += reel; Time.timeScale = Mathf.Lerp(rBas, 1, Mathf.SmoothStep(0, 1, rT / rFin)); } coupForce = Mathf.MoveTowards(coupForce, 0, reel * .25f);
        float V = slam && slam.gameObject.activeSelf ? slam.V : -1; if (V > 95) V = -1; bool choc = V >= 56 && V < 57 && !Options.Flashs;
        bool video = viseeFixe.HasValue; float G = Orc.I.Base; Suivre(cible.position);
        Eclairer(Mathf.Max(V, 0), video);
        if (video || choc) sillage.Effacer(); else sillage.Avancer(cible.position, Time.deltaTime, Orc.I.vCourse * Orc.I.Allure, G);
        foreach (var r in decor) r.enabled = !choc; cam.backgroundColor = choc ? new Color(1, .914f, .769f) : fond; cam.clearFlags = choc ? CameraClearFlags.SolidColor : CameraClearFlags.Skybox;
        Vector4 feu = Vector4.zero; if (V >= 57) { feu = slam.transform.TransformPoint(donnees.impact); foreach (var p in slam.pistes) if (p.lumiere && p.lumiere.enabled) feu.w = Mathf.Max(feu.w, p.lumiere.intensity * .03f / (G * G)); } if (feu.w <= 0) feu = Orc.I.sorts.Brasier; Shader.SetGlobalVector(FEU, feu); Shader.SetGlobalFloat(BRUME, choc ? 0 : 1);
        float ts = slam && slam.gameObject.activeSelf && slam.V > 57 ? (slam.V - 57) / 30 : 99; Vector3 imp = ts < 90 ? slam.transform.TransformPoint(donnees.impact) : Vector3.zero; var so = new Vector4(imp.x, imp.z, 13 * G * (1 - Mathf.Exp(-ts * 2.1f)), Mathf.Exp(-ts * 1.15f)); if (Orc.I.sorts.Vague(out var vague, ts)) so = vague; Shader.SetGlobalVector(SOUFFLE, so);   // the slam blows the mist away in a ring, then it flows back

        Ecorce.Brumer();

        // the last blow needs room: the camera climbs and steps back while it lasts
        bool tir = !video && Orc.I.veuve && Orc.I.veuve.rayon.Tire; epaule = Mathf.SmoothDamp(epaule, tir ? 1 : 0, ref epauleVit, .34f, 99, reel);      // steps aside and looks across, or the Veuve would hide her own beam
        float loin = !video && V >= 38 && V < 86 ? 1 : tir ? .1f : 0; ampleur = Mathf.SmoothDamp(ampleur, loin, ref ampVit, loin > ampleur ? .30f : .60f, 99, reel);
        // the tornado is five times as tall as him: twice as far, and the view levels out so that it towers over the picture
        float geante = video ? 0 : Orc.I.sorts.tornade.Recul; large = Mathf.SmoothDamp(large, geante, ref largeVit, geante > large ? .32f : .55f, 99, reel); float salve = video ? 0 : Mathf.Max(Orc.I.sorts.salve.Recul, Orc.I.sorts.lien.Recul); ample = Mathf.SmoothDamp(ample, salve, ref ampleVit, salve > ample ? .24f : .50f, 99, reel);      // room for the last crescent of the salvo
        var place = video ? Vector3.zero : Orc.I.sorts.acier.Cadre; cadre = Vector3.SmoothDamp(cadre, place, ref cadreVit, place.x > 0 ? .26f : .50f, 99, reel);                       // the giant steel: seen from right behind, 9 m of blade would only be a line
        tourne = Mathf.SmoothDamp(tourne, video ? 0 : Orc.I.sorts.acier.Lacet, ref tourneVit, place.x > 0 ? .16f : .42f, 999, reel);

        // behind the orc plus the free look, or the exact framing of the video
        if (rentre) Orbite = Vector2.SmoothDamp(Orbite, Vector2.zero, ref orbiteVit, .18f); float lacet = Orc.I.cap + Orbite.x - tourne - 15 * epaule; var cad = video || !Acte1.I ? Vector3.up : Acte1.I.Cadrer(cible.position, reel);
        point = Vector3.SmoothDamp(point, cible.position, ref vit, .07f); zoomVu = Mathf.SmoothDamp(zoomVu, distance, ref zoomVit, .1f); geant = Mathf.SmoothDamp(geant, !video && Options.Reculee && Gardien.Cadre ? 1 : 0, ref geantVit, .9f, 9, reel); float dist = video ? distanceVideo : zoomVu * Mathf.Lerp(G, RECUL / 9, geant) * cad.y * (1 + (.42f * ampleur + .52f * large + .34f * ample + .50f * cadre.x) * (1 - .8f * geant)), sx = 0, sy = 0;
        var q = video ? Quaternion.LookRotation(-recul) : Quaternion.Euler(Mathf.Min(Mathf.Lerp(inclinaison + Orbite.y + cad.x - 10 * geant, 7, .75f * large * (1 - geant)) + (11 * ampleur + 11 * ample + 12 * cadre.x) * (1 - .9f * geant), 80), lacet, 0); var vise = viseeFixe ?? point + Vector3.up * (geant * (VISE - 1.75f * G) + G * (1.75f + cad.z * zoomVu / 9 + 2.3f * large + .15f * ample - .5f * cadre.x)) + Quaternion.Euler(0, lacet, 0) * new Vector3(1.7f * epaule, 0, 1.6f * ampleur + 2.2f * ample) * G + Quaternion.Euler(0, Orc.I.cap, 0) * new Vector3(cadre.y, 0, cadre.z) * G; if (!video) Porte.Cadrer(vise, Mathf.DeltaAngle(0, q.eulerAngles.x), lacet, ref q, ref dist); Vector3 arriere = q * Vector3.back; if (arriere.y < 0) dist = Mathf.Min(dist, (.3f * G - vise.y) / arriere.y);   // slides along the floor instead of going under it
        cam.nearClipPlane = .3f * Mathf.Min(G, 1); Shader.SetGlobalFloat(TAILLE, video ? 1 : Orc.I.Taille); Vector4 orc = cible.position + Vector3.up * (1.2f * G); orc.w = video ? 0 : 1; Shader.SetGlobalVector(ORC, orc);
        if (secV < secFin) { sx = donnees.secx.Lire(secV) * 1.7f * Options.Secousses; sy = donnees.secy.Lire(secV) * 1.7f * Options.Secousses; secV += Time.deltaTime * 30; }
        float f = V < 0 ? 40 : donnees.focale.Lire(V); cam.fieldOfView = 2 * Mathf.Atan(Mathf.Tan((video ? champ : champJeu) * Mathf.Deg2Rad / 2) * 40 / f) * Mathf.Rad2Deg;
        cam.transform.SetPositionAndRotation(vise + arriere * dist, q * Quaternion.Euler(-Mathf.Atan(sy * 36 / f) * Mathf.Rad2Deg, Mathf.Atan(sx * 36 / f) * Mathf.Rad2Deg, 0));

        float zoom = V < 56 ? 0 : V < 57 ? .07f * (V - 56) : Mathf.Max(0, .07f * (1 - (V - 57) / 4)), sep = V < 55 ? 0 : V < 57 ? .012f : Mathf.Max(0, .012f * (1 - (V - 57) / 3)); Vector3 c = V < 0 ? Vector3.zero : cam.WorldToViewportPoint(slam.transform.TransformPoint(donnees.impact + Vector3.up * .4f));
        if (coupForce > zoom) { c = cam.WorldToViewportPoint(coupPoint); zoom = c.z <= 0 ? 0 : coupForce * Mathf.Clamp01(1 - (Mathf.Max(Mathf.Abs(c.x - .5f), Mathf.Abs(c.y - .5f)) - .5f) / .3f); }      // a shock out of sight would smear the whole picture: the farther its centre, the longer the streaks
        Shader.SetGlobalVector(ECRAN, new Vector4(c.x, c.y, zoom, V < 0 ? 0 : sep));
    }
}
