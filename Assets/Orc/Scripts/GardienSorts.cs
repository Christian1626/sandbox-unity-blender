using UnityEngine;

/// The spells of the guardian that need more than a block on the floor. The whirl: both blocks fly around him and go through the pillars. The gate under the paving: a ring of bars bursts out around the orc and closes in, one of them is broken and that is the way out. The mask: he bends its bars and sweeps the forecourt with a cold light that his own blocks stop. The fall: he lets himself drop, and the shock runs away from his body.
/// Times are seconds of the clips, places metres; both come from herse.py, phare.py and effets.py in blender/monstres_acte1/gardien/scripts.
public partial class Gardien
{
    public Mesh[] barres; public Material fer, jour; public Texture2D grille;
    static float Lisse(float a, float b, float x) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, x));

    // ------------------------------------------------------------------ the whirl
    void Tournoyer(System.Func<float, bool> Passe, float t)
    {
        if (Passe(1.24f)) { var p = Plat(pieds[0].position + transform.forward * .6f); Briser(p, 1.7f, .6f, false); for (int i = 0; i < 40; i++) { var u = Quaternion.Euler(0, i * 9, 0) * Vector3.forward; Poudrer(p + u * 3, .7f, 1, u * 3); } }
        if (t > 1.7f && t < 9.6f) { Arene.I.Secouer(5, 9); if (Mathf.Repeat(t, .62f) < Time.deltaTime) Orc.I.sons.Fouler(); } if (Passe(9.92f)) { Poudrer(Plat(corps[0].position), 1.4f, 20, Vector3.zero); Arene.I.Secouer(26, 40); }
    }
    /// A block that flies goes through the pillars of the forecourt.
    float tGravats = -1;
    void Renverser()
    {
        if (!Porte.I) return; for (int i = 0; i < 2; i++) { var p = Bloc(i); if (vitesses[i].magnitude < 5 || p.y > 6 || !Porte.I.Casser(p, 1.35f, vitesses[i])) continue; Poudrer(Plat(p) + Vector3.up * 1.5f, 1.5f, 30, vitesses[i] * .15f); Caillasser(Plat(p) + Vector3.up, 1.1f, 60, 8); Arene.I.Secouer(40, 56); Arene.I.Percuter(p, .03f); Orc.I.sons.FrapperSol(); tGravats = .85f; }
        if (tGravats > 0 && (tGravats -= Time.deltaTime) <= 0) foreach (Transform x in Porte.I.Gravats) { var p = Plat(x.GetComponent<Rigidbody>().worldCenterOfMass); Poudrer(p, 1, 10, Vector3.zero); Caillasser(p, .8f, 10, 4); }
    }

    // ------------------------------------------------------------------ the gate under the paving
    // where each bar stands around the ring, degrees from him, the broken one first; how tall; how it leans, sideways and towards the middle; how late it comes
    static readonly float[] AZ = { 157.0f, 186.8f, 204.9f, 223.8f, 239.8f, 257.6f, 275.5f, 291.8f, 310.6f, 328.6f, 346.9f, 362.0f, 380.4f, 397.3f, 417.5f, 434.7f, 450.1f, 471.1f, 488.6f }, HAUTS = { 2.10f, 4.65f, 4.62f, 4.16f, 4.02f, 4.53f, 4.06f, 4.19f, 4.24f, 4.03f, 4.46f, 4.44f, 4.84f, 4.52f, 4.64f, 4.50f, 4.66f, 4.46f, 4.28f },
        LATS = { 3, -9, -1.5f, -1.7f, 2.1f, 2.8f, 3.7f, -4, 3.3f, 3.8f, -3.4f, 2.2f, -3.3f, 3.7f, -3.1f, -3.2f, 2.4f, .5f, 9 }, VERS = { -12, -3, -.4f, -1.5f, .8f, .7f, 3.9f, -.5f, 1.3f, .8f, 2.4f, -.1f, .3f, 3.3f, -.3f, -1.6f, -.8f, 1.1f, -3 }, RETARDS = { .236f, .295f, .232f, .226f, .188f, .167f, .190f, .155f, .093f, .107f, .034f, .031f, .089f, .099f, .090f, .177f, .145f, .178f, .240f };
    static readonly (float t, float a, float b)[] TRACTIONS = { (4.80f, 5.3f, 4.05f), (6.25f, 4.05f, 2.90f), (7.70f, 2.90f, 1.80f) }; const float POINTENT = 2.45f, SORTENT = 3.35f, TOMBENT = 9.05f, ANNEAU = 5.3f, OUBLI = 26;
    static readonly int HERSE = Shader.PropertyToID("_Herse"), HERSE_AZ = Shader.PropertyToID("_HerseAz");
    Transform racineHerse; Transform[] tiges; MeshRenderer[] fers; Vector3 anneau; Quaternion capHerse; float tHerse = 99;      // tHerse: second of the clip the bars are at; they go on without him if he dies
    static float Rayon_(float t) { float r = ANNEAU; foreach (var (t0, a, b) in TRACTIONS) r += (b - a) * (1 - Mathf.Pow(1 - Mathf.Clamp01((t - t0) / .34f), 2.2f)); return r; }
    /// Share of its height that is out of the ground.
    static float Sortie(int j, float t)
    {
        t -= RETARDS[j]; float h = HAUTS[j], p = .34f / h * Lisse(POINTENT, POINTENT + .5f, t) * (1 + (t < SORTENT ? .15f * Mathf.Sin(31 * t) : 0)), u = Mathf.Clamp01((t - SORTENT) / .30f), m = p + (1 - p) * (1 - Mathf.Pow(1 - u, 2.6f)) + .035f * Mathf.Sin(Mathf.Clamp01((t - SORTENT - .22f) / .45f) * 2 * Mathf.PI) * (1 - Lisse(SORTENT + .22f, SORTENT + .7f, t)), c = Mathf.Max(t - TOMBENT, 0); return m - 1.12f * Mathf.Min(.5f * 9.8f * c * c / (h + .6f), 1);
    }
    Vector3 Pied(int j, float r) { float a = AZ[j] * Mathf.Deg2Rad; return anneau + capHerse * new Vector3(-r * Mathf.Sin(a), 0, -r * Mathf.Cos(a)); }
    void Resserrer(System.Func<float, bool> Passe, float t)
    {
        if (Passe(2.2f)) { var l = transform.InverseTransformPoint(Orc.I.transform.position); capHerse = transform.rotation; anneau = Plat(transform.TransformPoint(new(Mathf.Clamp(l.x, -1.8f, 1.8f), 0, Mathf.Clamp(l.z, 10.5f, 15.5f)))); tHerse = t; var az = new float[19]; for (int j = 0; j < 19; j++) { var p = Pied(j, 1) - anneau; az[j] = Mathf.Atan2(p.x, p.z); } Shader.SetGlobalFloatArray(HERSE_AZ, az); }
        if (Passe(POINTENT + .1f)) { Arene.I.Secouer(8, 14); Orc.I.sons.Fouler(); } if (Passe(SORTENT)) { Arene.I.Secouer(40, 60); Orc.I.sons.FrapperSol(); } float r = Rayon_(t); bool tire = false;
        foreach (var (t0, _, _) in TRACTIONS) { if (Passe(t0)) { Arene.I.Secouer(26, 40); Orc.I.sons.FrapperSol(); Orc.I.sons.Rompre(); } tire |= t > t0 && t < t0 + .40f; }
        for (int j = 0; j < 19; j++)
        {
            float s = SORTENT + RETARDS[j]; var p = Pied(j, r); if (Passe(POINTENT + RETARDS[j] + .2f)) Poudrer(p, .5f, 3, Vector3.zero); if (Passe(s)) { Poudrer(p, .6f, 6, Vector3.zero); Caillasser(p, .35f, 9, 7); } if (tire && Random.value < .35f) { Caillasser(p, .2f, 1, 4); Poudrer(p, .4f, 1, Vector3.zero); }
            if (j > 0 && (t > s && t < s + .25f || tire)) Frapper(p, .42f, .16f);
        }
        if (Passe(TOMBENT + .5f)) { for (int j = 0; j < 19; j++) Poudrer(Pied(j, r), .5f, 3, Vector3.zero); Arene.I.Secouer(12, 20); Orc.I.sons.Fouler(); }
    }
    /// Each bar at its place. Under the map given by Unity = (-x, z, -y), a turn around z becomes the same one around y backwards, and the tilts keep their sign.
    void Rouler(float dt)
    {
        if (tHerse > 90) return; tHerse = Geste == G.Herse ? T : Mathf.Max(tHerse, TOMBENT) + dt; float t = tHerse, r = Rayon_(t); var pose = Quaternion.Euler(-90, 0, 0);
        for (int j = 0; j < 19; j++)
        {
            float s = Sortie(j, t), v = 0; if (fers[j].enabled = s > .01f) { foreach (var (t0, _, _) in TRACTIONS) { float q = t - t0; if (q > 0) v += -9 * Mathf.Sin(Mathf.Min(q / .30f, 1) * Mathf.PI) + (q > .3f ? 6 * Mathf.Exp(-(q - .3f) * 3.2f) * Mathf.Sin((q - .3f) * 13) : 0); } float e = j == 0 ? .35f * Lisse(SORTENT, SORTENT + .4f, t) : 0; var rot = capHerse * Quaternion.AngleAxis(AZ[j], Vector3.up) * Quaternion.AngleAxis(LATS[j] * (j == 0 ? 1 : 1 - .55f * Lisse(5.3f, 1.8f, r)), Vector3.forward) * Quaternion.AngleAxis(VERS[j] + v, Vector3.right); tiges[j].SetPositionAndRotation(Pied(j, r + e) + rot * Vector3.up * ((s - 1) * (HAUTS[j] + .15f)), rot * pose); }
        }
        float w = Lisse(SORTENT + RETARDS[0], SORTENT + RETARDS[0] + .55f, t) * (1 - Lisse(14, 16, t)), a = AZ[0] * Mathf.Deg2Rad; if (fers[19].enabled = w > 0) { float d = ANNEAU + .6f + 1.7f * w, b = a - .62f * w; tiges[19].SetPositionAndRotation(anneau + capHerse * new Vector3(-d * Mathf.Sin(b), .10f + 7.6f * w * (1 - w) - (1 - w), -d * Mathf.Cos(b)), capHerse * Quaternion.AngleAxis(-(90 - AZ[0] + (.30f + 1.9f * (1 - w)) * Mathf.Rad2Deg), Vector3.up) * Quaternion.AngleAxis(-1.2f * (1 - w) * Mathf.Rad2Deg, Vector3.forward) * pose); }
        Shader.SetGlobalVector(HERSE, new(anneau.x, anneau.z, r, Lisse(POINTENT, SORTENT, t) * (1 - Lisse(OUBLI - 8, OUBLI, t)))); if (t > OUBLI) tHerse = 99;
    }
    /// The bars stop the feet: nobody slips between two of them, only through the broken place.
    void Barrer() { if (tHerse > 10) return; float r = Rayon_(tHerse); for (int j = 0; j < 19; j++) if (Sortie(j, tHerse) > .25f) { var p = Pied(j, r); Appuis.Add(new(p.x, p.z, j == 0 ? .06f : j is 1 or 18 ? .22f : Mathf.Max(.2f, r * .1535f - .12f))); } }

    // ------------------------------------------------------------------ the mask
    static readonly Vector2[] FORCES = { new(2.95f, 0), new(3.30f, .10f), new(3.44f, .30f), new(3.90f, .30f), new(4.05f, .24f), new(4.32f, .36f), new(4.47f, .07f), new(5.24f, .07f), new(5.40f, .80f), new(5.48f, .66f), new(5.62f, 1), new(9.06f, 1), new(9.12f, .35f), new(9.17f, 0) }; const float PORTEE = 30;
    static readonly int OU = Shader.PropertyToID("_PhareOu"), TETE = Shader.PropertyToID("_PhareTete"), GRILLE = Shader.PropertyToID("_PhareGrille"); static readonly int[] BLOCS = { Shader.PropertyToID("_PhareBloc0"), Shader.PropertyToID("_PhareBloc1") };
    MeshRenderer rayons; Matrix4x4 versTete, dansTete; readonly Matrix4x4[] versBloc = new Matrix4x4[2]; float dose;
    /// The light at second t: where it is, what stops it. Everything that is lit reads this, the picture as well as the blows: see Phare.hlsl.
    void Luire(float t)
    {
        float f = 0; for (int i = 1; i < FORCES.Length; i++) if (t >= FORCES[i - 1].x && t < FORCES[i].x) f = Mathf.Lerp(FORCES[i - 1].y, FORCES[i].y, Mathf.InverseLerp(FORCES[i - 1].x, FORCES[i].x, t)); if (f <= 0) { Eteindre(); return; }
        var m = corps[3].localToWorldMatrix * dansTete; versTete = m.inverse; Vector4 o = m.GetColumn(3); o.w = f; Shader.SetGlobalVector(OU, o); Shader.SetGlobalMatrix(TETE, versTete); Shader.SetGlobalTexture(GRILLE, grille); for (int i = 0; i < 2; i++) Shader.SetGlobalMatrix(BLOCS[i], versBloc[i] = (blocs[i].localToWorldMatrix * Matrix4x4.TRS(new(0, 1.40f, 0), Quaternion.identity, new(1.55f, 1.62f, 1.40f))).inverse); rayons.enabled = true; rayons.transform.position = o; rayons.transform.localScale = Vector3.one * (2 * PORTEE);
    }
    void Eteindre() { Shader.SetGlobalVector(OU, Vector4.zero); if (rayons) rayons.enabled = false; dose = 0; }
    /// Does the light reach this place? The bars, how far, his two blocks.
    bool Eclaire(Vector3 p)
    {
        if (!rayons.enabled) return false; var q = versTete.MultiplyPoint3x4(p); if (q.y > -.3f || (p - rayons.transform.position).magnitude > 24 || grille.GetPixelBilinear(q.x / -q.y / 3 + .5f, q.z / -q.y / 3 + .5f).r < .4f) return false;
        foreach (var m in versBloc) { Vector3 a = m.MultiplyPoint3x4(rayons.transform.position), d = m.MultiplyPoint3x4(p) - a; float de = 0, fin = .99f; for (int k = 0; k < 3; k++) { float i = 1 / (Mathf.Abs(d[k]) < 1e-5f ? 1e-5f : d[k]), x = (-1 - a[k]) * i, y = (1 - a[k]) * i; de = Mathf.Max(de, Mathf.Min(x, y)); fin = Mathf.Min(fin, Mathf.Max(x, y)); } if (de < fin) return false; } return true;
    }
    void Eclairer(System.Func<float, bool> Passe, float t)
    {
        Luire(t); if (Passe(3.42f)) { Orc.I.sons.Rompre(); Arene.I.Secouer(8, 14); } if (Passe(5.32f)) { Orc.I.sons.Rompre(); Orc.I.sons.FrapperSol(); Arene.I.Secouer(26, 44); } if (Passe(9.10f)) { Orc.I.sons.Rompre(); Arene.I.Secouer(12, 20); }
        var o = Orc.I; dose = t is > 5.32f and < 9.1f && Eclaire(o.transform.position + Vector3.up * (1.1f * o.Taille)) ? dose + Time.deltaTime : 0; if (dose > .14f) { dose = 0; o.Encaisser(Plat(o.transform.position - transform.position).normalized, null, false, .13f); }
    }

    // ------------------------------------------------------------------ the fall
    /// Metres from his body and his blocks on the floor to p.
    float Loin(Vector3 p) { float d = 1e9f; void Vers(Vector3 a, Vector3 b, float r) { a.y = b.y = p.y; d = Mathf.Min(d, Proche(p, p + Vector3.up * .01f, a, b, out _, out _) - r); } Vers(corps[0].position, corps[2].position, 1.1f); Vers(corps[2].position, corps[3].position, 1); for (int i = 0; i < 2; i++) { var b = Bloc(i); Vers(b, b, 1.3f); } return d; }
    /// The shock leaves the whole body at twelve metres a second and dies at twelve and a half. Behind his hips nothing comes.
    void Choir(System.Func<float, bool> Passe, float t)
    {
        if (Passe(5.95f)) Briser(corps[0].position, 1.7f, .35f, false); if (Passe(6.25f)) Briser(corps[3].position, 1.3f, .3f, false); if (t < 6 || t > 7.05f) return; float R = 12 * (t - 5.95f); bool Devant(Vector3 p) => transform.InverseTransformPoint(p).z > 4; var o = Orc.I.transform.position;
        for (int i = 0; i < 60; i++) { Vector3 c = i % 5 < 3 ? Vector3.Lerp(corps[0].position, corps[3].position, Random.value) : Bloc(i % 2), u = Quaternion.Euler(0, Random.Range(0, 360f), 0) * Vector3.forward, p = Plat(c) + u * (R + 1.1f); if (Loin(p) < R - .4f || !Devant(p)) continue; float k = 1 - R / 15; Poudrer(p, .8f * k, 1, u * 5); Caillasser(p, .3f, 2, 7 * k); }
        float l = Loin(o); if (l > R - 1 && l < R + .3f && l > .1f && Devant(o)) Orc.I.Encaisser(Plat(o - corps[2].position).normalized, null, false, .24f);
    }

    // ------------------------------------------------------------------
    /// Made once: the bars and the light do not hang on him.
    void Forger()
    {
        racineHerse = new GameObject("Herse du Gardien").transform; fers = new MeshRenderer[20]; tiges = new Transform[20]; MeshRenderer Faire(string n, Mesh m, Material x) { var g = new GameObject(n); g.transform.SetParent(racineHerse); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = x; r.enabled = false; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; return r; }
        for (int j = 0; j < 20; j++) tiges[j] = (fers[j] = Faire($"Barre {j}", barres[j], fer)).transform; rayons = Faire("Lumiere du masque", Resources.GetBuiltinResource<Mesh>("Cube.fbx"), jour); rayons.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        // the head in the drawings: its middle, tilted by twelve degrees; the light is born a little behind it
        dansTete = peau.sharedMesh.bindposes[System.Array.IndexOf(peau.bones, corps[3])] * Matrix4x4.Scale(new(-1, 1, 1)) * Matrix4x4.TRS(new(0, -3.62f, 8.86f), Quaternion.Euler(12, 0, 0), Vector3.one) * Matrix4x4.Translate(new(0, .35f, -.16f));
    }
    /// Whatever he was casting stops: the light goes out, the bars fall back.
    void Ranger() { Eteindre(); if (Geste == G.Repos || Geste == G.Marche) { tHerse = 99; foreach (var f in fers) if (f) f.enabled = false; Shader.SetGlobalVector(HERSE, Vector4.zero); } }
    /// Everything in sight at once, for the picture taken while the game loads.
    void Montrer(Camera cam) { for (int j = 0; j < 20; j++) { fers[j].enabled = true; tiges[j].position = cam.transform.position + cam.transform.forward * 12 + cam.transform.right * (j * .4f - 4); } Luire(6); var p = cam.transform.position + cam.transform.forward * 9; Poudrer(p, 1, 4, Vector3.zero); Caillasser(p, 1, 4, 1); poudre.Simulate(.1f, false, false); pierres.Simulate(.1f, false, false); if (Porte.I) Porte.I.Couper(cam); poudre.Clear(); pierres.Clear(); poudre.Play(); pierres.Play(); }
}
