using UnityEngine;

/// The whirlwind of the orc (key 4). A plain turn of the blade; fire runs along the blade, which leaves a crown of flames behind it; the crown stands up into a small whirl; it bursts into a tornado much taller than him, and he stays in the middle: it is his turn that makes it.
/// By level (Partie.Palier): I, the blade only turns, three seconds and a half; II, it burns and the flames stand up into a small whirl; III, the giant.
/// The smoke is one volume, Tornade.shader, drawn by BrumeVolume.cs; the sharp fire is TornadeCoque.shader, on grids bent into shells and crowns; the arcs are Sort.shader (_M_FAUX); what is caught in it goes round with Ecorce.Prendre.
/// Its shape is counted in metres of an orc of full size, then scaled by Ech around his feet; Axe, Rayon and Haut answer in metres of the world.
/// Sorts calls Avancer before the orc takes his pose, Dessiner once it is taken: the trail then starts exactly on the blade.
public class Tornade : MonoBehaviour
{
    /// Seconds: the blade catches fire, the flames rise, the tornado bursts out, he lets go.
    public const float FEU = 1.10f, MONTE = 2.60f, GEANTE = 4.20f, DUREE = 7; static readonly float[] BUTE = { FEU - .05f, GEANTE - .10f, 99 }, DUREES = { 3.5f, 4.8f, DUREE }; int niv = 3; float dure = 99; const float ARRET = .55f, POSE = .16f, PORTEE = 3.35f; const int ARCS = 7, ROCS = 44, DALLES = 14, COQUES = 3, COURONNES = 3;
    float Ech => sorts.Ech; Orc orc; Donnees d; Sorts sorts; Transform corps, main, epaule, epaule2; Vector3 socle; float t = 99, arret = 99, tour, duTour, auTour, vTour, dessus, cycle, secoue; bool pose = true; Vector3 pied, sommet, vSommet; float haut = 1, rBas, rCol, rHaut, force;
    readonly MeshRenderer[] arcs = new MeshRenderer[ARCS]; readonly MeshRenderer[] feux = new MeshRenderer[COQUES + COURONNES]; Transform[] rocs; Vector4[] sort; Vector3[] naissance; float[] age; ParticleSystem braises; Light lampe; MaterialPropertyBlock bloc; Vector3 pointe, bout, talon; float versLame;
    static readonly int PIED = Shader.PropertyToID("_TorPied"), FORME = Shader.PropertyToID("_TorForme"), VENT = Shader.PropertyToID("_TorVent"), BRUME = Shader.PropertyToID("_Tornade"), C1 = Shader.PropertyToID("_C1"), C2 = Shader.PropertyToID("_C2"), FORCE = Shader.PropertyToID("_Force"), CHALEUR = Shader.PropertyToID("_Chaleur"), GRAINE = Shader.PropertyToID("_Graine"), TETE = Shader.PropertyToID("_Tete");

    /// He turns and drifts where the keys say; nothing can claw him, clicks wait.
    public bool Tourne { get; private set; } public float Poids { get; private set; }
    /// 0: a blade that turns. 1: the giant.
    public float P { get; private set; }
    /// How far the fire has run along the blade.
    public float Chaud => Mathf.InverseLerp(FEU, FEU + 1.2f, t) * Poids; public float Allure => Mathf.Lerp(4.4f, 5.4f, P);
    /// What the picture needs: the camera steps back by this much, 0 to 1.
    public float Recul => Tourne || arret < .30f ? Mathf.SmoothStep(0, 1, Mathf.InverseLerp(MONTE, GEANTE + .35f, t)) : 0;
    /// Light in the mist, heat between the slabs (radius, strength).
    public float Lueur => Poids * (.02f * Chaud + .07f * P) + (arret > POSE && arret < 1 ? .13f * Mathf.Exp(-(arret - POSE) * 6) : 0); public Vector2 Foyer => new(Mathf.Lerp(2.4f, 7, P), Mathf.Max(.75f * Chaud, P));
    public float Image { get; private set; }
    /// For the test bench: heights of the hilt and of the tip, and how far the tip reaches.
    public string Lame => $"garde {talon.y:0.00} m, pointe {bout.y:0.00} m a {new Vector2(bout.x, bout.z).magnitude:0.00} m";

