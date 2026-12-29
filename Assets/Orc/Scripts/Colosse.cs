using UnityEngine;

/// The colossus of basalt (key 2). Slabs torn off the floor slam onto the orc one after the other, from the feet to the shoulders: he is wider, taller, his steps break the floor, and lava only shows in the joints. Claws break on the stone. At the end the whole armour bursts: blast and flying blocks kill what they meet.
/// One mesh for all the blocks and one bone for each (blender: colosse.py, then Editor/Sortileges.cs). Each bone follows a bone of the orc, or flies on its own.
/// Sorts calls Avancer before the orc takes his pose, Dessiner once it is taken.
public class Colosse : MonoBehaviour
{
    public const float DUREE = 5.5f; const float TENIR = .10f, MONTAGE = .30f, VOL = .18f, GONFLE = .45f, GRANDEUR = .15f, SOUFFLE = 3.8f, RESTE = 1.9f; const int DALLES = 72;
    Orc orc; Donnees d; Sorts sorts; Transform corps; float t = 99, fin = 99, grandi; int pose;
    SkinnedMeshRenderer peau; Transform[] blocs, os; Vector3[] place, dehors, depart, vit, axe; Quaternion[] tourne, departR; float[] rang, alea, choc, tour; readonly float[] chaud = new float[128]; readonly Vector4[] tours = new Vector4[128]; Transform[] pieds; readonly bool[] leve = new bool[2]; Transform tete, plaque; Transform[] dos, brasG, brasD;
    Transform[] dalles; Vector3[] dalleP; Quaternion[] dalleR; float[] dalleT, dalleD, dalleE; int suivante;
    static readonly int CHAUD = Shader.PropertyToID("_ColChaud"), TOUR = Shader.PropertyToID("_ColTour"), TETE = Shader.PropertyToID("_OrcTete");

    /// By level (Partie.Palier): I, claws break on him; II, those who claw him burn; III, the stone bursts at the end, instead of falling off.
    int niv = 3; public bool Brule => niv > 1;
    /// Nothing pushes him back, and claws break on him.
    public bool Tient => t is > TENIR and < DUREE;
    /// Seconds since the floor broke.
    public float Age => t - TENIR;
    /// Heat of the lava, 0 to 1, and the glow left by the last claw.
    public float Force => t < TENIR ? 0 : Mathf.Clamp01(1 - (t - DUREE) / .6f); public float Retour { get; private set; }
    /// He stands this much taller, and everything he does with him: blade, steps, blows and their effects.
    public float Gonfle { get; private set; } = 1; float Taille => orc.Taille; float Ech => sorts.Ech;
    /// For the test bench.
    public string Etat => $"taille {Taille:0.00}, {pose} blocs poses";

