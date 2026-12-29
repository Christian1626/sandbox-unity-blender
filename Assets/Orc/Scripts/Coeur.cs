using System.Collections.Generic;
using UnityEngine;

/// The three hearts that beat in the black lake and feed the roots that close the way out. Each holds a part of the growth of the place, that nothing else gives: he has to go and cut all three. A heart that dies blows away what stands around it, gives a card and some life, and big husks come up out of the water around it, more of them each time.
/// It shows what it has taken: each blow throws it back and tears plates of bark off it, down to the bare wood full of light, and the four roots that hold it break one after the other: it sags, and the fifth part of its life is the last.
/// A heart of bark hung between three dead trunks, that beats and shines through its cracks: blender/acte1_bois/scripts/coeur.py, Acte1_Bois.shader (_B_COEUR), menu Orc > Acte 1 > Coeur.
public class Coeur : MonoBehaviour
{
    public static readonly List<Coeur> Tous = new(); public const float PART = .15f; public const float HAUT = 1.25f; const int NB = 3, LOURDS = 7; public const float LARGE = 1.35f; const float RAYON = .80f, VIE = 10, SOUFFLE = 5, FIN = 3.2f;      // the living ones; metres; blows of the sword at the size he starts with; seconds the wood takes to fall. LOURDS: no more big husks than that at once, or they hide him
    static readonly Vector3[] OU = { new(-19, 0, -2), new(19, 0, -8), new(3, 0, 21) }, PIEDS = { new(-1.44f, 0, -.74f), new(1.45f, 0, -.84f), new(0, 0, 1.55f) };      // in the frame of the lake; feet of its trunks, same numbers as in coeur.py
    public float Vie => vie / Entiere; protected virtual float Entiere => VIE * Partie.DEBUT * Partie.DEBUT * Partie.DEBUT; public int Tenue => LIENS - casses; protected float vie, coup, mort = -1; float dernier = -9, temps; readonly HashSet<int> passes = new();
    const int LIENS = 4, PLAIES = 12; static readonly Vector3 TETE = new(0, 2.35f, .05f), CENTRE = new(0, 1.286f, 0); static readonly Vector3[] CASSE = { new(-.85f, 1.32f, -.33f), new(.80f, 1.46f, -.43f), new(-.39f, 2.03f, -.28f), new(.27f, 2.12f, -.22f) };      // what it hangs from; its middle; where its roots break: printed by coeur.py
    readonly Vector4[] plaies = new Vector4[PLAIES]; int nPlaies, casses, sens; Vector4 liens; Vector2 pente, vPente; float bas, vBas, goutte;      // how it hangs: how far its foot is pushed, in radians, and how low it has come
    /// All three alive again, at the start of a run. They face the middle of the lake.
    public static void Planter() { Oter(); var l = Acte1.TABLE[0]; foreach (var x in OU) { var c = Instantiate(Resources.Load<Coeur>("Acte1/Coeur")); c.transform.SetPositionAndRotation(l.centre + l.sens * x, l.sens * Quaternion.LookRotation(x)); c.vie = VIE * Partie.DEBUT * Partie.DEBUT * Partie.DEBUT; Tous.Add(c); } Barrer(); }
    /// As if they had never been there.
    public static void Oter() { foreach (var c in FindObjectsByType<Coeur>()) if (c is not (Attache or Prise)) Destroy(c.gameObject); Tous.RemoveAll(c => c is not (Attache or Prise)); Barrer(); }
    static void Barrer() { var d = new List<Vector3>(); foreach (var c in Tous) { var p = c.transform.position; d.Add(new(p.x, p.z, RAYON)); foreach (var x in PIEDS) { p = c.transform.TransformPoint(x); d.Add(new(p.x, p.z, .28f)); } } Acte1.I.Barrer(typeof(Coeur), d.ToArray()); }
    /// The one a blow of his would reach from where he stands, null for none. Not the guardian: the blade has to meet him, see Gardien.Rencontrer. LARGE: its trunks count, or he would strike in vain from behind one.
    public static Coeur Devant(Orc o) { foreach (var c in Tous) { if (c is Prise) continue; var x = c.transform.position - o.transform.position; x.y = 0; if (x.magnitude < LARGE + 2.4f * o.Taille && Vector3.Dot(o.transform.forward, x.normalized) > .4f) return c; } return null; }
    /// force: how many blows of the sword it is worth. n: the number of this blow, 0 for what bites again and again.
    public virtual void Blesser(float force, int n = 0)
    {
        if (mort >= 0 || (n == 0 ? Time.time < dernier + .3f : !passes.Add(n))) return; bool coupe = n != 0; dernier = Time.time; vie -= force * Partie.Coup; coup = 1; Vector3 vers = Orc.I.transform.position - transform.position, p; vers.y = 0; vers.Normalize(); p = transform.position + vers * (RAYON * .8f) + Vector3.up * Mathf.Max(.55f * Orc.I.Taille, .7f);
        Effet.Lancer(Orc.I.donnees.demesure[5], 3, p, Quaternion.LookRotation(vers), .6f); Partie.Eclats(p, vers, coupe ? .8f : .5f); if (coupe) { Orc.I.sons.Entamer(); Arene.I.Percuter(p, .030f); Arene.I.Secouer(9, 18); Arene.I.Ralentir(.40f, .10f); } else Orc.I.sons.Toucher();      // time only slows on a blow: a spell that bites on and on would stutter
        Marquer(force, vers); if (vie <= 0) Mourir();
    }
    /// What this blow does to its look.
    protected virtual void Marquer(float force, Vector3 vers)
    {
        if (nPlaies == 0) sens = Random.Range(0, 2); var l = transform.InverseTransformDirection(vers); vPente -= new Vector2(l.x, l.z) * (1.3f * Mathf.Sqrt(Mathf.Clamp(force, .3f, 2.5f))); while (nPlaies < Mathf.Min(PLAIES, Mathf.CeilToInt((1 - Vie) * PLAIES))) Ecorcher(l); while (vie > 0 && casses < LIENS && 1 - Vie > (casses + .99f) / (LIENS + 1)) Casser(casses++);
    }
    /// Plates of bark fly off on the side of the blow, where they still are.
    void Ecorcher(Vector3 l)
    {
        Vector3 ou = l; float note = 9; for (int i = 0; i < 16; i++) { var d = (Quaternion.Euler(0, Random.Range(-75f, 75f), 0) * l + Vector3.up * Random.Range(-.8f, .6f)).normalized; float x = 0; for (int j = 0; j < nPlaies; j++) x = Mathf.Max(x, Vector3.Dot(plaies[j], d)); if (x < note) { note = x; ou = d; } }
        plaies[nPlaies++] = new(ou.x, ou.y, ou.z, .001f); Vector3 p = corps.transform.TransformPoint(CENTRE + ou * .46f), v = corps.transform.TransformDirection(ou); Partie.Eclats(p, v, .85f); Orc.I.sorts.Souffler(p, v * 1.6f, 9, true, .24f, .10f, .2f);
    }
    /// One of its roots breaks, the low ones first.
    void Casser(int n)
    {
        int k = n / 2 * 2 + (n + sens) % 2; liens[k] = .001f; Vector3 p = transform.TransformPoint(CASSE[k]), v = Vector3.ProjectOnPlane(p - transform.position, Vector3.up).normalized; vBas += 1.1f; Orc.I.sons.Rompre(); Effet.Lancer(Orc.I.donnees.sorts[5], 0, p, Quaternion.LookRotation(Vector3.up, -v), .7f); Partie.Eclats(p, v, 1.5f); Orc.I.sorts.Souffler(p, Vector3.up, 16, true, .34f, .12f); Arene.I.Percuter(p, .045f); Arene.I.Secouer(26, 38); Arene.I.Ralentir(.25f, .20f);
    }
    protected virtual void Mourir()
    {
        mort = 0; for (int k = 0; k < LIENS; k++) if (liens[k] == 0) liens[k] = .001f; Tous.Remove(this); Barrer(); var p = transform.position; var o = Orc.I; o.sons.Effort(); o.sons.FrapperSol(); Arene.I.Ralentir(.28f, .34f); Arene.I.Secouer(56, 74); Arene.I.Percuter(p + Vector3.up * HAUT, .05f); Effet.Lancer(o.donnees.sorts[5], 0, p + Vector3.up * HAUT, Quaternion.LookRotation(Vector3.up), 1.3f); Ondes.Percer(p, 1.6f, .22f);
        int n = Mathf.Clamp(LOURDS - Ecorce.Tous.FindAll(e => e.Vivant && e.Ech > .6f).Count, 2, NB - Tous.Count + 2); Partie.I.Trancher(p, n); var l = Ecorce.Tous.FindAll(e => e.Vivant); l.Sort((a, b) => (a.transform.position - p).sqrMagnitude.CompareTo((b.transform.position - p).sqrMagnitude));      // those that fall come back as the big ones: enough of them have to
        foreach (var e in l) { bool pres = Vector3.Distance(e.transform.position, p) < SOUFFLE; if (!pres && (n <= 0 || e.Ech > .6f)) continue; if (e.Ech < .6f) n--; e.Souffler(p, 4); }
    }