    public void Preparer(Orc o, Sorts s, Camera cam)
    {
        orc = o; sorts = s; d = o.donnees; corps = o.animator.transform; socle = corps.localPosition; bloc = new(); var tr = FindAnyObjectByType<Traine>(); main = tr.main; var os = o.animator.GetComponentsInChildren<Transform>(); epaule = System.Array.Find(os, x => x.name == "R_arm_upper"); epaule2 = System.Array.Find(os, x => x.name == "R_arm_twist"); foreach (var x in tr.bords) if (main.TransformVector(x).sqrMagnitude > main.TransformVector(pointe).sqrMagnitude) pointe = x;
        var a = Grille(96, 6); var b = Grille(144, 28); for (int i = 0; i < feux.Length; i++) feux[i] = Objet("Feu de la tornade " + i, b, d.coque, i < COQUES ? 304 + i : 309); for (int i = 0; i < ARCS; i++) arcs[i] = Objet("Arc de la tornade " + i, a, d.faux, 308 + (i == 0 ? 3 : 0));
        lampe = new GameObject("Lumiere de la tornade").AddComponent<Light>(); lampe.type = LightType.Point; lampe.color = new Color(1, .40f, .12f); lampe.enabled = false;
        // slabs torn off the floor, then the rocks of the arena, small. x: angle, y: when it leaves, z: size, w: how far out
        rocs = new Transform[ROCS]; sort = new Vector4[ROCS]; naissance = new Vector3[ROCS]; age = new float[ROCS]; var h = new System.Random(77); float Al(float x, float y) => x + (y - x) * (float)h.NextDouble();
        for (int i = 0; i < ROCS; i++) { var m = Arene.I.decor[1 + i % Arene.I.Rochers.Length]; bool dalle = i < DALLES; var r = dalle ? Objet("Dalle de la tornade", d.dalles[i % d.dalles.Length], d.roche, 0) : Objet("Roc de la tornade", m.GetComponent<MeshFilter>().sharedMesh, m.sharedMaterial, 0); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On; rocs[i] = r.transform; sort[i] = dalle ? new(i * 137.5f, i / (float)DALLES, Al(.8f, 1.5f), Al(.95f, 1.40f)) : new(Al(0, 360), Al(0, 1), Al(.08f, .22f) / Mathf.Max(m.localBounds.size.magnitude, .1f) * 1.7f, Al(.75f, 1.35f)); }
        braises = Sorts.Feu("Braises de la tornade", d.escarbille, 900); var pm = braises.main; pm.simulationSpace = ParticleSystemSimulationSpace.Local; var v = braises.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.Local; v.orbitalX = v.orbitalZ = 0; v.orbitalY = -4.6f; v.x = v.y = v.z = 0; v.radial = .9f; var vue = braises.GetComponent<ParticleSystemRenderer>(); vue.minParticleSize = .0009f; vue.renderMode = ParticleSystemRenderMode.Stretch; vue.lengthScale = 1.6f; vue.velocityScale = .035f;
        // drawn once now, or its first turn would stutter
        t = GEANTE + 1; Tourne = true; P = Poids = 1; pied = sommet = orc.transform.position; Cotes(); Dessiner(.02f); braises.Simulate(.05f, true, false); cam.Render(); braises.Clear(); braises.Play(); Eteindre();
    }
    public static MeshRenderer Objet(string nom, Mesh m, Material x, int rang)
    {
        var g = new GameObject(nom); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = x; r.sortingOrder = rang; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; r.enabled = false; return r;
    }
    /// uv: across the blade, then how far behind it; or height, then angle. The shaders bend it.
    public static Mesh Grille(int K, int L)
    {
        var v = new Vector3[(K + 1) * (L + 1)]; var u = new Vector2[v.Length]; var q = new int[6 * K * L]; int k = 0;
        for (int i = 0; i <= K; i++) for (int j = 0; j <= L; j++) { int o = i * (L + 1) + j; u[o] = new((float)j / L, (float)i / K); if (i == K || j == L) continue; q[k++] = o; q[k++] = o + 1; q[k++] = o + L + 1; q[k++] = o + 1; q[k++] = o + L + 2; q[k++] = o + L + 1; }
        return new Mesh { name = "Grille", vertices = v, uv = u, triangles = q, bounds = new Bounds(Vector3.zero, Vector3.one * 40) };
    }

