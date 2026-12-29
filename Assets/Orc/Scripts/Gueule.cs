using System.Collections.Generic;
using UnityEngine;

/// The mouth: the objective of the ossuary. The skull lies there, dead. When he has filled a third of the bar it wakes up: it lifts itself off the ground on two big roots, its sockets light up, and everything comes out of its mouth. From time to time it draws its breath, then blows: what stands in the middle is pushed back, him too, unless a rib shelters him. He goes up to it and cuts the two roots, strand by strand; at the first one it sags on that side and throws up big ones, at the second it falls shut on those that were coming out, and nothing comes any more. See Attache below, and Partie.cs for the bar and the cards.
/// A first version to be played: the skull and the roots are pieces of the ossuary (blender/acte1_os/scripts/ossuaire.py), moved from here. It makes no sound of its own.
public class Gueule : MonoBehaviour
{
    public static Gueule I; const int LIEU = 2; const float SEUIL = 1 / 3f, EVEIL = 2.6f, OUVERT = 12.5f, CLAQUE = .24f;      // share of the bar that wakes it; seconds to open; degrees; seconds to fall shut
    // in the frame of the place: the nape it turns around, the way its nose points, its two sockets, the inside of the mouth, the ground in front of it
    static readonly Vector3 NUQUE = new(20, 3, 40), NEZ = new(-.777f, 0, -.63f), FOND = new(9.8f, 1, 32.4f), DEVANT = new(2.6f, 0, 26.6f); static readonly Vector3[] YEUX = { new(11.57f, 5.85f, 37.46f), new(14.47f, 6.09f, 33.64f) };
    static readonly Vector3[] BOUT = { new(5.7f, 29.7f, 1.2f), new(7.1f, 30.9f, 1.7f) };                                    // the nose on the ground, while it is shut: x, z, radius
    enum Etat { Rien, Veille, Eveil, Ouverte, Close } Etat etat; float t, angle, vAngle, roulis, vRoulis, butRoulis, yeux, cycle; Transform pivot; readonly List<Attache> attaches = new(); readonly MeshRenderer[] halos = new MeshRenderer[2]; Light lueur; MaterialPropertyBlock bloc; Lieu lieu; static readonly int FORCE = Shader.PropertyToID("_Force");
    /// Key G: does it blow? To compare.
    public static bool Vent = true;
    /// Things come out of it. It has fallen shut for good.
    public bool Beante => etat == Etat.Ouverte; public bool Close => etat == Etat.Close;
    /// What it still holds of the bar, in parts: its sleep, then each of its roots.
    public int Reste => etat switch { Etat.Veille => 3, Etat.Eveil => 2, Etat.Ouverte => attaches.FindAll(a => a.Tient).Count, _ => 0 };
    /// The ground where one fights for the roots.
    public static bool Devant(Vector3 p) => Vector3.Distance(p, Acte1.TABLE[LIEU].centre + Acte1.TABLE[LIEU].sens * new Vector3(4, 0, 26)) < 9.5f;
    Vector3 Monde(Vector3 p) => Acte1.TABLE[LIEU].centre + Acte1.TABLE[LIEU].sens * p;