    // ------------------------------------------------------------------ picture
    public MeshRenderer corps, troncs, halo; public Material entier, tranche; public Light lueur; Material fondu, trancheFondue; MaterialPropertyBlock bloc; static readonly int FONDU = Shader.PropertyToID("_Fondu01"), COUPE = Shader.PropertyToID("_CoupeT"), BAS = Shader.PropertyToID("_CoupeBas"), SCEAU = Shader.PropertyToID("_Sceau"), LIEN = Shader.PropertyToID("_Liens"), ECORCHE = Shader.PropertyToID("_Ecorche"), BALANCE = Shader.PropertyToID("_Balance"), FORCE = Shader.PropertyToID("_Force");
    void Awake() { bloc = new(); bloc.SetFloat(BAS, .95f); fondu = Acte1.I.Fondre(entier); trancheFondue = Acte1.I.Fondre(tranche); temps = Random.value; }
    void OnDestroy() => Tous.Remove(this);
    void LateUpdate()
    {
        float dt = Time.deltaTime; coup = Mathf.MoveTowards(coup, 0, dt * 4); if (mort >= 0 && (mort += dt) > FIN) { Destroy(gameObject); return; }
        // it swings from its top like a dead weight; each root lost lets it come down a little, away from where it was held
        float d = Mathf.Min(dt, .03f); var repos = Vector2.zero; for (int k = 0; k < LIENS; k++) if (liens[k] > 0) { liens[k] += dt; repos -= new Vector2(CASSE[k].x, CASSE[k].z).normalized * .07f; } vPente += ((repos - pente) * 70 - vPente * 3) * d; pente += vPente * d; vBas += ((.05f * casses - bas) * 90 - vBas * 6) * d; bas += vBas * d;
        for (int i = 0; i < nPlaies; i++) plaies[i].w += dt; if (nPlaies > 0 && mort < 0 && (goutte -= dt * nPlaies) < 0) { goutte = .7f; var ou = (Vector3)plaies[Random.Range(0, nPlaies)]; Orc.I.sorts.Souffler(corps.transform.TransformPoint(CENTRE + ou * .44f), corps.transform.TransformDirection(ou) * .25f, 1, true, .13f, .05f, -1.3f, 1.5f); }      // its light drips out of it
        temps += dt * Mathf.Lerp(2f, .9f, Vie); float u = Mathf.Repeat(temps, 1), bat = Mathf.Exp(-u * 9) + .6f * Mathf.Exp(-Mathf.Pow((u - .28f) * 14, 2)), f = mort < 0 ? .55f + .75f * bat + 2.4f * coup * coup : 3 * Mathf.Exp(-mort * 3);      // two beats, faster as it dies
        Vector3 c = transform.position + Vector3.up * (HAUT - bas), x = c - Arene.I.cam.transform.position; float loin = Mathf.InverseLerp(7, 26, x.magnitude); bool pres = x.magnitude < 7;      // stronger from afar, for the mist not to hide where to go. It stays there even between the camera and him, see Fondre in Acte1_Bois.shader: it only goes while the camera passes through it
        Vector4 v = c; v.w = f * (1 + 1.8f * loin); bloc.SetVector(SCEAU, v); bloc.SetFloat(COUPE, Mathf.Max(0, mort)); bloc.SetVector(LIEN, liens); bloc.SetVectorArray(ECORCHE, plaies);
        float g = mort < 0 ? 1 + .045f * bat - .05f * coup : 1; var q = Quaternion.AngleAxis(pente.magnitude * Mathf.Rad2Deg, new Vector3(-pente.y, 0, pente.x)); corps.transform.SetLocalPositionAndRotation(TETE + Vector3.down * bas + q * (Vector3.up * (HAUT * (1 - g)) - TETE), q); corps.transform.localScale = Vector3.one * g; bloc.SetMatrix(BALANCE, Matrix4x4.TRS(corps.transform.localPosition, q, Vector3.one * g));
        foreach (var r in new[] { corps, troncs }) { float vu = r == corps ? Mathf.InverseLerp(1.15f, 1.9f, x.magnitude) : 1; r.enabled = vu > 0; bloc.SetFloat(FONDU, vu); r.sharedMaterial = mort >= 0 ? pres ? trancheFondue : tranche : pres ? fondu : entier; r.SetPropertyBlock(bloc); }
        lueur.intensity = 1.5f * Mathf.Min(f, 1.5f);
        halo.transform.SetPositionAndRotation(c + x.normalized * 1.1f, Arene.I.cam.transform.rotation); bloc.SetFloat(FORCE, f * Mathf.InverseLerp(1.4f, 3, x.magnitude) * Mathf.Lerp(.10f, .42f, loin)); halo.SetPropertyBlock(bloc);      // the mist lit behind it
    }
}