    public void Preparer(Orc o, Sorts s, Camera cam)
    {
        orc = o; sorts = s; d = o.donnees; corps = o.animator.transform; var T = corps.GetComponentsInChildren<Transform>(); int n = d.colosseOs.Length; blocs = new Transform[n]; os = new Transform[n]; place = new Vector3[n]; tourne = new Quaternion[n]; dehors = d.colosseDehors; depart = new Vector3[n]; departR = new Quaternion[n]; vit = new Vector3[n]; axe = new Vector3[n]; tour = new float[n]; rang = new float[n]; alea = new float[n]; choc = new float[n];
        Transform Os(string x) => System.Array.Find(T, y => y.name == x); pieds = new[] { Os("L_foot"), Os("R_foot") }; tete = Os("head"); plaque = Os("R_pauldron"); dos = new[] { Os("spine_01"), Os("spine_02"), Os("spine_03") }; brasG = new[] { Os("L_arm_upper"), Os("L_arm_twist") }; brasD = new[] { Os("R_arm_upper"), Os("R_arm_twist") }; var h = new System.Random(9);
        // where each block sits on its bone: the bones of the skin know their place in the pose the blocks were cut on
        var g = new GameObject("Colosse"); var peaux = System.Array.FindAll(corps.GetComponentsInChildren<SkinnedMeshRenderer>(), r => r.name.StartsWith("Orc_")); for (int i = 0; i < n; i++)
        {
            foreach (var r in peaux) { int k = System.Array.FindIndex(r.bones, b => b.name == d.colosseOs[i]); if (k < 0) continue; os[i] = r.bones[k]; var m = r.sharedMesh.bindposes[k] * (r.transform.worldToLocalMatrix * corps.localToWorldMatrix); place[i] = m.MultiplyPoint3x4(d.colosseCentres[i]); tourne[i] = m.rotation; break; }
            blocs[i] = new GameObject("Bloc").transform; blocs[i].SetParent(g.transform, false); rang[i] = Mathf.Clamp01(d.colosseCentres[i].y / 2); alea[i] = (float)h.NextDouble();
        }
        peau = g.AddComponent<SkinnedMeshRenderer>(); peau.sharedMesh = d.colosse; peau.bones = blocs; peau.sharedMaterial = d.basalte; peau.quality = SkinQuality.Bone1; peau.localBounds = new Bounds(Vector3.zero, Vector3.one * 24); peau.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
        dalles = new Transform[DALLES]; dalleP = new Vector3[DALLES]; dalleR = new Quaternion[DALLES]; dalleT = new float[DALLES]; dalleD = new float[DALLES]; dalleE = new float[DALLES]; for (int i = 0; i < DALLES; i++) { var r = Tornade.Objet("Dalle cassee", d.dalles[i % d.dalles.Length], d.roche, 0); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On; r.enabled = true; dalles[i] = r.transform; r.gameObject.SetActive(false); dalleT[i] = 99; }
        // drawn once now: the graphics card builds its programs
        for (int i = 0; i < n; i++) blocs[i].position = orc.transform.position; dalles[0].gameObject.SetActive(true); Envoyer(); peau.forceMatrixRecalculationPerRender = true; cam.Render(); peau.forceMatrixRecalculationPerRender = peau.enabled = false; dalles[0].gameObject.SetActive(false);
    }
    /// The baked relief is written in the axes of each block: the shader turns it with the block.
    void Envoyer() { for (int i = 0; i < blocs.Length; i++) { var q = blocs[i].rotation; tours[i] = new(q.x, q.y, q.z, q.w); } Shader.SetGlobalFloatArray(CHAUD, chaud); Shader.SetGlobalVectorArray(TOUR, tours); }
    void OnDisable() => Shader.SetGlobalVector(TETE, Vector4.zero);