    // ------------------------------------------------------------------ time
    public void Commencer()
    {
        t = dure = 0; niv = Partie.Palier(4); Tourne = true; arret = 99; tour = vTour = cycle = secoue = 0; pose = false; pied = sommet = orc.transform.position; vSommet = Vector3.zero; System.Array.Fill(age, -1);
    }
    /// 0: a blade that turns. .04 to .12: the blade burns. Up to .42: the flames stand up into a whirl. Then the giant.
    float Force() => t < FEU ? .04f * t / FEU : t < MONTE ? Mathf.Lerp(.04f, .12f, (t - FEU) / (MONTE - FEU)) : t < GEANTE ? Mathf.Lerp(.12f, .42f, Mathf.SmoothStep(0, 1, Mathf.InverseLerp(MONTE, GEANTE, t))) : Mathf.Lerp(.42f, 1, 1 - Mathf.Exp(-(t - GEANTE) * 5.5f));
    /// The last turn: he comes round to face the view, lands, and everything is thrown out. duree: shorter when the surf takes over.
    public void Lacher(float duree = ARRET) { if (!Tourne) return; Tourne = false; arret = 0; finir = duree; duTour = tour; auTour = 360 * Mathf.Ceil((tour + vTour * duree * .36f) / 360); }
    float finir = ARRET;
    void Finale()
    {
        pose = true; if (P < .05f) return; float f = Mathf.Lerp(.35f, 1, P); Effet.Lancer(d.sorts[8], 0, pied, orc.transform.rotation, f * Ech); orc.sons.FrapperSol(); Arene.I.Secouer(56, 71); Arene.I.Percuter(pied + Vector3.up * (1.5f * Ech), .025f * f); if (P > .5f) Arene.I.Ralentir(.35f, .30f); if (P > .4f) sorts.Balayer(pied);
        foreach (var e in Ecorce.Tous) if (e.Debout && Vector3.Distance(e.transform.position, pied) < 6.2f * f * Ech) e.Souffler(pied, 3); foreach (var c in Coeur.Tous) if (Vector3.Distance(c.transform.position, pied) < 6.2f * f * Ech) { c.Blesser(3, Partie.Passe()); break; }
    }
    public void Avancer(float dt)
    {
        if (dt <= 0) return; float t0 = t; if (Tourne)
        {
            dure += dt; t = Mathf.Min(t + dt, BUTE[niv - 1]); if (dure >= DUREES[niv - 1]) Lacher();
            else
            {
                vTour = 360 * Mathf.Lerp(1.4f, 3.0f, Mathf.InverseLerp(FEU * .6f, GEANTE + .4f, dure)) * Mathf.SmoothStep(.15f, 1, t / .22f); tour += vTour * dt; P = Force();
                if (t0 < FEU && t >= FEU) { orc.sons.Embraser(); Arene.I.Secouer(9, 14); } if (t0 < MONTE && t >= MONTE) { orc.sons.Embraser(); Arene.I.Secouer(26, 33); Effet.Lancer(d.sorts[6], 0, pied, Quaternion.Euler(0, tour + 90, 0)); }
                if (t0 < GEANTE && t >= GEANTE) { Effet.Lancer(d.sorts[7], 0, pied, orc.transform.rotation); orc.sons.Dechainer(); Arene.I.Secouer(56, 71); Arene.I.Percuter(pied + Vector3.up * (2 * Ech), .025f); }
                if ((cycle += vTour * dt) >= 360) { cycle -= 360; orc.sons.Tournoyer(P); } if ((secoue += vTour * dt) >= 200) { secoue = 0; Effet.Lancer(d.sorts[6], 0, pied, Quaternion.Euler(0, tour, 0)); if (P > .5f) Arene.I.Secouer(9, 14); }
            }
        }
        else if (arret < 4)
        {
            arret += dt; float x = Mathf.Clamp01(arret / finir), n = 1 - x; tour = duTour * (1 + 2 * x) * n * n + vTour * finir * x * n * n + auTour * x * x * (3 - 2 * x); if (!pose && arret >= Mathf.Min(POSE, finir)) Finale();
        }
        bool tient = Tourne || arret < finir * .72f; Poids = Mathf.MoveTowards(Poids, tient ? 1 : 0, dt / (tient ? .11f : .20f)); if (Poids <= 0 && arret > finir) tour = 0;
        // the pose of the second blow, blade held out: it rocks a little with each turn, then swings through
        Image = Tourne ? Mathf.Lerp(15, 23.2f, Mathf.SmoothStep(0, 1, t / .24f)) + Mathf.Clamp01(t / .3f - .7f) * 1.7f * Mathf.Sin(tour * Mathf.Deg2Rad) : Mathf.Lerp(23.2f, 33, Mathf.SmoothStep(0, 1, arret / .5f));
        float leve = Tourne ? .75f * Mathf.SmoothStep(0, 1, P * 1.4f - .4f) + .07f * P * Mathf.Sin(t * 5) : 0; dessus = Mathf.MoveTowards(dessus, leve, dt * (Tourne ? 2.4f : 6));
        corps.localPosition = socle + Vector3.up * (dessus * Ech); if (Poids > 0) corps.localRotation *= Quaternion.Euler(0, -tour, 0) * Quaternion.Euler(3 * Poids, 0, (8 + 5 * P) * Poids);
        pied = orc.transform.position; sommet = Vector3.SmoothDamp(sommet, pied, ref vSommet, .42f, 99, dt); var retard = Vector3.ClampMagnitude(sommet - pied, 4.5f * Ech); sommet = pied + retard; Cotes(); if (Tourne) Happer(dt);
    }
    /// Over the pose: the second blow comes down to the floor, here the blade stays level with the chests. The whole arm lifts it.
    public void Poser(float dt)
    {
        tenue = Mathf.MoveTowards(tenue, Tourne ? 1 : 0, dt / (Tourne ? .16f : .12f)); if (tenue <= 0) return;
        Vector3 e = epaule.position, x = main.TransformPoint(pointe) - e; float l = x.magnitude, a = Mathf.Asin(Mathf.Clamp((pied.y + (dessus + 1.25f) * Ech - e.y) / l, -1, 1)) - Mathf.Asin(x.y / l); var q = Quaternion.AngleAxis(Mathf.Clamp(a * Mathf.Rad2Deg, -24, 34) * tenue, Vector3.Cross(x, Vector3.up)); epaule.rotation = q * epaule.rotation; epaule2.rotation = q * epaule2.rotation;
    }
    float tenue;
    /// The shape for the strength of the moment. After he lets go it widens and is torn apart from below.
    void Cotes()
    {
        float f = arret < 4 && !Tourne ? Mathf.Max(0, arret - POSE) : 0, g = 1 + 1.1f * (1 - Mathf.Exp(-f * 5)); haut = Mathf.Lerp(1.6f, 15, Mathf.Pow(P, 1.15f)); rBas = Mathf.Lerp(2.4f, 3.7f, P) * g; rCol = Mathf.Lerp(1.8f, 2.4f, P) * g; rHaut = Mathf.Lerp(2.2f, 8.2f, P) * (1 + .5f * (g - 1)); force = Mathf.InverseLerp(.10f, .36f, P) * Mathf.Clamp01(1 - f / .95f);
    }
    /// Its axis bends: the top follows him late. Same laws as in Tornade.shader.
    public Vector3 Axe(float y) { y /= Ech; float h = y / haut, x = Time.timeSinceLevelLoad; Vector3 r = (sommet - pied) / Ech; return pied + new Vector3(r.x * h * h + .75f * h * Mathf.Sin(y * .42f - x * 2.3f), y, r.z * h * h + .75f * h * Mathf.Cos(y * .35f - x * 1.9f)) * Ech; }
    public float Rayon(float y) => Ray(y / Ech) * Ech; float Ray(float y) { float h = Mathf.Clamp01(y / haut); return Mathf.Lerp(rBas, rCol, Mathf.SmoothStep(0, 1, h / .16f)) + (rHaut - rCol) * Mathf.Pow(h, 1.4f); }
    public float Haut => haut * Ech; public bool Porte => Tourne || arret < POSE;