    void Awake()
    {
        I = this; bloc = new(); lieu = Acte1.TABLE[LIEU].lieu; pivot = new GameObject("Gueule").transform; pivot.SetParent(lieu.transform, false); pivot.localPosition = NUQUE; foreach (var n in new[] { "Crane", "Ramure_D", "Ramure_G" }) lieu.transform.Find(n).SetParent(pivot, true);
        foreach (var c in "GD") { var a = new GameObject("Attache " + c).AddComponent<Attache>(); a.transform.SetParent(lieu.transform, false); a.Prendre(lieu.transform, "Racine_" + c, c == 'G' ? -1 : 1); attaches.Add(a); }
        var halo = Resources.Load<Coeur>("Acte1/Coeur").halo; for (int i = 0; i < 2; i++) { halos[i] = Instantiate(halo, pivot); halos[i].name = "Oeil"; halos[i].transform.position = Monde(YEUX[i]); halos[i].enabled = false; }
        lueur = new GameObject("Lueur").AddComponent<Light>(); lueur.transform.SetParent(lieu.transform, false); lueur.transform.localPosition = FOND + Vector3.up * 1.4f; lueur.type = LightType.Point; lueur.color = new Color(.16f, .95f, .80f); lueur.range = 13; lueur.shadows = LightShadows.None; lueur.enabled = false;
    }
    void OnDestroy() { if (I == this) I = null; }
    /// Nothing is played here: a skull among the bones.
    public void Dormir() { etat = Etat.Rien; t = angle = vAngle = roulis = vRoulis = butRoulis = yeux = 0; foreach (var a in attaches) a.Rentrer(); Barrer(); Tourner(); }
    public void Veiller() { Dormir(); etat = Etat.Veille; }
    void Barrer()
    {
        var l = new List<Vector3>(); void Disque(Vector3 p, float r) => l.Add(new(p.x, p.z, r)); if (etat is Etat.Rien or Etat.Veille or Etat.Close) foreach (var b in BOUT) Disque(Monde(new(b.x, 0, b.y)), b.z); foreach (var a in attaches) if (a.Tient) Disque(a.transform.position, .85f); Acte1.I.Barrer(this, l.ToArray());
    }
    /// One of them comes out of the mouth instead of the mist, once it is open and he is near enough to see it. poste: one of the big ones it throws up when a root is cut.
    public static bool Crache(Ecorce e, bool chef, bool poste)
    {
        if (!I || !I.Beante || chef || !Partie.En) return false; float loin = Vector3.Distance(Orc.I.transform.position, I.Monde(DEVANT)); if (loin > (poste ? 24 : 17) || !poste && Random.value > .85f) return false;
        Vector3 cote = Vector3.Cross(Vector3.up, NEZ), de = FOND + cote * Random.Range(-1.3f, 1.3f), vers = DEVANT + cote * Random.Range(-3.6f, 3.6f) + NEZ * Random.Range(-1f, e.rodeur ? 5f : 1.5f); bool petit = e.Ech < .6f && !e.rodeur; e.Cracher(I.Monde(de), Acte1.Retenir(I.Monde(vers), .6f), e.rodeur ? Ecorce.GRAND : e.H); if (petit) e.Enchanter(Partie.Lance(e)); return true;
    }
    /// One of its roots is cut.
    public void Lacher(Attache a, int cote)
    {
        Barrer(); var p = a.transform.position; bool fin = Reste == 0; var pres = Ecorce.Tous.FindAll(e => e.Vivant && Vector3.Distance(e.transform.position, p) < 4); foreach (var e in pres) e.Souffler(p, 4); if (!fin) { butRoulis = cote * 7; vRoulis += cote * 30; vAngle -= 26; Partie.I.Trancher(p, 3); cycle = -3; return; }
        etat = Etat.Close; t = 0; Partie.I.Trancher(p, 0); Partie.I.Gagner(1);      // it falls: see Update
    }

