using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

/// Spells of the orc: keys at first, see Raccourcis.cs: 1 shout that provokes, 2 armour of basalt that bursts at the end (Colosse.cs), 3 red strip that gags the monster under the mouse, 4 whirlwind that grows into a tornado (Tornade.cs), 5 salvo of three crescents (Salve.cs), 6 giant steel, held then let go (Acier.cs), 7 whip of beads that ties the monsters together and drags them to him (Lien.cs), Space rides the blade. None of them stops him or takes the blade out of his hand.
/// The gestures are laid over any pose, so he can shout while running. The orc calls this script at the right moments of his own frame; LateUpdate only places what is seen.
[DefaultExecutionOrder(60)] public class Sorts : MonoBehaviour
{
    enum S { Cri, Armure, Bande, Surf, Tornade, Salve, Lien, Acier } public static readonly string[] NOMS = { "Cri", "Colosse", "Bande", "Surf", "Tornade", "Salve", "Lien", "Acier", "Lune", "Soin" }; static readonly float[] RECHARGE = { 8, 14, 6, 2.6f, 18, 14, 12, 16, global::Rayon.TOTAL, 1 };
    public const float DUREE_SURF = .50f; const float DUREE_RAGE = 7, DUREE_MUET = 5, PORTEE_BANDE = 16, TENIR = .10f;
    Orc orc; Donnees d; readonly float[] pret = new float[8]; readonly List<Bande> bandes = new(); readonly List<Orbe> orbes = new(); ParticleSystem flammes, froides, escarbilles; Light lumiere; SkinnedMeshRenderer sabre; MeshRenderer anneau, mur; Rideau sillage; MaterialPropertyBlock bloc; Transform[] os; Traine traine; public Tornade tornade; public Salve salve; public Colosse colosse; public Acier acier; public Lien lien;
    static readonly int FEU = Shader.PropertyToID("_OrcFeu"), BRAISE = Shader.PropertyToID("_OrcBraise"), GRAINE = Shader.PropertyToID("_Graine"), FORCE = Shader.PropertyToID("_Force"), CHALEUR = Shader.PropertyToID("_Chaleur"), ECH = Shader.PropertyToID("_SortT"), COUPE = Shader.PropertyToID("_Coupe"), ONDE = Shader.PropertyToID("_OrcOnde"), FOYER = Shader.PropertyToID("_OrcFoyer");
    /// Input of a test: 1 to 8, 5 is the tornado, 6 the salvo, 7 the link, 8 the giant steel, held as long as tenir.
    [System.NonSerialized] public bool tenir; [System.NonSerialized] public int touche; [System.NonSerialized] public Vector2? souris;

    public IEnumerable Preparer(Orc o, Camera cam)
    {
        orc = o; d = o.donnees; traine = FindAnyObjectByType<Traine>(); var T = o.animator.GetComponentsInChildren<Transform>(); os = System.Array.ConvertAll(OS, n => System.Array.Find(T, t => t.name == n));
        flammes = Feu("Flammes", d.flamme, 700); froides = Feu("Flammes froides", d.flammeFroide, 400); escarbilles = Feu("Escarbilles", d.escarbille, 900); var bruit = escarbilles.noise; bruit.enabled = true; bruit.strength = .9f; bruit.frequency = .7f; bruit.quality = ParticleSystemNoiseQuality.Medium; var vue = escarbilles.GetComponent<ParticleSystemRenderer>(); vue.minParticleSize = .0009f; vue.renderMode = ParticleSystemRenderMode.Stretch; vue.lengthScale = 1.4f; vue.velocityScale = .030f;
        bloc = new(); sabre = System.Array.Find(o.animator.GetComponentsInChildren<SkinnedMeshRenderer>(), r => r.name.StartsWith("Orc_Sabre")); anneau = Rideau.Anneau("Anneau du cri", d.mur); mur = Rideau.Anneau("Mur du souffle", d.mur); mur.enabled = false; sillage = Rideau.Trace(d.mur); lumiere = new GameObject("Lumiere du feu").AddComponent<Light>(); lumiere.type = LightType.Point; lumiere.color = new Color(1, .42f, .14f); lumiere.range = 9; lumiere.enabled = false;
        for (int i = 0; i < 2; i++) bandes.Add(global::Bande.Creer(d.bande)); for (int i = 0; i < 9; i++) orbes.Add(global::Orbe.Creer(d.carte, d.orbe));
        // everything is drawn once now: the graphics card builds its programs, not in the middle of a fight
        for (int i = 0; i < d.sorts.Length; i++) { Effet.Preparer(d.sorts[i], i == 1 ? 22 : i == 9 ? 14 : i is 4 or 5 or 6 ? 5 : 2, cam); yield return null; } tornade = gameObject.AddComponent<Tornade>(); tornade.Preparer(o, this, cam); yield return null; salve = gameObject.AddComponent<Salve>(); salve.Preparer(o, this, cam); yield return null; colosse = gameObject.AddComponent<Colosse>(); colosse.Preparer(o, this, cam); yield return null; acier = gameObject.AddComponent<Acier>(); acier.Preparer(o, this, cam); yield return null; lien = gameObject.AddComponent<Lien>(); lien.Preparer(o, this, cam); yield return null;
        Shader.SetGlobalFloat(BRAISE, 1); Shader.SetGlobalVector(FEU, new Vector4(0, 1, 0, 50)); foreach (var x in bandes) x.gameObject.SetActive(true); anneau.enabled = true; Escarbiller(orc.transform.position + Vector3.up, Vector3.up, 4); orbes[0].gameObject.SetActive(true); Souffler(orc.transform.position + Vector3.up, Vector3.zero, 3, true); Souffler(orc.transform.position + Vector3.up, Vector3.zero, 3); flammes.Simulate(.05f, true, false); froides.Simulate(.05f, true, false); escarbilles.Simulate(.05f, true, false); traine.gravier.Emit(1); cam.Render(); traine.gravier.Clear(); anneau.enabled = false; escarbilles.Clear(); escarbilles.Play();
        Shader.SetGlobalFloat(BRAISE, 0); foreach (var x in bandes) x.gameObject.SetActive(false); orbes[0].gameObject.SetActive(false); flammes.Clear(); froides.Clear(); flammes.Play(); froides.Play(); yield return null;
    }
    /// Size of the spells, 1 for an orc of Orc.HAUT: the one he had when he launched the first of those that still run. It does not follow him while he grows: far from the middle of the world, the noise in the flames would race.
    public float Ech { get; private set; } = 1;
    void Caler() { if (Occupe) return; Ech = orc.Base; Shader.SetGlobalFloat(ECH, Ech); var b = escarbilles.noise; b.strength = .9f * Ech; lumiere.range = 9 * Ech; }
    void OnDisable() { Shader.SetGlobalFloat(BRAISE, 0); Shader.SetGlobalVector(ONDE, Vector4.zero); Shader.SetGlobalVector(FOYER, Vector4.zero); }
    public static ParticleSystem Feu(string nom, Material x, int max)
    {
        var ps = new GameObject(nom).AddComponent<ParticleSystem>(); var m = ps.main; m.simulationSpace = ParticleSystemSimulationSpace.World; m.maxParticles = max; m.startSpeed = 0; var e = ps.emission; e.enabled = false; var s = ps.shape; s.enabled = false;
        var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(0, 1) }); var c = ps.colorOverLifetime; c.enabled = true; c.color = g; var z = ps.sizeOverLifetime; z.enabled = true; z.size = new(1, new AnimationCurve(new Keyframe(0, .45f), new Keyframe(.35f, 1), new Keyframe(1, .7f)));
        var r = ps.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = x; r.sortingOrder = 316; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; return ps;
    }
    /// A few tufts of fire, cold or not.
    public void Souffler(Vector3 p, Vector3 v, int nb, bool froid = false, float taille = .42f, float ecart = .12f, float monte = 1, float vie = 1)
    {
        var e = new ParticleSystem.EmitParams(); for (int i = 0; i < nb; i++) { e.position = p + Random.insideUnitSphere * ecart; e.velocity = v + Random.insideUnitSphere * .5f + Vector3.up * (monte * Random.Range(.5f, 1.6f)); float t = taille * Random.Range(.6f, 1.35f); e.startSize3D = new Vector3(t * .8f, t * 1.35f, 1); e.startLifetime = vie * Random.Range(.22f, .50f); e.startColor = new Color(Random.value, 1, 1, 1); (froid ? froides : flammes).Emit(e, 1); }
    }
    /// The tufts he leaves behind at the kick-off go out at once: nothing hangs in the air where he stood.
    void Lacher() { int k = flammes.GetParticles(braises); for (int i = 0; i < k; i++) braises[i].remainingLifetime = Mathf.Min(braises[i].remainingLifetime, .07f); flammes.SetParticles(braises, k); }
    readonly ParticleSystem.Particle[] braises = new ParticleSystem.Particle[700];
    /// Embers that drift and rise on their own. v is theirs, the rest follows the size of the spells.
    public void Escarbiller(Vector3 p, Vector3 v, int nb, float ecart = .1f)
    {
        var e = new ParticleSystem.EmitParams(); for (int i = 0; i < nb; i++) { e.position = p + Random.insideUnitSphere * (ecart * Ech); e.velocity = v + (Vector3.up * Random.Range(.3f, 1.5f) + Random.insideUnitSphere * .4f) * Ech; float t = Random.Range(.014f, .034f) * Ech; e.startSize3D = new Vector3(t, t, 1); e.startLifetime = Random.Range(.5f, 1.5f); escarbilles.Emit(e, 1); }
    }
    /// Place and strength of the fire that lights the mist from within: the orc in flames, the instant of the shout.
    public Vector4 Brasier { get; private set; }
    /// Nine in the air at most in a run of act 1, four in the free game.
    public Orbe Orbe() { int i = orbes.FindIndex(o => o.Libre); return i < 0 || i > 3 && !Partie.En ? null : orbes[i]; }
    /// He falls, or starts again: what he was casting stops, and everything is ready.
    public void Cesser() { tornade.Lacher(.25f); salve.Rompre(); acier.Rompre(); lien.Rompre(); System.Array.Clear(pret, 0, pret.Length); }

    /// A spell holds his body, or covers it: the other hero cannot take his place now.
    public bool Occupe => geste != null || Glisse || tornade.Tourne || salve.Tient || acier.Tient || lien.Actif || colosse.Force > 0;

    // ------------------------------------------------------------------ keys
    /// Called first in the frame. axe: where the player wants to go.
    public void Ecouter(Vector2 axe)
    {
        int k = touche - 1; touche = 0; if (!orc.pilote && Keyboard.current != null) k = Raccourcis.Sort(); acier.Tenu = orc.pilote ? tenir : Raccourcis.Tenue((int)S.Acier); if (k == 4 && tornade.Tourne) { tornade.Lacher(); return; }
        cible = Time.time >= Mathf.Min(Partie.Sait(2) ? pret[2] : 1e9f, Partie.Sait(6) ? pret[6] : 1e9f) ? Viser() : null; if (cible && !lien.Actif) cible.Viser();
        if (k < 0 || Partie.Fini || !Partie.Sait(k) || Time.time < pret[k] || k != 1 && orc.Sonne || k is 2 or 6 && (tornade.Tourne || salve.Tient || acier.Tient)) return;
        Caler(); switch ((S)k)
        {
            case S.Cri: tCri = 0; orc.sons.Crier(); Gester(CRI, 0); break;
            case S.Armure: colosse.Commencer(); Gester(FRAPPE, 0); break;
            case S.Bande: if (!cible) return; var b = bandes.Find(x => x.Libre); if (!b) return; tBande = 0; enVol = b; proie = cible; var v = proie.Source - orc.transform.position; Gester(LANCER, Mathf.Clamp(Vector3.SignedAngle(orc.transform.forward, Vector3.ProjectOnPlane(v, Vector3.up), Vector3.up), -110, 110)); orc.sons.Bander(); break;
            case S.Tornade: if (Glisse || !orc.Tourner()) return; tornade.Commencer(); orc.sons.Tournoyer(0); break;
            case S.Salve: if (Glisse || tornade.Tourne || !orc.Tourner()) return; salve.Commencer(); break;
            case S.Acier: if (Glisse || tornade.Tourne || lien.Actif || acier.Tient || !orc.Tourner()) return; acier.Commencer(); break;
            case S.Lien: if (!cible || Glisse || !orc.Tourner()) return; lien.Commencer(cible); break;
            case S.Surf: if (!orc.Surfer(axe)) return; tornade.Lacher(.25f); tSurf = 0; passe = Partie.Passe(); attend = false; pas = 0; carre = 0; sillage.Commencer(); Lacher(); capVu = orc.transform.eulerAngles.y; orc.sons.Surfer(); Effet.Lancer(d.sorts[2], 0, orc.transform.position, orc.transform.rotation); Arene.I.Secouer(26, 33); break;
        }
        pret[k] = Time.time + Recharge(k); orc.Echauffer();
    }

    // ------------------------------------------------------------------ 1. the shout: a ring runs along the floor, the ones it reaches turn red and rush
    int rang; const float SILENCE = 5, SOUFFLE = 12;                                              // its level in a run of act 1, 0 in the free game; seconds without a spell for those who hear it; reach of the blast, for an orc of full size
    float tCri = 9, tOnde = 9; Vector3 centre; readonly HashSet<Ecorce> touches = new(); float porte = 1; float Rayon(float t) => 14.5f * porte * Ech * (1 - Mathf.Exp(-t * 3.3f));
    /// Ring in the mist. ts: age of the one of the slam, the younger wins.
    public bool Vague(out Vector4 v, float ts) { float t = tOnde; v = new Vector4(centre.x, centre.z, Rayon(t), Mathf.Exp(-t * 1.6f)); return t > 0 && t < Mathf.Min(ts, 4); }
    /// The same ring without the taunt: the end of the tornado.
    public void Balayer(Vector3 p) { centre = p; tOnde = .02f; porte = 1; }
    void Crier(float dt)
    {
        float t0 = tCri; tCri += dt; tOnde += dt; if (t0 < TENIR && tCri >= TENIR) { tOnde = tCri - TENIR; rang = Partie.En ? Partie.Palier(0) : 0; porte = rang > 0 ? 4 : 1; centre = orc.transform.position; touches.Clear(); Effet.Lancer(d.sorts[0], 0, centre, orc.transform.rotation); Arene.I.Secouer(26, 40); Arene.I.Percuter(centre + Vector3.up * (1.6f * Ech), .05f); if (rang > 1) orc.sons.Embraser(); if (rang > 2) Detoner(); }
        float w = tOnde; bool vif = w is > 0 and < 1.25f; anneau.enabled = vif; Shader.SetGlobalVector(ONDE, w is > 0 and < 5 ? new Vector4(centre.x, centre.z, Rayon(w), Mathf.Exp(-w * 1.05f)) : Vector4.zero);
        if (vif) { float ray = Rayon(w); anneau.transform.SetPositionAndRotation(centre, Quaternion.identity); anneau.transform.localScale = new Vector3(ray, Mathf.Lerp(.7f, 1.45f, w * 5) * Ech, ray); Attiser(anneau, Mathf.Min(w * 14, 1) * (1 - .85f * Mathf.InverseLerp(.35f, 1.25f, w))); }
        w = tCri - TENIR; if (mur.enabled = rang > 2 && w is > 0 and < .75f) { float ray = SOUFFLE * Ech * (1 - Mathf.Exp(-w * 9)); mur.transform.SetPositionAndRotation(centre, Quaternion.Euler(0, 70, 0)); mur.transform.localScale = new Vector3(ray, Mathf.Lerp(1.2f, 4.2f, w * 4) * Ech, ray); Attiser(mur, Mathf.Min(w * 25, 1) * (1 - Mathf.InverseLerp(.22f, .75f, w))); }
        if (tCri < TENIR || t0 > 1.4f) return; float r = Rayon(tCri - TENIR); foreach (var e in Ecorce.Tous) if (e.Vivant && Vector3.Distance(e.transform.position, centre) < r && !(rang > 0 && e.Dort) && touches.Add(e))
        {
            Vector3 v = (e.Buste - centre).normalized; if (rang == 0) { e.Provoquer(DUREE_RAGE); Souffler(e.Buste, v * 1.5f, 5, false, .5f); continue; }
            if (e.Mage) Souffler(e.Bois(0), v * 4 + Vector3.up, 9, true, .34f * e.Ech + .12f, .2f * e.Ech, 1, 1.5f); e.Provoquer(SILENCE * .9f); e.Taire(SILENCE); if (rang > 1) e.Embraser(); if (rang > 2 && Vector3.Distance(e.transform.position, centre) < SOUFFLE * Ech) e.Dechirer(centre, 3);      // the cold fire of those who cast is blown out
        }
    }
    /// Third level: what is close to him is blown apart, or bends and is thrown back. A wall of fire leaves with the ring.
    void Detoner()
    {
        orc.sons.FrapperSol(); Effet.Lancer(d.sorts[10], 0, centre, orc.transform.rotation).Taire("Pierres"); Arene.I.Secouer(56, 71); Arene.I.Ralentir(.35f, .22f); Ondes.Percer(centre, SOUFFLE * .6f * Ech, .5f * Ech);
        for (int i = 0; i < 40; i++) { var v = Quaternion.Euler(0, i * 9 + Random.Range(-5f, 5f), 0) * Vector3.forward; Escarbiller(centre + (v * 1.2f + Vector3.up * .8f) * Ech, v * (Random.Range(8f, 26f) * Ech), 2, .4f); }
    }

    /// Strength of a curtain.
    void Attiser(Renderer r, float f) { r.GetPropertyBlock(bloc); bloc.SetFloat(FORCE, f); r.SetPropertyBlock(bloc); }

    // ------------------------------------------------------------------ 2. armour: what it does is in Colosse.cs, the light and the heat are here
    /// Clawed while covered with stone: no step back, the claw breaks and the one who did it burns.
    public bool Riposter(Vector3 dir, Ecorce e)
    {
        if (!colosse.Tient) return false; Arene.I.Secouer(9, 14); orc.sons.Serrer(true); Vector3 p = orc.transform.position + (Vector3.up * 1.5f - dir * .62f) * Ech; colosse.Encaisser(p); Effet.Lancer(d.sorts[4], 0, p, Quaternion.LookRotation(-dir)); if (e && colosse.Brule) e.Bruler(-dir); return true;
    }
    static readonly string[] OS = { "spine_01", "spine_02", "spine_03", "neck", "head", "jaw", "L_clavicle", "L_arm_twist", "L_arm_upper", "L_arm_lower", "L_hand", "R_clavicle", "R_arm_upper", "R_arm_lower", "R_hand", "pelvis", "L_leg_upper", "L_leg_lower", "R_leg_upper", "R_leg_lower" }; float reste;
    void Bruler(float dt)
    {
        float f = colosse.Force, retour = colosse.Retour; bool b = f > 0; Shader.SetGlobalFloat(BRAISE, f); Vector3 ici = orc.transform.position; var fo = tornade.Foyer; if (salve.Foyer.y > fo.y) fo = salve.Foyer; Shader.SetGlobalVector(FOYER, fo.y > .85f * f ? new Vector4(ici.x, ici.z, fo.x * Ech, fo.y) : new Vector4(ici.x, ici.z, 2.9f * Ech, .85f * f));
        float cri = tCri < TENIR ? 0 : Mathf.Exp(-(tCri - TENIR) * 6), fl = Mathf.PerlinNoise(Time.time * 9, 2); Brasier = new Vector4(ici.x, ici.y + 1.1f * Ech, ici.z, f * (.030f + .020f * fl + .10f * retour) + .16f * cri + .05f * PoidsSurf + tornade.Lueur); if (salve.Feu.w > Brasier.w) Brasier = salve.Feu; if (acier.Feu.w > Brasier.w) Brasier = acier.Feu;
        if (sabre) { bloc.Clear(); bloc.SetFloat(CHALEUR, chaleur); float coupe = Mathf.Max(tornade.Chaud, salve.Chaud); bloc.SetFloat(COUPE, coupe); sabre.SetPropertyBlock(chaleur + coupe > .01f ? bloc : null); }
        lumiere.enabled = b || PoidsSurf > .01f; if (!b) { lumiere.transform.position = ici + (Vector3.up * .45f - orc.transform.forward * 1.9f) * Ech; lumiere.intensity = PoidsSurf * (3.2f + 2.4f * fl) * Ech * Ech; return; }
        Vector4 o = ici; o.w = .2f + colosse.Age * 6; Shader.SetGlobalVector(FEU, o);
        lumiere.transform.position = ici + (Vector3.up * .95f - orc.transform.forward * 1.1f) * Ech; lumiere.intensity = f * (.8f + .5f * fl + 4 * retour) * Ech * Ech;        // low and behind: from above it painted the stone orange
        reste += dt * (26 + 60 * retour) * f; for (; reste >= 1; reste--) { var a = os[Random.Range(0, OS.Length)]; Escarbiller(a.position, orc.Vitesse * .35f, 1, .3f); }
    }

    // ------------------------------------------------------------------ 3. the red strip
    float tBande = 9; Bande enVol; Ecorce proie, cible;
    /// The monster under the mouse, or the closest to it on the screen. One that is casting is easier to catch, and comes first when the mouse is on nobody.
    Ecorce Viser()
    {
        var cam = Arene.I.cam; Vector2 s = souris ?? (Mouse.current != null && Cursor.lockState != CursorLockMode.Locked ? Mouse.current.position.ReadValue() : new Vector2(cam.pixelWidth, cam.pixelHeight) / 2); Ecorce best = null, incante = null; float n = 1e9f, portee = PORTEE_BANDE * orc.Base, m = portee;
        foreach (var e in Ecorce.Tous)
        {
            if (!e.Vivant || e.Muet) continue; float dist = Vector3.Distance(e.transform.position, orc.transform.position); if (dist > portee) continue; var p = cam.WorldToScreenPoint(Vector3.Lerp(e.transform.position, e.Source, .75f)); if (p.z < 0) continue;
            float px = Vector2.Distance(p, s) * 1080 / cam.pixelHeight * (e.Incante ? .55f : 1); if (px < n) { n = px; best = e; } if (e.Incante && dist < m) { m = dist; incante = e; }
        }
        return incante && n > 190 ? incante : best;
    }
    void Lancer(float dt)
    {
        float t0 = tBande; tBande += dt; if (t0 >= TENIR || tBande < TENIR) return; if (!proie.Vivant) { pret[2] = Time.time; return; }
        enVol.Lancer(os[10], proie, DUREE_MUET, e => { bool brise = e.Museler(DUREE_MUET); orc.sons.Serrer(brise); Arene.I.Percuter(e.Source, brise ? .045f : .02f); Escarbiller(e.Source, Vector3.zero, 18, .3f); Souffler(e.Source, Vector3.zero, 7, false, .34f, .28f, .3f); if (brise) Arene.I.Ralentir(.45f, .14f); });
    }

    // ------------------------------------------------------------------ Space. The surf
    float tSurf = 9, pas, carre, capVu, chaleur; bool attend; int passe; public bool Glisse => tSurf < DUREE_SURF; public float TempsSurf => Mathf.Min(tSurf, .6f); public float PoidsSurf { get; private set; }
    /// Metres per second: a kick, then it runs out down to a little more than the run.
    public float VitesseSurf => Mathf.Lerp(22, 9, Mathf.SmoothStep(0, 1, tSurf / DUREE_SURF));
    /// A click leaves the blade at once for the first blow, already half armed. One given too early is kept.
    public bool Sauter(bool clic) { attend |= clic; if (!Glisse || !attend || tSurf < .13f) return false; tSurf = 9; return true; }
    void Glisser(float dt)
    {
        bool g = Glisse; tSurf += dt; chaleur = Mathf.MoveTowards(chaleur, g ? 1 : 0, dt / (g ? .14f : 1.1f)); PoidsSurf = Mathf.MoveTowards(PoidsSurf, g ? 1 : 0, dt / (g ? .07f : .13f)); float vire = dt > 0 ? Mathf.DeltaAngle(capVu, orc.transform.eulerAngles.y) / dt : 0; capVu = orc.transform.eulerAngles.y; carre = Mathf.Lerp(carre, g ? Mathf.Clamp(vire * -.10f, -22, 22) : 0, 1 - Mathf.Exp(-dt * 12)); orc.animator.transform.localRotation = Quaternion.Euler(0, 0, carre * PoidsSurf); Vector3 av = orc.transform.forward, ici = orc.transform.position; if (g || PoidsSurf > .9f) sillage.Suivre(ici - av * (.95f * Ech) + Vector3.up * .01f, av, g && Glisse ? Mathf.Min(tSurf * 9, 1) : 0, Ech); if (!g) return;
        pas += VitesseSurf * orc.Allure / Ech * dt; for (; pas > .42f; pas -= .42f) Effet.Lancer(d.sorts[1], 0, ici - av * ((.9f + pas) * Ech) + Vector3.up * .02f, orc.transform.rotation * Quaternion.Euler(0, Random.Range(-24f, 24f), 0));
        foreach (var c in Coeur.Tous) if (Vector3.Distance(c.transform.position + av * (-.6f * Ech), ici) < Coeur.LARGE + .70f * Ech) { c.Blesser(1, passe); break; }
        foreach (var e in Ecorce.Tous)                                                             // it mows what stands in the way, at the shins: his width, and the .45 m of a husk
        {
            if (!e.Debout) continue; var x = Quaternion.Inverse(orc.transform.rotation) * (e.transform.position - ici); float g2 = .45f * e.Ech; if (Mathf.Abs(x.x) > g2 + .70f * Ech || x.z < -g2 - .55f * Ech || x.z > g2 + 1.25f * Ech || e.Deja(passe)) continue;
            float c = x.x < 0 ? -1 : 1; orc.sons.Toucher(); Vector3 p = e.transform.position + Vector3.up * (.62f * Ech); Effet.Lancer(d.demesure[5], 3, p, orc.transform.rotation); e.Trancher(3, p, (Vector3.up + av * -.35f).normalized, orc.transform.rotation * Quaternion.Euler(0, 72 * c, 0));   // from its third frame: no flash, the orc stays visible
            Arene.I.Percuter(p, .016f); Arene.I.Secouer(9, 13);
        }
    }

    // ------------------------------------------------------------------ gestures
    /// t, left arm (upper, lower: directions in the frame of the orc), weight of the arm, back bend, twist, chin, jaw.
    public readonly struct Cle { public readonly float t, w, dos, vrille, tete, gueule; public readonly Vector3 haut, bas; public Cle(float t, Vector3 haut, Vector3 bas, float w, float dos, float vrille, float tete, float gueule) { this.t = t; this.haut = haut; this.bas = bas; this.w = w; this.dos = dos; this.vrille = vrille; this.tete = tete; this.gueule = gueule; } }
    static readonly Cle[] CRI = { new(0, new(-.6f, -.8f, .1f), new(0, -.4f, .9f), 0, 0, 0, 0, 0), new(.09f, new(-.5f, -.7f, .45f), new(.45f, .35f, .8f), .9f, 24, 0, 16, 0), new(.16f, new(-.95f, -.05f, -.30f), new(-.70f, .30f, .60f), 1, -20, 0, -20, 30), new(.24f, new(-.95f, -.18f, -.38f), new(-.80f, .10f, .55f), 1, -26, 0, -24, 34), new(.46f, new(-.92f, -.28f, -.30f), new(-.75f, 0, .62f), 1, -20, 0, -16, 28), new(.70f, new(-.6f, -.8f, 0), new(0, -.4f, .9f), 0, 0, 0, 0, 0) };
    static readonly Cle[] FRAPPE = { new(0, new(-.6f, -.8f, .1f), new(0, -.4f, .9f), 0, 0, 0, 0, 0), new(.10f, new(-.45f, -.62f, .62f), new(.85f, .42f, .25f), 1, 16, 8, 10, 0), new(.17f, new(-.50f, -.66f, .52f), new(.88f, .30f, .25f), 1, -4, 0, -6, 14), new(.34f, new(-.86f, -.50f, -.10f), new(-.62f, -.72f, .30f), 1, -17, -8, -14, 26), new(.58f, new(-.6f, -.8f, 0), new(0, -.4f, .9f), 0, 0, 0, 0, 0) };
    static readonly Cle[] LANCER = { new(0, new(-.6f, -.8f, .1f), new(0, -.4f, .9f), 0, 0, 0, 0, 0), new(.08f, new(-.80f, .20f, -.55f), new(-.10f, .85f, -.50f), 1, -8, -13, 0, 0), new(.15f, new(-.20f, .10f, .97f), new(.05f, .06f, 1), 1, 14, 13, 0, 12), new(.30f, new(-.25f, .04f, .96f), new(.05f, .12f, .98f), 1, 12, 11, 0, 8), new(.44f, new(-.75f, -.35f, -.30f), new(-.15f, .20f, .96f), 1, -8, -12, -4, 16), new(.70f, new(-.6f, -.8f, 0), new(0, -.4f, .9f), 0, 0, 0, 0, 0) };
    /// The whip: far back over the shoulder, cracked forward, held out while the thread runs. Then the whole back pulls.
    public static readonly Cle[] CLAQUE = { new(0, new(-.6f, -.8f, .1f), new(0, -.4f, .9f), 0, 0, 0, 0, 0), new(.07f, new(-.62f, .55f, -.56f), new(-.20f, .60f, -.78f), 1, -15, -24, -4, 0), new(.17f, new(-.12f, .30f, .95f), new(.06f, -.10f, 1), 1, 20, 22, 2, 16), new(.28f, new(-.22f, .02f, .98f), new(.02f, -.04f, 1), 1, 14, 17, 0, 10), new(1.4f, new(-.25f, 0, .97f), new(.02f, .02f, 1), 1, 11, 14, 0, 6), new(1.7f, new(-.6f, -.8f, 0), new(0, -.4f, .9f), 0, 0, 0, 0, 0) };
    public static readonly Cle[] TIRER = { new(0, new(-.25f, 0, .97f), new(.02f, .02f, 1), 1, 12, 15, 0, 6), new(.06f, new(-.16f, .06f, .98f), new(.04f, .04f, 1), 1, 22, 24, 4, 0), new(.20f, new(-.66f, -.18f, -.73f), new(-.35f, .12f, .93f), 1, -24, -36, -16, 28), new(.40f, new(-.70f, -.30f, -.64f), new(-.40f, .20f, .89f), 1, -17, -28, -10, 20), new(.80f, new(-.6f, -.8f, 0), new(0, -.4f, .9f), 0, 0, 0, 0, 0) };
    Cle[] geste; float tGeste = 9, versCible;
    public void Gester(Cle[] g, float angle) { geste = g; tGeste = 0; versCible = angle; }
    /// The arm keeps pointing there.
    public void Vers(Vector3 p) => versCible = Mathf.Clamp(Vector3.SignedAngle(orc.transform.forward, Vector3.ProjectOnPlane(p - orc.transform.position, Vector3.up), Vector3.up), -110, 110);
    /// Over the pose of the moment. While a blow or the surf holds the body, the arm is left alone.
    public void Poser(float dt)
    {
        if (geste == null) return; tGeste += dt; if (tGeste >= geste[^1].t) { geste = null; return; } int i = 1; while (tGeste >= geste[i].t) i++; Cle a = geste[i - 1], b = geste[i]; float k = Mathf.SmoothStep(0, 1, (tGeste - a.t) / (b.t - a.t)), libre = 1 - Mathf.Max(Mathf.Max(orc.Poids, PoidsSurf), tornade.Poids, salve.Poids, acier.Poids); float L(float x, float y) => Mathf.Lerp(x, y, k);
        var R = orc.transform.rotation; Vector3 lat = R * Vector3.right; float dos = L(a.dos, b.dos) * (.4f + .6f * libre), vr = L(a.vrille, b.vrille) * libre, tr = geste == CRI && tGeste is > .16f and < .5f ? 1.2f * Mathf.Sin(tGeste * 95) : 0; void Tourner(int o, float ang, Vector3 axe) => os[o].rotation = Quaternion.AngleAxis(ang, axe) * os[o].rotation;
        for (int o = 0; o < 3; o++) { Tourner(o, dos / 3, lat); Tourner(o, vr / 3, Vector3.up); } Tourner(3, (L(a.tete, b.tete) + tr) * .4f - dos * .30f, lat); Tourner(4, (L(a.tete, b.tete) + tr) * .6f - dos * .30f - vr * .1f, lat); Tourner(5, L(a.gueule, b.gueule), lat);
        float w = L(a.w, b.w) * libre; if (w < .001f) return; var S = R * Quaternion.Euler(0, versCible, 0); void Pointer(int o, int fin, Vector3 vers, int jumeau) { var q = Quaternion.Slerp(Quaternion.identity, Quaternion.FromToRotation(os[fin].position - os[o].position, S * vers), w); os[o].rotation = q * os[o].rotation; if (jumeau >= 0) os[jumeau].rotation = q * os[jumeau].rotation; }
        Pointer(8, 9, Vector3.Slerp(a.haut, b.haut, k), 7); Pointer(9, 10, Vector3.Slerp(a.bas, b.bas, k), -1);
    }
    /// Once per frame, before the orc takes his pose.
    public void Avancer(float dt) { Crier(dt); Lancer(dt); Glisser(dt); colosse.Avancer(dt); tornade.Avancer(dt); salve.Avancer(dt); lien.Avancer(dt); acier.Avancer(dt); }
    void LateUpdate()
    {
        float dt = Time.deltaTime; if (dt <= 0 || !orc) return; salve.Dessiner(dt); acier.Dessiner(dt); colosse.Dessiner(dt); Bruler(dt); tornade.Dessiner(dt); lien.Dessiner(dt);
        foreach (var e in Ecorce.Tous) if (e.Mage && !e.Tu && Random.value < dt * 26) Souffler(e.Bois(Random.Range(-1f, 1f)), e.Vitesse * .85f, 1, !e.Provoque, .26f, .03f, .28f, .6f);   // cold fire in the antlers: this one casts
    }

    // ------------------------------------------------------------------ what Fil.cs shows
    /// Seconds before a spell of the hero on stage is ready again.
    public float Attente(int i) => i < Raccourcis.ORC ? Mathf.Max(0, pret[i] - Time.time) : i == Raccourcis.RAYON && orc.veuve ? orc.veuve.rayon.Attente : 0;
    public static float Recharge(int i) => RECHARGE[i] * (i == (int)S.Cri && Partie.En ? 1 + .5f * (Partie.Palier(i) - 1) : i is (int)S.Tornade or (int)S.Salve or (int)S.Acier ? new[] { .45f, .7f, 1 }[Partie.Palier(i) - 1] : 1);      // a small one comes back sooner
}