    public void Commencer() { t = 0; niv = Partie.Palier(1); fin = 99; pose = 0; System.Array.Clear(choc, 0, choc.Length); System.Array.Clear(chaud, 0, chaud.Length); leve[0] = leve[1] = false; }
    /// Clawed there: the blocks around give a little, glow, and spring back.
    public void Encaisser(Vector3 p) { Retour = 1; for (int i = 0; i < blocs.Length; i++) { float f = Mathf.Exp(-(blocs[i].position - p).sqrMagnitude * 7 / (Ech * Ech)); choc[i] = Mathf.Max(choc[i], f); chaud[i] = Mathf.Max(chaud[i], f); } }
    /// A monster dies near the stone: its life runs into him, and the lava shows it.
    public void Boire() { Retour = 1; for (int i = 0; i < blocs.Length; i++) chaud[i] = Mathf.Max(chaud[i], .55f); }
    /// It bursts before its time.
    public void Ceder() { if (Tient) t = DUREE; }
    public void Avancer(float dt)
    {
        float t0 = t; t += dt; if (fin < 9) fin += dt; Retour = Mathf.MoveTowards(Retour, 0, dt * 2.5f); grandi = Mathf.MoveTowards(grandi, t is > TENIR + .12f and < DUREE ? 1 : 0, dt / (t < DUREE ? .34f : .20f)); Gonfle = 1 + GRANDEUR * Mathf.SmoothStep(0, 1, grandi); corps.localScale = Vector3.one * Taille;
        if (t0 < TENIR && t >= TENIR) Arracher();
    }
    /// Over the pose: the back rounds, the arms stand away from the body, too thick to hang. His red plate grows to stay over the stone. The blows keep their own pose.
    public void Poser()
    {
        float g = Mathf.SmoothStep(0, 1, grandi), w = g * (1 - Mathf.Max(Mathf.Max(orc.Poids, sorts.PoidsSurf), Mathf.Max(sorts.tornade.Poids, sorts.salve.Poids, sorts.acier.Poids))); plaque.localScale = Vector3.one * (1 + .30f * g); if (w <= 0) return; var f = orc.transform.forward; var r = orc.transform.right;
        foreach (var o in dos) o.rotation = Quaternion.AngleAxis(3.5f * w, r) * o.rotation; foreach (var o in brasG) o.rotation = Quaternion.AngleAxis(-22 * w, f) * o.rotation; foreach (var o in brasD) o.rotation = Quaternion.AngleAxis(12 * w, f) * o.rotation;
    }
    /// The floor breaks in a ring around him: the blocks come from there.
    void Arracher()
    {
        Vector3 ici = orc.transform.position; Effet.Lancer(d.sorts[3], 0, ici, orc.transform.rotation); orc.sons.Embraser(); Arene.I.Secouer(26, 40); Casser(ici, 1.45f, 10, 1.25f, 2.6f); Casser(ici, 2.35f, 11, .80f, 2.2f);
        for (int i = 0; i < blocs.Length; i++) { Vector3 x = orc.transform.rotation * (d.colosseCentres[i] + dehors[i] * .4f); float a = Mathf.Atan2(x.x, x.z) + (alea[i] - .5f) * 1.1f; depart[i] = ici + new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)) * (Mathf.Lerp(1.1f, 2.1f, Mathf.Repeat(alea[i] * 7.3f, 1)) * Ech); departR[i] = Random.rotation; }
        peau.enabled = true; peau.transform.position = Vector3.zero;
    }
    /// n slabs lift their outer edge around p, wait, and sink back. r, taille: for an orc of full size.
    void Casser(Vector3 p, float r, int n, float taille, float duree)
    {
        r *= Ech; taille *= Ech; float a0 = Random.Range(0, 360f); for (int i = 0; i < n; i++)
        {
            int k = suivante++ % DALLES; float e = taille * Random.Range(.65f, 1.15f); var q = Quaternion.Euler(0, a0 + (i + Random.Range(-.3f, .3f)) * 360 / n, 0); dalleP[k] = p + q * Vector3.forward * (r * Random.Range(.85f, 1.15f)); dalleP[k].y = Random.Range(-.03f, .05f) * taille; dalleR[k] = q * Quaternion.Euler(-Random.Range(18f, 46f), Random.Range(-25f, 25f), Random.Range(-10f, 10f)); dalleE[k] = e; dalleT[k] = -.012f * Random.value; dalleD[k] = duree * Random.Range(.8f, 1.15f); dalles[k].gameObject.SetActive(true);
        }
    }
    int passe;
    void Eclater()
    {
        if (niv < 3) { fin = pose = 0; passe = Partie.Passe(); orc.sons.Plaquer(1); Arene.I.Secouer(9, 20); for (int i = 0; i < blocs.Length; i++) { Vector3 x = blocs[i].position - orc.transform.position; x.y = 0; vit[i] = (x.normalized * Random.Range(.5f, 1.6f) + Vector3.up * Random.Range(0, .8f)) * Ech; axe[i] = Random.onUnitSphere; tour[i] = Random.Range(40f, 220f); } return; }
        fin = 0; pose = 0; Vector3 ici = orc.transform.position, c = ici + Vector3.up * (.5f * Ech); Effet.Lancer(d.sorts[10], 0, ici, orc.transform.rotation); orc.sons.FrapperSol(); Arene.I.Secouer(56, 71); Arene.I.Percuter(ici + Vector3.up * (1.3f * Ech), .035f); Arene.I.Ralentir(.35f, .24f); Casser(ici, 1.3f, 9, 1.1f, 1.8f); Casser(ici, 2.1f, 11, .8f, 1.6f);
        for (int i = 0; i < blocs.Length; i++) { Vector3 x = blocs[i].position - c; x.y = Mathf.Max(x.y, 0) * .55f; vit[i] = ((x.normalized + Random.insideUnitSphere * .25f) * Random.Range(8f, 15f) + Vector3.up * Random.Range(1f, 4.5f)) * Ech; axe[i] = Random.onUnitSphere; tour[i] = Random.Range(300f, 900f); chaud[i] = 1; }
        foreach (var e in Ecorce.Tous) if (e.Debout && Vector3.Distance(e.transform.position, ici) < SOUFFLE * Ech) e.Souffler(ici, 4); passe = Partie.Passe(); foreach (var x in Coeur.Tous) if (Vector3.Distance(x.transform.position, ici) < SOUFFLE * Ech + .5f) { x.Blesser(4, passe); break; }
    }

    /// After the pose of the frame, blade on the floor included.
    public void Dessiner(float dt)
    {
        for (int k = 0; k < DALLES; k++)
        {
            if (!dalles[k].gameObject.activeSelf) continue; float a = dalleT[k] += dt; if (a > dalleD[k]) { dalles[k].gameObject.SetActive(false); continue; }
            float y = 1 - Mathf.SmoothStep(0, 1, a / .07f) + Mathf.SmoothStep(0, 1, Mathf.InverseLerp(dalleD[k] - .55f, dalleD[k], a)); dalles[k].SetPositionAndRotation(dalleP[k] + Vector3.down * (.62f * dalleE[k] * y), Quaternion.Slerp(dalleR[k], Quaternion.Euler(0, dalleR[k].eulerAngles.y, 0), y)); dalles[k].localScale = Vector3.one * dalleE[k];
        }
        if (!peau.enabled) return; peau.localBounds = new(orc.transform.position, Vector3.one * 24); if (t >= DUREE && fin > 9) Eclater(); if (fin is > RESTE and < 9) { fin = 99; peau.enabled = false; Shader.SetGlobalVector(TETE, Vector4.zero); return; }
        var tt = tete.position + tete.up * (.10f * Taille); Shader.SetGlobalVector(TETE, new Vector4(tt.x, tt.y, tt.z, .27f * Taille)); if (fin < 9) { Voler(dt); return; }
        float g = niv < 3 ? 0 : Mathf.InverseLerp(DUREE - GONFLE, DUREE, t); int avant = pose; pose = 0; for (int i = 0; i < blocs.Length; i++)
        {
            // waits in the broken floor, jumps out, and slams home ever faster
            float a = t - TENIR - .03f - rang[i] * MONTAGE - alea[i] * .07f, u = a / VOL; Vector3 but = os[i].TransformPoint(place[i]); var r = os[i].rotation * tourne[i]; Vector3 vers = r * dehors[i]; choc[i] = Mathf.MoveTowards(choc[i], 0, dt * 4.5f); chaud[i] = Mathf.MoveTowards(chaud[i], g * g * .8f, dt * (g > 0 ? 6 : 4.5f));
            if (u >= 1)
            {
                float x = a - VOL, rebond = .05f * Mathf.Exp(-x * 20) * Mathf.Cos(x * 55) + .055f * choc[i] * choc[i] - .06f * g * g; if (x < dt) { chaud[i] = 1; if (alea[i] < .4f) sorts.Escarbiller(but + vers * (.1f * Ech), vers * (3 * Ech), 2); } pose++;
                blocs[i].SetPositionAndRotation(but - vers * (rebond * Taille) + Random.insideUnitSphere * (.010f * g * Ech), Quaternion.AngleAxis(9 * choc[i] * (alea[i] - .5f), Vector3.up) * r); blocs[i].localScale = Vector3.one * Taille; continue;
            }
            float v = Mathf.Clamp01(u), k = Mathf.Pow(v, 2.3f); Vector3 p = depart[i] + Vector3.up * ((.10f + .55f * Mathf.SmoothStep(0, 1, 1 + a / .09f) * (.4f + alea[i])) * Ech); blocs[i].SetPositionAndRotation(Vector3.Lerp(p, but, k) + vers * (.45f * Ech * Mathf.Sin(Mathf.PI * k)), Quaternion.Slerp(departR[i], r, v)); blocs[i].localScale = Vector3.one * (Taille * Mathf.SmoothStep(0, 1, 1 + a / .09f));
        }
        for (int i = 1; i <= 5; i++) if (avant < i * blocs.Length / 5 && pose >= i * blocs.Length / 5) { orc.sons.Plaquer(i / 5f); Arene.I.Secouer(9, i == 5 ? 20 : 13); } if (avant < blocs.Length && pose == blocs.Length) Casser(orc.transform.position, .95f, 9, .75f, 2);      // the last one weighs him down: the floor gives way
        Envoyer(); if (pose == blocs.Length && !sorts.Glisse && !sorts.tornade.Tourne) Marcher();
    }
    /// Every foot that comes down breaks the floor: walk, run and blows alike.
    void Marcher()
    {
        for (int i = 0; i < 2; i++)
        {
            float y = pieds[i].position.y / Taille; if (y > .20f) leve[i] = true; if (!leve[i] || y > .155f) continue; leve[i] = false; var p = pieds[i].position + orc.transform.forward * (.12f * Ech); p.y = 0; Casser(p, .46f, 6, .50f, 1.5f); Effet.Lancer(d.sorts[9], 0, p, orc.transform.rotation).Taire(); orc.sons.Fouler(); Arene.I.Secouer(9, 11);
        }
    }
    /// The blocks fly, bounce, cool down and crumble. A monster on their way is blown away; three at most per picture.
    void Voler(float dt)
    {
        int n = 0; for (int i = 0; i < blocs.Length; i++)
        {
            var p = blocs[i].position + vit[i] * dt; vit[i].y -= 15 * Ech * dt; float sol = .07f * Ech; if (p.y < sol && !Acte1.Vide(p)) { p.y = sol; if (i % 8 == 0 && vit[i].y < -5 * Ech) Effet.Lancer(d.sorts[9], 0, p, Quaternion.identity).Taire("Miettes"); vit[i] = new Vector3(vit[i].x * .5f, vit[i].y < -2 * Ech ? vit[i].y * -.28f : 0, vit[i].z * .5f); tour[i] *= .35f; }
            blocs[i].SetPositionAndRotation(p, Quaternion.AngleAxis(tour[i] * dt, axe[i]) * blocs[i].rotation); blocs[i].localScale = Vector3.one * (Ech * (1 + GRANDEUR)) * Mathf.SmoothStep(1, 0, (fin - .85f - alea[i] * .6f) / .4f); chaud[i] = Mathf.MoveTowards(chaud[i], 0, dt * .9f); if (fin < .8f && i % 2 == 0 && Random.value < dt * 36) sorts.Escarbiller(p, vit[i] * .2f, 1);
            if (niv > 2 && vit[i].sqrMagnitude > 20 * Ech * Ech && n < 3) foreach (var e in Ecorce.Tous) if (e.Debout && (e.Buste - p).sqrMagnitude < .6f * Ech && !e.Deja(passe)) { n++; e.Souffler(p - vit[i].normalized); break; }
        }
        Envoyer();
    }
}
