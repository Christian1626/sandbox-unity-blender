using System.Collections.Generic;
using UnityEngine;

/// The three hearts that beat in the black lake and feed the roots that close the way out. Each holds a part of the growth of the place, that nothing else gives: he has to go and cut all three. A heart that dies blows away what stands around it, gives a card and some life, and big husks come up out of the water around it, more of them each time.
/// Their look is a stand-in, made of the roots of the gate and of the cold ball of the husks, until one is chosen: see Batir.
public class Coeur : MonoBehaviour
{
    public static readonly List<Coeur> Tous = new(); public const float PART = .15f; const int NB = 3, LOURDS = 7; const float RAYON = .95f, HAUT = 1.25f, VIE = 10, SOUFFLE = 5, FIN = 3.2f;      // the living ones; metres; blows of the sword at the size he starts with; seconds the wood takes to fall. LOURDS: no more big husks than that at once, or they hide him
    static readonly Vector3[] OU = { new(-19, 0, -2), new(19, 0, -8), new(3, 0, 21) };                  // in the frame of the lake
    public float Vie => vie / (VIE * Partie.DEBUT * Partie.DEBUT * Partie.DEBUT); float vie, coup, mort = -1, dernier = -9, temps; int passe;
    /// All three alive again, at the start of a run.
    public static void Planter() { Oter(); var l = Acte1.TABLE[0]; foreach (var x in OU) { var c = new GameObject("Coeur").AddComponent<Coeur>(); c.transform.position = l.centre + l.sens * x; c.vie = VIE * Partie.DEBUT * Partie.DEBUT * Partie.DEBUT; c.temps = Random.value; Tous.Add(c); } Barrer(); }
    /// As if they had never been there.
    public static void Oter() { foreach (var c in FindObjectsByType<Coeur>()) Destroy(c.gameObject); Tous.Clear(); Barrer(); }
    static void Barrer() => Acte1.I.Barrer(typeof(Coeur), Tous.ConvertAll(c => new Vector3(c.transform.position.x, c.transform.position.z, RAYON)).ToArray());
    /// The one a blow of his would reach from where he stands, null for none.
    public static Coeur Devant(Orc o) { foreach (var c in Tous) { var x = c.transform.position - o.transform.position; x.y = 0; if (x.magnitude < RAYON + 2.4f * o.Taille && Vector3.Dot(o.transform.forward, x.normalized) > .4f) return c; } return null; }
    /// force: how many blows of the sword it is worth. n: the number of this blow, 0 for what bites again and again.
    public void Blesser(float force, int n = 0)
    {
        if (mort >= 0 || (n == 0 ? Time.time < dernier + .3f : passe == n)) return; passe = n; dernier = Time.time; vie -= force * Partie.Coup; coup = 1; Vector3 vers = Orc.I.transform.position - transform.position, p; vers.y = 0; vers.Normalize(); p = transform.position + vers * (RAYON * .8f) + Vector3.up * (.55f * Orc.I.Taille);
        Orc.I.sons.Toucher(); Effet.Lancer(Orc.I.donnees.demesure[5], 3, p, Quaternion.LookRotation(vers)); Partie.Eclats(p, vers, .8f); Arene.I.Percuter(p, .022f); Arene.I.Secouer(9, 16); if (vie <= 0) Mourir();
    }
    void Mourir()
    {
        mort = 0; Tous.Remove(this); Barrer(); var p = transform.position; var o = Orc.I; o.sons.Effort(); o.sons.FrapperSol(); Arene.I.Ralentir(.28f, .34f); Arene.I.Secouer(56, 74); Arene.I.Percuter(p + Vector3.up * HAUT, .05f); Effet.Lancer(o.donnees.sorts[5], 0, p + Vector3.up * HAUT, Quaternion.LookRotation(Vector3.up), 1.3f); Ondes.Percer(p, 1.6f, .22f);
        int n = Mathf.Clamp(LOURDS - Ecorce.Tous.FindAll(e => e.Vivant && e.Ech > .6f).Count, 2, NB - Tous.Count + 2); Partie.I.Trancher(p, n); var l = Ecorce.Tous.FindAll(e => e.Vivant); l.Sort((a, b) => (a.transform.position - p).sqrMagnitude.CompareTo((b.transform.position - p).sqrMagnitude));      // those that fall come back as the big ones: enough of them have to
        foreach (var e in l) { bool pres = Vector3.Distance(e.transform.position, p) < SOUFFLE; if (!pres && (n <= 0 || e.Ech > .6f)) continue; if (e.Ech < .6f) n--; e.Souffler(p, 4); }
    }

