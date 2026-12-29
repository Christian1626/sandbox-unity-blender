using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// A run of act 1. He starts small with one blow; what he kills makes him grow, the hearts of the lake and its elite give him cards, thus his spells, and roots close the way out until he is big enough to cut them (Coeur.cs, Cartes.cs, Racines.cs). Added by Acte1. Key J: the free game of before, where he has everything and every hit kills, and back.
/// Two places are played so far, the lake and the ossuary, whose objective is in Gueule.cs: past the roots of the second one nothing more is counted.
/// The strength: a blow is worth the cube of his height in metres, a monster has .27 times the cube of its own, so the small ones fall at once and a big one takes eight blows when he starts, three at 1.1 m, one at 1.5 m. See Ecorce.Tient.
[DefaultExecutionOrder(90)] public class Partie : MonoBehaviour
{
    public static bool Voulue = true; public static Partie I; public static bool En => Voulue && I;
    public const float DEBUT = .75f, FIN = .90f; public const int ATTAQUE = Raccourcis.ORC; const int FOULE = 80, RODEURS = 8, GRANDS = 5, VIDE = 30, MELEE = 34; const float PETIT = .9f / Ecorce.HAUT;      // his size in the lake, in metres; monsters at the same time, big ones among them, below how many they rush in, how many small ones with claws before the next ones cast; size of a small one
    /// What one blow of his is worth now.
    public static float Coup { get { float h = Orc.I.Base * Orc.HAUT; return h * h * h; } }
    static int passes; public static int Passe() => ++passes;

    // ------------------------------------------------------------------ what he has
    /// The level of each spell, in the order of Sorts, then of the attack: 0, he does not have it.
    readonly int[] niveaux = new int[ATTAQUE + 1]; public int Niveau(int i) => niveaux[i];
    public static bool Sait(int i) => !En || i >= Raccourcis.ORC || I.niveaux[i] > 0;
    /// What a spell is worth when it is launched: 1 to 3. Everything in the free game.
    public static int Palier(int i) => En ? Mathf.Max(1, I.niveaux[i]) : 3;
    /// How many blows he can chain.
    public static int Coups => En ? I.niveaux[ATTAQUE] : 3;
    static readonly int[] CARTES = { 4, 5, 7, 1, 6, 0 };                                             // the spells that cards give; the surf is there from the start, the strip stays out
    /// Three of what he may learn: a new spell, or the next level of one he has. Level III only comes from an elite, which then always offers it. The second blow is always among them until he has it, and one of his spells at I if there is any, or nothing would ever grow.
    public List<(int quoi, int niveau)> Tirer(bool elite)
    {
        var tout = CARTES.Append(ATTAQUE).Select(i => (quoi: i, niveau: niveaux[i] + 1)).Where(c => c.niveau <= 3 && (c.niveau < 3 || elite)).OrderBy(_ => Random.value).ToList(); int suite = tout.FindIndex(c => c.niveau == 2 && c.quoi != ATTAQUE);
        return tout.Select((c, k) => (c, rang: c == (ATTAQUE, 2) ? 0 : c.niveau == 3 ? 1 : k == suite ? 2 : 3)).OrderBy(x => x.rang).Take(3).Select(x => x.c).OrderBy(_ => Random.value).ToList();
    }
    public void Apprendre((int quoi, int niveau) c) => niveaux[c.quoi] = c.niveau;

    // ------------------------------------------------------------------ what he grows by
    /// From 0 to 1: how much of the growth of this place he has.
    public float Barre { get; private set; } public bool Pleine => Barre >= 1;
    /// The place he is in, as a number of Acte1.TABLE; his size there, in metres, when he comes in and when he leaves.
    public int Lieu { get; private set; } const int OSSUAIRE = 2, PORTE = 7; public const float BOSS = 1.5f; Vector2 Tailles => Lieu == PORTE ? new(BOSS, BOSS) : Lieu == OSSUAIRE ? new(FIN, 1.10f) : new(DEBUT, FIN);
    /// How many parts of the bar are still held by what he has to cut.
    public int Restent => Lieu == OSSUAIRE ? Gueule.I.Reste : Coeur.Tous.Count;
    /// Does it still grow? Until he has cut the roots.
    public bool Compte => !Racines.I || Racines.I.Ferme; readonly Queue<bool> cartes = new(); float quand; Ecorce chef; bool chefMort;
    public int EnAttente => cartes.Count;
    /// Size of the husk about to be born, whether it is the strong one, and where it comes out: zero, anywhere.
    public float Espece(Ecorce e, out bool elite, out Vector3 poste)
    {
        poste = Vector3.zero; if (elite = !chefMort && (!chef || chef == e)) { chef = e; var l = Acte1.TABLE[Lieu]; poste = Acte1.Retenir(l.centre + l.sens * (Lieu == OSSUAIRE ? new Vector3(-16.3f, 0, -4) : new Vector3(9, 0, 14)), 1); return 1; }
        if (renforts.Count > 0) { poste = renforts.Dequeue(); return 1; }
        int n = 0; foreach (var x in Ecorce.Tous) if (x.Vivant && !x.Elite && x.Ech > .6f) n++; return n < Mathf.CeilToInt(GRANDS * Mathf.InverseLerp(.05f, .4f, Barre)) && Random.value < .4f ? 1 : PETIT;
    }
    // They never stop coming, killed or not: fast while the place is empty, then one at a time. Those he leaves behind come up again ahead of him, see Ecorce.Vivre.
    float bons;
    /// May one more come up now? Called by those that wait; the strong one and those of a heart never wait.
    /// The prowlers have their own pace, or the crowd would take every place before them.
    public bool Place(Ecorce e) { if (Lieu == PORTE || Lieu == OSSUAIRE && Gueule.I.Close) return false; if (e.rodeur) return true; if (!chefMort && !chef || renforts.Count > 0) return true; if (bons < 1) return false; bons--; return true; }
    /// Small ones: enough of them claw already, this one casts and stays away, or they would only be in the way of each other.
    public static bool Lance(Ecorce qui) { int n = 0; foreach (var e in Ecorce.Tous) if (e != qui && e.Vivant && e.Ech < .6f && !e.Mage) n++; return n >= MELEE; }
    void Affluer() { int n = 0; foreach (var e in Ecorce.Tous) if (e.Vivant) n++; bons = Mathf.Min(2, bons + Time.deltaTime * (n < VIDE ? 9 : Lieu == OSSUAIRE && Gueule.I.Beante ? 4 : 1.7f)); }
    public void Tuer(Ecorce e)
    {
        if (!pret) return;      // cut up while the game loads, see Ecorce.Preparer
        if (e == chef) { chefMort = true; chef = null; Offrir(true); } Gagner(e.Elite ? .20f : e.rodeur ? .012f : e.Ech > .6f ? .04f : .001f);
        if (Orc.I.sorts.colosse.Tient && !Fini) { Orc.I.Reprendre(e.Elite ? .5f : e.Ech > .6f ? .12f : .025f); Orc.I.sorts.colosse.Boire(); }      // the stone drinks
    }
    /// Never past what the living hearts keep for themselves.
    public void Gagner(float part) { if (!Compte) return; Barre = Mathf.Max(Barre, Mathf.Min(1 - Coeur.PART * Restent, Barre + part)); if (Barre > .9999f) Barre = 1; }
    readonly Queue<Vector3> renforts = new();
    /// A heart is cut: a card, some life, and n big ones that come up around it, on the side where he is not.
    public void Trancher(Vector3 p, int n)
    {
        Gagner(Coeur.PART); Offrir(false); Orc.I.Reprendre(.35f); var d = p - Orc.I.transform.position; d.y = 0; for (int i = 0; i < n; i++) renforts.Enqueue(Acte1.Retenir(p + Quaternion.Euler(0, ((i + .5f) / n - .5f) * 230, 0) * d.normalized * (i % 2 == 0 ? 3.6f : 5), 1));
    }
    void Offrir(bool elite) { cartes.Enqueue(elite); quand = Time.time + .8f; }
    /// What a claw takes of his life; null: the ball of cold light, less from a small one.
    public static float Griffe(Ecorce e, bool petit) => !e ? petit ? .05f : .10f : e.Elite ? .20f : e.Ech > .6f ? .15f : e.rodeur ? .09f : .06f;

    // ------------------------------------------------------------------ the end, and the start again
    const float SOMBRE = 1.1f, NOIR = 2.1f, LEVE = 2.4f; float tMort = -1, voile; bool pret;                    // seconds after his death: it gets dark, it is black, he is up again
    public static bool Fini => En && I.tMort >= 0; public float Mort => tMort;
    public void Tomber() { if (tMort >= 0) return; tMort = 0; cartes.Clear(); renforts.Clear(); Orc.I.sorts.Cesser(); Arene.I.Ralentir(.30f, .5f); Arene.I.Secouer(26, 40); }
    /// From the lake with nothing, or from the start of the place where he fell, with what he had when he walked in.
    public void Recommencer(int lieu = 0)
    {
        tMort = -1; cartes.Clear(); if (lieu == 0) { System.Array.Clear(niveaux, 0, niveaux.Length); niveaux[ATTAQUE] = niveaux[3] = 1; cadeaux = 0; } else acquis.CopyTo(niveaux, 0); Orc.I.sorts.Cesser(); Dresser(lieu); Orc.I.Grandeur = Tailles.x / Orc.HAUT; Orc.I.Renaitre(); Acte1.I.Revenir(lieu);
    }
    readonly int[] acquis = new int[ATTAQUE + 1]; int cadeaux;
    /// A place as if nobody had ever been there.
    void Dresser(int lieu)
    {
        if (chef) { chef.gameObject.SetActive(false); chef = null; } Lieu = lieu; Barre = 0; renforts.Clear(); chefMort = false; if (lieu == OSSUAIRE) Gueule.I.Veiller(); else Gueule.I.Dormir(); Gardien.Venir(lieu == PORTE); Coeur.Oter(); if (lieu == PORTE) { Racines.I.Oter(); Arene.I.Peupler(10, 0); return; } if (lieu == 0) Coeur.Planter(); Racines.I.Fermer(lieu); Arene.I.Peupler(FOULE, lieu == OSSUAIRE ? RODEURS : 0); for (int i = 0; i < cadeaux; i++) Offrir(i == 3);
    }
    /// He walks into the ossuary. If he jumped there (Page keys) before the roots of the lake were cut, he gets the four cards he would have, one after the other.
    void Entrer(int lieu) { cadeaux = Racines.I.Ferme ? Mathf.Max(0, 4 - (System.Linq.Enumerable.Sum(niveaux) - 2)) : 0; niveaux.CopyTo(acquis, 0); Dresser(lieu); }
    /// Key P: the boss alone, before the gate, with every spell at its last level and the size he should have by then; again, back to the lake. To try it: nothing leads there yet.
    public static void Affronter() { bool part = Boss; Voulue = true; if (part) { I.Recommencer(); return; } System.Array.Fill(I.acquis, 3); I.cadeaux = 0; I.Recommencer(PORTE); }
    public static bool Boss => En && I.Lieu == PORTE;
    /// Key J.
    public static void Basculer()
    {
        Voulue = !Voulue; if (Voulue) { I.Recommencer(); return; } I.tMort = -1; I.voile = 0; Orc.I.Grandeur = 1; Orc.I.Renaitre(); I.Lieu = 0; Gueule.I.Dormir(); Racines.I.Oter(); Gardien.Venir(false); Coeur.Oter(); Acte1.I.Revenir(); Arene.I.Peupler(10, 0);
    }
    void Awake() { I = this; useGUILayout = false; }
    void OnDestroy() { if (I == this) I = null; }
    void Update()
    {
        if (!pret) { pret = true; Eclats(Vector3.down * 50, Vector3.up, 1); if (Voulue) Recommencer(); }      // no Update runs while the game loads: everything is ready now
        if (!En) return; if (tMort >= 0) { tMort += Time.unscaledDeltaTime; voile = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(SOMBRE, NOIR, tMort)); if (tMort > LEVE) Recommencer(Lieu); return; } voile = Mathf.MoveTowards(voile, 0, Time.unscaledDeltaTime / .9f);
        if (Lieu == 0 && Acte1.I.Long(Orc.I.transform.position) > Acte1.TABLE[OSSUAIRE].s0 - 2) Entrer(OSSUAIRE); Affluer(); if (Compte) Orc.I.Grandeur = Mathf.Lerp(Tailles.x, Tailles.y, Barre) / Orc.HAUT; if (cartes.Count > 0 && Time.time > quand && !Cartes.Ouvert) Cartes.Ouvrir(Tirer(cartes.Dequeue()));
    }
    void OnGUI() { if (voile < .004f || Event.current.type != EventType.Repaint) return; GUI.depth = -500; GUI.color = new Color(.004f, .006f, .012f, voile); GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), Texture2D.whiteTexture); }

    // ------------------------------------------------------------------ bark that flies when a blow does not kill
    static ParticleSystem eclats;
    public static void Eclats(Vector3 p, Vector3 vers, float taille)
    {
        if (!eclats) { eclats = Instantiate(Veuve.Echardes); eclats.name = "Eclats d'ecorce"; eclats.transform.SetParent(null); eclats.gameObject.SetActive(true); }
        for (int i = 0; i < 26; i++) Rayon.Jeter(eclats, p + Random.insideUnitSphere * (.16f * taille), (Random.onUnitSphere * .8f + vers * .9f + Vector3.up * .6f) * (Random.Range(1f, 4.6f) * Mathf.Sqrt(taille)), Random.Range(.6f, 1.4f), Random.Range(.5f, 1.3f) * taille, Color.white);
        Orc.I.sorts.Escarbiller(p, vers * 2 * taille, 7, .1f);
    }
}
