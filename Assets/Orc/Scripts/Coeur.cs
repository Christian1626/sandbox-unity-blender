using System.Collections.Generic;
using UnityEngine;

/// The three hearts that beat in the black lake and feed the roots that close the way out. Each holds a part of the growth of the place, that nothing else gives: he has to go and cut all three. A heart that dies blows away what stands around it, gives a card and some life, and big husks come up out of the water around it, more of them each time.
/// A heart of bark hung between three dead trunks, that beats and shines through its cracks: blender/acte1_bois/scripts/coeur.py, Acte1_Bois.shader (_B_COEUR), menu Orc > Acte 1 > Coeur.
public class Coeur : MonoBehaviour
{
    public static readonly List<Coeur> Tous = new(); public const float PART = .15f; public const float HAUT = 1.25f; const int NB = 3, LOURDS = 7; public const float LARGE = 1.35f; const float RAYON = .80f, VIE = 10, SOUFFLE = 5, FIN = 3.2f;      // the living ones; metres; blows of the sword at the size he starts with; seconds the wood takes to fall. LOURDS: no more big husks than that at once, or they hide him
    static readonly Vector3[] OU = { new(-19, 0, -2), new(19, 0, -8), new(3, 0, 21) }, PIEDS = { new(-1.44f, 0, -.74f), new(1.45f, 0, -.84f), new(0, 0, 1.55f) };      // in the frame of the lake; feet of its trunks, same numbers as in coeur.py
    public float Vie => vie / (VIE * Partie.DEBUT * Partie.DEBUT * Partie.DEBUT); float vie, coup, mort = -1, dernier = -9, temps; int passe;
    /// All three alive again, at the start of a run. They face the middle of the lake.
    public static void Planter() { Oter(); var l = Acte1.TABLE[0]; foreach (var x in OU) { var c = Instantiate(Resources.Load<Coeur>("Acte1/Coeur")); c.transform.SetPositionAndRotation(l.centre + l.sens * x, l.sens * Quaternion.LookRotation(x)); c.vie = VIE * Partie.DEBUT * Partie.DEBUT * Partie.DEBUT; Tous.Add(c); } Barrer(); }
    /// As if they had never been there.
    public static void Oter() { foreach (var c in FindObjectsByType<Coeur>()) Destroy(c.gameObject); Tous.Clear(); Barrer(); }
    static void Barrer() { var d = new List<Vector3>(); foreach (var c in Tous) { var p = c.transform.position; d.Add(new(p.x, p.z, RAYON)); foreach (var x in PIEDS) { p = c.transform.TransformPoint(x); d.Add(new(p.x, p.z, .28f)); } } Acte1.I.Barrer(typeof(Coeur), d.ToArray()); }
    /// The one a blow of his would reach from where he stands, null for none. LARGE: its trunks count, or he would strike in vain from behind one.
    public static Coeur Devant(Orc o) { foreach (var c in Tous) { var x = c.transform.position - o.transform.position; x.y = 0; if (x.magnitude < LARGE + 2.4f * o.Taille && Vector3.Dot(o.transform.forward, x.normalized) > .4f) return c; } return null; }
    /// force: how many blows of the sword it is worth. n: the number of this blow, 0 for what bites again and again.
    public void Blesser(float force, int n = 0)
    {
        if (mort >= 0 || (n == 0 ? Time.time < dernier + .3f : passe == n)) return; passe = n; dernier = Time.time; vie -= force * Partie.Coup; coup = 1; Vector3 vers = Orc.I.transform.position - transform.position, p; vers.y = 0; vers.Normalize(); p = transform.position + vers * (RAYON * .8f) + Vector3.up * Mathf.Max(.55f * Orc.I.Taille, .7f);
        Orc.I.sons.Toucher(); Effet.Lancer(Orc.I.donnees.demesure[5], 3, p, Quaternion.LookRotation(vers)); Partie.Eclats(p, vers, .8f); Arene.I.Percuter(p, .022f); Arene.I.Secouer(9, 16); if (vie <= 0) Mourir();
    }
    void Mourir()
    {
        mort = 0; Tous.Remove(this); Barrer(); var p = transform.position; var o = Orc.I; o.sons.Effort(); o.sons.FrapperSol(); Arene.I.Ralentir(.28f, .34f); Arene.I.Secouer(56, 74); Arene.I.Percuter(p + Vector3.up * HAUT, .05f); Effet.Lancer(o.donnees.sorts[5], 0, p + Vector3.up * HAUT, Quaternion.LookRotation(Vector3.up), 1.3f); Ondes.Percer(p, 1.6f, .22f);
        int n = Mathf.Clamp(LOURDS - Ecorce.Tous.FindAll(e => e.Vivant && e.Ech > .6f).Count, 2, NB - Tous.Count + 2); Partie.I.Trancher(p, n); var l = Ecorce.Tous.FindAll(e => e.Vivant); l.Sort((a, b) => (a.transform.position - p).sqrMagnitude.CompareTo((b.transform.position - p).sqrMagnitude));      // those that fall come back as the big ones: enough of them have to
        foreach (var e in l) { bool pres = Vector3.Distance(e.transform.position, p) < SOUFFLE; if (!pres && (n <= 0 || e.Ech > .6f)) continue; if (e.Ech < .6f) n--; e.Souffler(p, 4); }
    }