    const float CYCLE = 15, INSPIRE = 1.8f, SOUFFLE = 1.5f;
    void Update()
    {
        if (etat == Etat.Rien) return; float dt = Time.deltaTime, avant = t; t += dt; var A = Arene.I;
        if (etat == Etat.Veille) { if (Partie.I.Barre >= SEUIL) { etat = Etat.Eveil; t = 0; Barrer(); A.Secouer(26, 70); A.Percuter(Monde(DEVANT), .05f); foreach (var a in attaches) a.Lever(); Barrer(); Orc.I.Reprendre(.35f); } return; }
        if (etat == Etat.Eveil) { yeux = Mathf.MoveTowards(yeux, 1, dt / .7f); if ((int)(avant * 3) != (int)(t * 3)) { A.Secouer(9, 20); Orc.I.sorts.Souffler(Monde(FOND + Vector3.up), Monde(DEVANT) - Monde(FOND), 26, true, 1.1f, 1.6f, .4f, 1.6f); } if (t >= EVEIL) { etat = Etat.Ouverte; t = 0; cycle = 6; Ecorce.Tous.FindAll(e => e.rodeur && e.Vivant && Vector3.Distance(e.transform.position, Orc.I.transform.position) > 9).ForEach(e => e.Naitre()); } }
        float d = Mathf.Min(dt, .03f), but = etat == Etat.Close ? 0 : OUVERT * Mathf.SmoothStep(0, 1, etat == Etat.Eveil ? t / EVEIL : 1);
        if (etat == Etat.Close) Claquer(avant, dt); else { vAngle += ((but - angle) * 60 - vAngle * 9) * d; angle += vAngle * d; vRoulis += ((butRoulis - roulis) * 46 - vRoulis * 5) * d; roulis += vRoulis * d; }
        if (etat == Etat.Ouverte) Respirer(dt); Tourner();
    }
    /// It falls shut on those that are coming out.
    void Claquer(float avant, float dt)
    {
        if (t < CLAQUE) { float k = t / CLAQUE; angle = Mathf.Lerp(OUVERT, -.6f, k * k); roulis = Mathf.Lerp(butRoulis, 0, k); return; } angle = -.6f + 1.1f * Mathf.Abs(Mathf.Sin((t - CLAQUE) * 13)) * Mathf.Exp(-(t - CLAQUE) * 6); roulis = 0; yeux = Mathf.MoveTowards(yeux, 0, dt / 1.8f); if (avant >= CLAQUE) return;
        Vector3 p = Monde(DEVANT + NEZ * -2); Barrer(); Arene.I.Ralentir(.25f, .4f); Arene.I.Secouer(56, 90); Arene.I.Percuter(p + Vector3.up, .08f); Partie.Eclats(p + Vector3.up * .3f, Vector3.up, 2.2f); Orc.I.sorts.Souffler(p + Vector3.up * .2f, Vector3.up * .5f, 18, true, .45f, 2.2f, .6f);      // bone on earth: the root has already burst in cyan
        foreach (var e in Ecorce.Tous.FindAll(e => e.Vivant && (Vector3.Distance(e.transform.position, p) < 6.5f || Vector3.Distance(e.transform.position, Monde(FOND)) < 6))) e.Souffler(p, 9);
    }
    /// In, then out. Behind a rib there is no wind.
    void Respirer(float dt)
    {
        if (!Vent && cycle < CYCLE) { cycle = Mathf.Min(cycle + dt, CYCLE - INSPIRE - .1f); yeux = Mathf.MoveTowards(yeux, 1, dt); return; } cycle += dt; float u = cycle - (CYCLE - INSPIRE); Vector3 m = Monde(FOND + Vector3.up * .8f), vers = (Monde(DEVANT) - Monde(FOND)).normalized; vers.y = 0; if (u < 0) { yeux = Mathf.MoveTowards(yeux, 1, dt); return; }
        if (u < INSPIRE)      // the warning: its eyes swell, the dust runs to it
        {
            yeux = 1 + 1.6f * u / INSPIRE; for (int i = 0; i < 3; i++) { var p = m + Quaternion.Euler(0, Random.Range(-50f, 50f), 0) * vers * Random.Range(5f, 12f) + Vector3.up * Random.Range(-.6f, .8f); Orc.I.sorts.Souffler(p, (m - p) * 1.5f, 1, true, .30f, .3f, 0, 1.6f); } return;
        }
        u -= INSPIRE; if (u > SOUFFLE) { cycle = 0; return; } yeux = 2.6f - 1.6f * u / SOUFFLE; float force = Mathf.Sin(Mathf.PI * Mathf.Clamp01(u / SOUFFLE + .12f)); if (u < dt * 1.5f) Arene.I.Secouer(9, 60);
        for (int i = 0; i < 7; i++) { var q = Quaternion.Euler(0, Random.Range(-46f, 46f), 0) * vers; Orc.I.sorts.Souffler(m + q * Random.Range(1f, 20f) + Vector3.up * Random.Range(-1.2f, 1.2f), q * 15, 1, true, .42f, .5f, 0, 1.5f); }
        if (Pousse(Orc.I.transform.position, m, out var v) && !Orc.I.sorts.colosse.Tient) Orc.I.Pousser(v * force); foreach (var e in Ecorce.Tous) if (e.Vivant && Pousse(e.transform.position, m, out v)) e.Pousser(v * (force * .9f));
    }
    /// How hard the breath pushes there. False behind something that stops the feet, and off to its sides.
    static bool Pousse(Vector3 p, Vector3 m, out Vector3 v)
    {
        v = p - m; v.y = 0; m.y = p.y = 0; float l = v.magnitude; v /= Mathf.Max(l, .1f); if (l > 32 || l < 2) return false; foreach (var o in Acte1.I.Obstacles) { float x = o.x - m.x, z = o.y - m.z, s = x * v.x + z * v.z; if (s > 4 && s < l && s > l - 7 && Mathf.Abs(x * v.z - z * v.x) < o.z) return false; }
        v *= Mathf.Lerp(6.4f, 3.2f, l / 32); return true;
    }
    void Tourner()
    {
        var axe = Vector3.Cross(Vector3.up, NEZ); pivot.localRotation = Quaternion.AngleAxis(-angle, axe) * Quaternion.AngleAxis(roulis, NEZ); lueur.enabled = yeux > .01f; lueur.intensity = 2.4f * yeux * (.85f + .15f * Mathf.Sin(Time.time * 3.1f));
    }
    void LateUpdate()
    {
        var cam = Arene.I.cam.transform; foreach (var h in halos)
        {
            if (!(h.enabled = yeux > .01f)) continue; Vector3 v = h.transform.position - cam.position; h.transform.rotation = cam.rotation; h.transform.localScale = Vector3.one * (3.4f + .05f * v.magnitude) * Mathf.Sqrt(yeux); bloc.SetFloat(FORCE, 1.5f * yeux * (.9f + .1f * Mathf.Sin(Time.time * 7))); h.SetPropertyBlock(bloc);
        }
    }
}