    // ------------------------------------------------------------------ picture
    static readonly int COUPE = Shader.PropertyToID("_CoupeT"), SCEAU = Shader.PropertyToID("_Sceau"), FONDU = Shader.PropertyToID("_Fondu01"), TETE = Shader.PropertyToID("_Tete"), FORCE = Shader.PropertyToID("_Force"); readonly List<MeshRenderer> bois = new(), coupe = new(); MeshRenderer boule; Light lueur; MaterialPropertyBlock bloc, feu; Material entier, fondu; float vu = 1;
    void Awake() { bloc = new(); feu = new(); Batir(); }
    void OnDestroy() => Tous.Remove(this);
    /// ponytail: a stand-in, two copies of the gate of roots made small and crossed around a ball of cold light; its own model takes its place once the user has chosen.
    void Batir()
    {
        entier = Racines.I.bois.sharedMaterial; fondu = Acte1.I.Fondre(entier); foreach (float a in new[] { 25f, 115f }) foreach (var (l, m) in new[] { (bois, Racines.I.bois), (coupe, Racines.I.coupe) })
        {
            var r = new GameObject("Bois").AddComponent<MeshRenderer>(); r.gameObject.AddComponent<MeshFilter>().sharedMesh = m.GetComponent<MeshFilter>().sharedMesh; r.sharedMaterial = m.sharedMaterial; r.transform.SetParent(transform, false); r.transform.localRotation = Quaternion.Euler(0, a, 0); r.transform.localScale = new(.13f, .30f, .24f); r.enabled = l == bois; l.Add(r);
        }
        var orbe = Orc.I.sorts.Orbe(); boule = new GameObject("Boule").AddComponent<MeshRenderer>(); boule.gameObject.AddComponent<MeshFilter>().sharedMesh = orbe.GetComponent<MeshFilter>().sharedMesh; boule.sharedMaterial = orbe.GetComponent<MeshRenderer>().sharedMaterial; boule.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; boule.sortingOrder = 330; boule.transform.SetParent(transform, false); boule.transform.localPosition = Vector3.up * HAUT;
        lueur = boule.gameObject.AddComponent<Light>(); lueur.type = LightType.Point; lueur.range = 9; lueur.color = new Color(.16f, .95f, .80f); lueur.shadows = LightShadows.None;
    }
    void LateUpdate()
    {
        float dt = Time.deltaTime; coup = Mathf.MoveTowards(coup, 0, dt * 4); if (mort >= 0) { mort += dt; if (mort > FIN) { Destroy(gameObject); return; } foreach (var r in bois) r.enabled = false; foreach (var r in coupe) r.enabled = true; }
        temps += dt * Mathf.Lerp(2.2f, 1, Mathf.Clamp01(vie / (VIE * .42f))) * .9f; float u = Mathf.Repeat(temps, 1), bat = Mathf.Exp(-u * 9) + .6f * Mathf.Exp(-Mathf.Pow((u - .28f) * 14, 2)), f = mort < 0 ? .75f + .7f * bat + 1.2f * coup : 2.4f * Mathf.Exp(-mort * 5);      // two beats, faster as it dies
        var cam = Arene.I.cam.transform; Vector3 o = Orc.I.transform.position - cam.position, x = transform.position + Vector3.up * HAUT - cam.position; float s = Vector3.Dot(x, o) / o.sqrMagnitude; vu = Mathf.MoveTowards(vu, s is > 0 and < 1 && (x - o * s).magnitude < 1.7f ? 0 : 1, Time.unscaledDeltaTime * 4);      // it melts when it stands between the camera and him
        Vector4 v = transform.position + Vector3.up * HAUT; v.w = f * .55f; bloc.SetVector(SCEAU, v); bloc.SetFloat(FONDU, vu); bloc.SetFloat(COUPE, Mathf.Max(0, mort)); foreach (var r in bois) { r.enabled &= vu > 0; if (mort < 0 && vu > 0) r.enabled = true; r.sharedMaterial = vu < 1 ? fondu : entier; r.SetPropertyBlock(bloc); } foreach (var r in coupe) r.SetPropertyBlock(bloc);
        boule.transform.rotation = cam.rotation; boule.transform.localScale = Vector3.one * ((2.1f + .35f * bat + .5f * coup) * (mort < 0 ? 1 : 1 + mort * 3)); feu.SetFloat(TETE, 1); feu.SetFloat(FORCE, f * Mathf.Lerp(.25f, 1, vu)); boule.SetPropertyBlock(feu); lueur.intensity = 3.4f * f;
    }
}