    // ------------------------------------------------------------------ picture
    public MeshRenderer corps, troncs, halo; public Material entier, tranche; public Light lueur; Material fondu, trancheFondue; MaterialPropertyBlock bloc; float vu = 1; static readonly int COUPE = Shader.PropertyToID("_CoupeT"), BAS = Shader.PropertyToID("_CoupeBas"), SCEAU = Shader.PropertyToID("_Sceau"), FONDU = Shader.PropertyToID("_Fondu01"), FORCE = Shader.PropertyToID("_Force");
    void Awake() { bloc = new(); bloc.SetFloat(BAS, .95f); fondu = Acte1.I.Fondre(entier); trancheFondue = Acte1.I.Fondre(tranche); temps = Random.value; }
    void OnDestroy() => Tous.Remove(this);
    void LateUpdate()
    {
        float dt = Time.deltaTime; coup = Mathf.MoveTowards(coup, 0, dt * 4); if (mort >= 0 && (mort += dt) > FIN) { Destroy(gameObject); return; }
        temps += dt * Mathf.Lerp(2f, .9f, Vie); float u = Mathf.Repeat(temps, 1), bat = Mathf.Exp(-u * 9) + .6f * Mathf.Exp(-Mathf.Pow((u - .28f) * 14, 2)), f = mort < 0 ? .55f + .75f * bat + 1.1f * coup : 3 * Mathf.Exp(-mort * 3);      // two beats, faster as it dies
        Vector3 c = transform.position + Vector3.up * HAUT, oeil = Arene.I.cam.transform.position, o = Orc.I.transform.position - oeil, x = c - oeil; float s = Vector3.Dot(x, o) / o.sqrMagnitude; vu = Mathf.MoveTowards(vu, x.magnitude < 2.8f || s is > 0 and < 1 && (x - o * s).magnitude < 1.9f ? 0 : 1, Time.unscaledDeltaTime * 4); float loin = Mathf.InverseLerp(7, 26, x.magnitude);      // it melts when the camera is in it, or behind it; stronger from afar, for the mist not to hide where to go
        Vector4 v = c; v.w = f * (1 + 1.8f * loin); bloc.SetVector(SCEAU, v); bloc.SetFloat(FONDU, vu); bloc.SetFloat(COUPE, Mathf.Max(0, mort)); foreach (var r in new[] { corps, troncs }) { r.enabled = vu > 0; r.sharedMaterial = mort >= 0 ? vu < 1 ? trancheFondue : tranche : vu < 1 ? fondu : entier; r.SetPropertyBlock(bloc); }
        float g = mort < 0 ? 1 + .045f * bat - .05f * coup : 1; corps.transform.localScale = Vector3.one * g; corps.transform.localPosition = Vector3.up * (HAUT * (1 - g)); lueur.intensity = 1.5f * f * vu;
        halo.transform.SetPositionAndRotation(c + x.normalized * 1.1f, Arene.I.cam.transform.rotation); bloc.SetFloat(FORCE, f * vu * Mathf.Lerp(.10f, .42f, loin)); halo.SetPropertyBlock(bloc);      // the mist lit behind it
    }
}