/// One of the two roots that hold the mouth open: five strands around each other. It is struck like a heart, by the blade and by all the spells; each fifth of its life breaks a strand, which falls outwards.
public class Attache : Coeur
{
    const float FORCE_PLEINE = 9, TOMBE = 1.1f, FOND = 2; readonly List<MeshRenderer> brins = new(); readonly float[] casse = new float[5]; readonly Vector3[] chute = new Vector3[5]; Material entier5, fondu5; MaterialPropertyBlock b5; Light braise; MeshRenderer halo; int cote, tombes; float leve; bool dehors; static readonly int FONDU01 = Shader.PropertyToID("_Fondu01"), FORCE5 = Shader.PropertyToID("_Force");
    protected override float Entiere => FORCE_PLEINE * Partie.FIN * Partie.FIN * Partie.FIN;
    /// It is there and not cut yet.
    public bool Tient => dehors && mort < 0;
    void Awake() { b5 = new(); braise = new GameObject("Lueur").AddComponent<Light>(); braise.transform.SetParent(transform, false); braise.type = LightType.Point; braise.color = new Color(.16f, .95f, .80f); braise.range = 4.5f; braise.shadows = LightShadows.None; braise.enabled = false; halo = Instantiate(Resources.Load<Coeur>("Acte1/Coeur").halo, transform); halo.enabled = false; }
    /// Its strands, among the pieces of the place. cote: on which side the skull will sag.
    public void Prendre(Transform sous, string nom, int cote) { this.cote = cote; for (int i = 0; i < 5; i++) { var r = sous.Find(nom + i).GetComponent<MeshRenderer>(); if (i == 0) transform.position = new(r.transform.position.x, 0, r.transform.position.z); r.transform.SetParent(transform, true); brins.Add(r); } entier5 = brins[0].sharedMaterial; fondu5 = Acte1.I.Fondre(entier5); Rentrer(); }
    /// Under the ground, as if it had never been there.
    public void Rentrer() { Tous.Remove(this); dehors = false; mort = -1; tombes = 0; System.Array.Fill(casse, -1); foreach (var r in brins) r.enabled = false; if (braise) braise.enabled = halo.enabled = false; }
    /// It grows out of the ground, and lifts the skull.
    public void Lever() { Rentrer(); dehors = true; leve = 0; vie = Entiere; coup = 0; Tous.Add(this); for (int i = 0; i < 5; i++) { brins[i].enabled = true; brins[i].sharedMaterial = entier5; brins[i].transform.localRotation = Quaternion.identity; } Suivre(0); }
    protected override void Marquer(float force, Vector3 vers) { while (vie > 0 && tombes < 4 && 1 - Vie > (tombes + .99f) / 5) Casser(tombes++, vers); }
    void Casser(int i, Vector3 vers)
    {
        var d = Quaternion.Euler(0, i * 72, 0) * Vector3.forward; var l = Arene.I.cam.transform.position - transform.position; l.y = 0; l.Normalize(); chute[i] = Vector3.Dot(d, l) > 0 ? Vector3.Reflect(d, l) : d;      // never across the picture
        casse[i] = 0; brins[i].sharedMaterial = fondu5; Vector3 p = transform.position + Vector3.up * 1.3f; Orc.I.sons.Rompre(); Partie.Eclats(p, vers, 1.5f); Orc.I.sorts.Souffler(p, Vector3.up, 16, true, .34f, .25f); Arene.I.Percuter(p, .045f); Arene.I.Secouer(26, 38); Arene.I.Ralentir(.25f, .20f);
    }
    protected override void Mourir()
    {
        mort = 0; Tous.Remove(this); for (; tombes < 5; tombes++) if (casse[tombes] < 0) Casser(tombes, Vector3.up); var p = transform.position; Orc.I.sons.Effort(); Orc.I.sons.FrapperSol(); Arene.I.Ralentir(.28f, .34f); Arene.I.Secouer(56, 74); Effet.Lancer(Orc.I.donnees.sorts[5], 0, p + Vector3.up, Quaternion.LookRotation(Vector3.up), 1.3f); Gueule.I.Lacher(this, cote);
    }
    void LateUpdate() { if (dehors) Suivre(Time.deltaTime); }
    void Suivre(float dt)
    {
        bool pres = Vector3.Distance(transform.position + Vector3.up * 2, Arene.I.cam.transform.position) < 9; leve = Mathf.Min(1, leve + dt / 2.2f); coup = Mathf.MoveTowards(coup, 0, dt * 4); float h = Mathf.SmoothStep(0, 1, leve); bool vu = false; for (int i = 0; i < 5; i++)
        {
            var t = brins[i].transform; if (!brins[i].enabled) continue; vu = true; var q = Quaternion.AngleAxis(3 * coup * Mathf.Sin(Time.time * 61 + i), Vector3.right); float bas = 0;
            if (casse[i] >= 0) { casse[i] += dt; float k = Mathf.Min(1, casse[i] / TOMBE); q = Quaternion.AngleAxis(86 * k * k, Vector3.Cross(Vector3.up, chute[i])); bas = .3f * k; b5.SetFloat(FONDU01, casse[i] < TOMBE ? 2 : Mathf.InverseLerp(FOND, TOMBE, casse[i])); brins[i].SetPropertyBlock(b5); if (casse[i] > FOND) { brins[i].enabled = false; brins[i].SetPropertyBlock(null); } }
            else { brins[i].sharedMaterial = pres ? fondu5 : entier5; b5.SetFloat(FONDU01, 2); brins[i].SetPropertyBlock(pres ? b5 : null); }      // he stays in sight behind it: a window, see Fondre in Acte1_Os.shader
            t.localPosition = Vector3.down * (bas + 5.2f * (1 - h)); t.localRotation = q;
        }
        // lit from the side one comes from, and the mist behind it, stronger from afar: it has to be found, and told from a tree
        Vector3 c = transform.position + Vector3.up * 1.6f, v = c - Arene.I.cam.transform.position; float l = v.magnitude, f = (.8f + .15f * Mathf.Sin(Time.time * 2.4f + cote) + 1.2f * (1 - Vie) + 3 * coup * coup) * h; v /= l; braise.transform.position = c - new Vector3(v.x, 0, v.z) * 1.5f; braise.enabled = halo.enabled = mort < 0 && h > .1f; braise.intensity = .8f * f;
        halo.transform.SetPositionAndRotation(c + v * 1.4f, Arene.I.cam.transform.rotation); halo.transform.localScale = new Vector3(4.6f, 6.4f, 1); b5.SetFloat(FORCE5, f * Mathf.Lerp(.08f, .34f, Mathf.InverseLerp(6, 24, l))); halo.SetPropertyBlock(b5); if (mort >= 0 && !vu) dehors = false;
    }
}