    // ------------------------------------------------------------------ the monsters
    /// The wind drags them in a spiral, the blade cuts those it meets. One at most per picture: a cut takes 15 ms. Once giant, most of them are taken up whole.
    void Happer(float dt)
    {
        float r = Mathf.Lerp(2, 13.5f, Mathf.InverseLerp(.08f, .8f, P)) * Ech, a1 = versLame, a0 = a1 + vTour * dt + 12; int n = 0;
        foreach (var c in Coeur.Tous) if (t >= .16f && Vector3.Distance(c.transform.position, pied) < PORTEE * Ech + Coeur.LARGE) { c.Blesser(.7f); break; }
        for (int i = Ecorce.Tous.Count - 1; i >= 0; i--)
        {
            var e = Ecorce.Tous[i]; if (!e.Debout) continue; Vector3 x = e.transform.position - pied; x.y = 0; float l = x.magnitude; if (l < r) e.Aspirer(pied, Mathf.Lerp(.25f, 1, P) * Mathf.Sqrt(1 - l / r));
            if (l > PORTEE * Ech + .45f * e.Ech || n > 0 || t < .16f) continue; float dem = Mathf.Rad2Deg * Mathf.Asin(Mathf.Clamp(.55f / Mathf.Max(l, .56f), 0, 1)), va = Mathf.DeltaAngle(a1, Mathf.Atan2(x.x, x.z) * Mathf.Rad2Deg); if (va < -dem || va > a0 - a1 + dem) continue;      // between where the blade was and where it is
            n++; Vector3 dir = x / Mathf.Max(l, .01f), tan = new(-dir.z, 0, dir.x), p = new(e.transform.position.x, Mathf.Clamp(Mathf.Lerp(talon.y, bout.y, .5f), .7f, 1.75f) * Ech, e.transform.position.z); orc.sons.Toucher(); Effet.Lancer(d.demesure[5], 3, p, Quaternion.LookRotation(tan)); Arene.I.Percuter(p, .018f);
            if (P > .5f && Random.value < .7f) e.Prendre(.7f); else e.Trancher(4, p, (Vector3.up + dir * Random.Range(-.5f, .5f) + tan * Random.Range(-.3f, .3f)).normalized, Quaternion.LookRotation(tan), .7f);
        }
    }

    // ------------------------------------------------------------------ picture
    void Eteindre() { t = dure = arret = 99; Tourne = false; P = Poids = force = 0; foreach (var a in arcs) a.enabled = false; foreach (var a in feux) a.enabled = false; Shader.SetGlobalVector(PIED, Vector4.zero); foreach (var r in rocs) r.GetComponent<Renderer>().enabled = false; lampe.enabled = false; BrumeVolume.tornade = null; vu = false; Shader.SetGlobalVector(BRUME, Vector4.zero); }
    void OnDisable() { Shader.SetGlobalVector(BRUME, Vector4.zero); Shader.SetGlobalVector(PIED, Vector4.zero); BrumeVolume.tornade = null; } bool vu; float reste, reste2;
    public void Dessiner(float dt)
    {
        if (!Tourne && arret > 1.6f) { if (vu) Eteindre(); return; } vu = true; float x = Time.timeSinceLevelLoad, rad = tour * Mathf.Deg2Rad, fl = Mathf.PerlinNoise(x * 9, 7), chaud = Mathf.Max(Chaud, arret < 4 ? P : 0), fin = arret < 4 ? 1 - Mathf.InverseLerp(finir * .5f, finir, arret) : 1; Vector3 r = (sommet - pied) / Ech;
        // blade, in the frame of the orc: the hand holds it, and the trail starts there
        Vector3 la = main.TransformPoint(pointe * .30f), lb = main.TransformPoint(pointe); talon = (la - pied) / Ech; bout = (lb - pied) / Ech; float A(Vector3 v) => Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg; float R(Vector3 v) => new Vector2(v.x, v.z).magnitude; versLame = A(bout);
        void Tracer(int i, Vector3 p, Quaternion q, Vector4 forme, float ecart, float balaie, float pente, float f, float c) { var a = arcs[i]; a.enabled = f > .01f; if (!a.enabled) return; a.transform.SetPositionAndRotation(p, q); a.transform.localScale = Vector3.one * Ech; bloc.Clear(); bloc.SetVector(C1, forme); bloc.SetVector(C2, new Vector4(ecart * Mathf.Deg2Rad, balaie * Mathf.Deg2Rad, q.eulerAngles.y * Mathf.Deg2Rad, pente)); bloc.SetFloat(FORCE, f); bloc.SetFloat(CHALEUR, c); bloc.SetFloat(GRAINE, i * 3.7f); a.SetPropertyBlock(bloc); }
        Tracer(0, pied, Quaternion.Euler(0, versLame, 0), new(R(talon) * .92f, talon.y, R(bout) * (1.02f + .10f * chaud), bout.y), Mathf.DeltaAngle(versLame, A(talon)), Mathf.Lerp(200, 320, chaud) * Mathf.Clamp01(t < 9 ? t / .35f : 1), 0, Poids * fin * (Tourne ? 1 : .9f), chaud);
        for (int i = 1; i < ARCS; i++)
        {
            float k = Mathf.Repeat(x * (.55f + .06f * i) + i * .381f, 1), y = Mathf.Lerp(Mathf.Min(3.6f, haut * .25f), haut * .80f, k), ray = Ray(y) * (.94f + .07f * (i % 3)), large = Mathf.Lerp(.25f, 1.05f, P) * (.7f + .5f * k), g = force * Mathf.SmoothStep(0, 1, k * 6) * (1 - Mathf.SmoothStep(0, 1, (k - .55f) / .45f));
            Tracer(i, Axe(y * Ech), Quaternion.Euler(8 * Mathf.Sin(i * 2.1f + x), -(tour * (.62f + .05f * i) + i * 97), 7 * Mathf.Cos(i * 1.7f + x * .8f)), new(ray * .97f, -large, ray * 1.05f, large), 0, 150 + 25 * i, Mathf.Lerp(.5f, 2.6f, P), g * .9f, chaud * (1 - .45f * k));
        }
        // the crown: three curtains of flames that start on the blade, at its middle, further out and at its tip, and grow as he turns
        void Bruler(int i, float f, Vector4 forme, Vector4 suite, float tete, float c, float g) { var a = feux[i]; a.enabled = f > .01f; if (!a.enabled) return; a.transform.position = pied; bloc.Clear(); bloc.SetVector(C1, forme); bloc.SetVector(C2, suite); bloc.SetFloat(FORCE, f); bloc.SetFloat(CHALEUR, c); bloc.SetFloat(GRAINE, g); bloc.SetFloat(TETE, tete); a.SetPropertyBlock(bloc); }
        float leve = Mathf.InverseLerp(.10f, .42f, P);
        for (int i = 0; i < COURONNES; i++) { float q = .35f + .325f * i; Bruler(COQUES + i, Mathf.Clamp01(chaud * 1.6f - .5f * q) * (1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.55f, .95f, P))) * fin, new(Mathf.Lerp(la.y, lb.y, q) / Ech - .08f, Mathf.Lerp(.30f, .75f, chaud) * (.6f + .2f * i) + 1.9f * leve, Mathf.Lerp(R(talon), R(bout), q)), new(Mathf.Atan2(bout.z, bout.x), Mathf.Min(1, Mathf.Lerp(.25f, .55f + .12f * i, chaud) + .30f * leve)), 1, chaud, i * 5.3f); }
        for (int i = 0; i < COQUES; i++) Bruler(i, force, new(.80f + .18f * i, 0), new(Mathf.Repeat(rad * (.62f - .14f * i), 6.2831853f), 0), 0, chaud * (1 - .16f * i), i * 4.7f);
        BrumeVolume.tornade = force > .01f ? d.tornade : null;
        Shader.SetGlobalVector(PIED, new Vector4(pied.x / Ech, pied.z / Ech, haut, force)); Shader.SetGlobalVector(FORME, new Vector4(rBas, rCol, rHaut, rad * .42f)); Shader.SetGlobalVector(VENT, new Vector4(r.x, r.z, chaud, arret < 4 ? Mathf.InverseLerp(POSE, 1.05f, arret) : 0));
        // the winding slows down as it goes: wound for ever, the mist folds into thin upright curtains
        Shader.SetGlobalVector(BRUME, Tourne || arret < .5f ? new Vector4(pied.x, pied.z, Mathf.Lerp(3, 12, P) * Ech, 7 * (1 - Mathf.Exp(-rad * .16f / 7))) : Vector4.zero);
        // first on the burning blade, so that its light sweeps the floor; then behind him: inside, it turned him into a flat red shape
        lampe.enabled = true; lampe.transform.position = Vector3.Lerp(Vector3.Lerp(la, lb, .6f) + Vector3.up * (.4f * Ech), pied + (Vector3.up * Mathf.Lerp(1.2f, 2.8f, P) + orc.transform.forward * Mathf.Lerp(1.8f, 2.6f, P)) * Ech, Mathf.SmoothStep(0, 1, leve)); lampe.range = Mathf.Lerp(9, 20, P) * Ech; lampe.intensity = Ech * Ech * (Tourne ? 1 : Mathf.Clamp01(1 - (arret - POSE) * 1.6f)) * (chaud * (9 + 4 * fl) + P * (20 + 12 * fl));
        // stones: each is lifted where it lies, tilts, then is taken round. When he lets go they fly on and fall
        float lache = !Tourne && arret < 4 ? Mathf.Max(0, arret - POSE) : 0;
        for (int i = 0; i < ROCS; i++)
        {
            var s = sort[i]; bool dalle = i < DALLES; float k = ((dure < 9 ? dure - (dalle ? GEANTE - .15f : MONTE) : 1) - s.y * (dalle ? 1.1f : 2)) * (dalle ? .34f : .30f); var o = rocs[i]; var vue = o.GetComponent<Renderer>(); if (k < 0 || dalle && niv < 3 || lache > 1.2f) { vue.enabled = false; continue; }
            k = Mathf.Repeat(k, 1); float an = (s.x - rad * Mathf.Rad2Deg * (.46f - .16f * k)) * Mathf.Deg2Rad; Vector3 dir = new(Mathf.Sin(an), 0, Mathf.Cos(an)); if (k < age[i] || age[i] < 0) naissance[i] = pied + dir * (Ray(0) * s.w * 1.15f * Ech); age[i] = k;
            float leveR = Mathf.Clamp01(k / .10f), pris = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.06f, .26f, k)), y = .4f + Mathf.Max(0, k - .06f) * haut * (dalle ? .62f : .80f), g = s.z * Mathf.SmoothStep(0, 1, Mathf.Min(1, (1 - k) * 6)) * (dalle ? 1 : Mathf.SmoothStep(0, 1, k * 9) * Mathf.Lerp(.45f, 1.1f, P));
            Vector3 p = Vector3.Lerp(naissance[i] + Vector3.up * (.35f * leveR * leveR * Ech), Axe(y * Ech) + dir * (Ray(y) * s.w * Ech), pris), tan = new(-dir.z, 0, dir.x); if (lache > 0) { p += ((dir * 7 + tan * 6 + Vector3.up * 2.5f) * lache + Vector3.down * (9 * lache * lache)) * Ech; if (p.y < -.2f * Ech) g = 0; }
            if (dalle) { Vector3 oeil = Arene.I.cam.transform.position, buste = pied + Vector3.up * ((1.3f + dessus) * Ech), v = buste - oeil; float u = Vector3.Dot(p - oeil, v) / v.sqrMagnitude; if (u < 1) g *= Mathf.SmoothStep(0, 1, Mathf.InverseLerp(1.1f, 2.4f, (oeil + v * u - p).magnitude / Ech)); }      // never between the camera and him
            vue.enabled = g > .001f; o.position = p; o.rotation = Quaternion.Slerp(Quaternion.AngleAxis(26 * leveR, Vector3.Cross(Vector3.up, dir)) * Quaternion.Euler(0, s.x * 3, 0), Quaternion.Euler(s.x + x * 95, x * (dalle ? 120 : 260) * s.w, s.x * 3), pris); o.localScale = (dalle ? Vector3.one : new Vector3(1, .30f + .22f * s.y, .62f)) * (g * Ech);
        }
        braises.transform.position = pied; braises.transform.localScale = Vector3.one * Ech; if (!Tourne) return; var ep = new ParticleSystem.EmitParams(); reste += dt * (40 * Chaud + 330 * P * Chaud);
        for (; reste >= 1; reste--) { float y = Random.value * Random.value * haut * .7f, a = Random.Range(0, 6.283f), q = Ray(y) * Random.Range(.8f, 1.25f); ep.position = new Vector3(Mathf.Sin(a) * q, y, Mathf.Cos(a) * q); ep.velocity = Vector3.up * Random.Range(1.5f, 7); float g = Random.Range(.016f, .042f); ep.startSize3D = new Vector3(g, g, 1); ep.startLifetime = Random.Range(.5f, 1.3f); braises.Emit(ep, 1); }
        // sparks torn off the blade, most of them where the fire is running
        reste2 += dt * (150 + 90 * P) * Mathf.Min(1, Chaud * 4); for (; reste2 >= 1; reste2--) { float k = Chaud < 1 && Random.value < .7f ? Mathf.Lerp(.25f, 1, Chaud) : Random.Range(.4f, 1); Vector3 p = Vector3.Lerp(la, lb, k), dir = p - pied; dir.y = 0; dir.Normalize(); sorts.Escarbiller(p, (new Vector3(-dir.z, .1f, dir.x) * (8 * k) + dir * Random.Range(1f, 5f)) * Ech, 1, .06f); }
    }
}
