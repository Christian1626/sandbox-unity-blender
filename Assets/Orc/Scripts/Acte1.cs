using System.Collections;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;

/// Act 1: one road, from the black lake to the gate of antlers. TABLE says where everything is; the walkable ground, the painted floor, the places and the way of the husks all come from it. Added by Arene.
/// Frame of the act: x to the right, z towards the gate, in metres. The moon stands Porte.LUNE degrees to the left of z. The game starts at the origin of the world, in the lake.
[DefaultExecutionOrder(110)] public class Acte1 : MonoBehaviour
{
    public static Acte1 I;
    /// False: the endless arena of before, nothing else to change.
    public static bool Voulu = true;

    /// One line of the table. x, z, cap: its centre and its heading in the frame of the act. forme: its walkable ground in its own frame, a chain of discs (x, z, radius) and the straight sides between two of them; the last disc of a place is joined to the first one of the next. sol: water, ash, bare earth, paving, as in _ActeCarte. foret: how thick the forest is around it, and how many metres its own scenery keeps for itself beyond the edge.
    public class Place
    {
        public readonly string nom, titre; public readonly float x, z, cap; public readonly Vector4 sol; public readonly Vector2 foret; public readonly Vector3[] forme;
        public Lieu lieu; public Vector3 centre; public Quaternion sens; public float s0, s1; public Bounds boite;                                       // put on the road at launch; s0, s1: where it starts and ends along the road
        public Place(string nom, string titre, float x, float z, float cap, Vector4 sol, Vector2 foret, params Vector3[] forme) { this.nom = nom; this.titre = titre; this.x = x; this.z = z; this.cap = cap; this.sol = sol; this.foret = foret; this.forme = forme; }
    }
    static Vector3 P(float x, float z, float r) => new(x, z, r);
    public static readonly Place[] TABLE =
    {
        new("Lac",      "lac noir",          100,   0, -10, new(1, 0, 0, 0), new(.22f, 5),  P(0, -9, 25), P(0, 0, 30), P(0, 9, 25), P(0, 30, 5)),      // about an ellipse, 30 m to each side, 34 m to each end
        new("Gorge",    "gorge de racines",   93,  58, -12, new(0, 0, .35f, 0), new(1, 6), P(0, -20, 4.5f), P(0, 20, 4.5f)),
        new("Ossuaire", "ossuaire",           83, 106, -14, new(0, 0, 1, 0), new(.7f, 6),  P(0, -24, 4.5f), P(0, -4, 19), P(0, 4, 19), P(2.5f, 23, 10)),
        new("Riviere",  "rivière de bois",    62, 156, -28, new(0, 0, .45f, 0), new(1, 5), Riviere()),
        new("Vaincus",  "champ des vaincus",  38, 208, -20, new(0, 0, .8f, 0), new(.4f, 3), P(0, -21, 5), P(0, 0, 23), P(0, 21, 5), P(3.5f, 28, 4.5f)),
        new("Cendre",   "forêt de cendre",    14, 264, -14, new(0, 1, 0, 0), new(.45f, 3),  P(0, -23, 5), P(0, 0, 25), P(0, 23, 5)),
        new("Allee",    "allée des gardes",    0, 322,   0, new(0, 0, 0, 1), new(.6f, 7),  P(0, -28, 5), P(0, 28, 5)),
        new("Porte",    "porte aux ramures",   0, 400,   0, new(0, 0, 0, 1), new(.6f, 0),  P(0, -44, 6), P(0, -34, 13), P(0, -10, 13)),
    };
    /// The dry bed winds, and is straight again at both ends.
    static Vector3[] Riviere() { var l = new Vector3[15]; for (int i = 0; i < 15; i++) { float z = 4 * i - 28, c = Mathf.Cos(Mathf.PI * z / 56); l[i] = P(6 * Mathf.Sin(2 * Mathf.PI * z / 56) * c * c, z, 4.5f); } return l; }
    const float DEPART = -14;                                                                          // where the orc stands at launch, in the frame of the lake

    Quaternion tour; Vector3 origine; Vector3[] route; float[] ou, joints;                              // the road: x, z in the world, half width; how far along it each point is; where a place gives way to the next
    /// From the frame of the act to the world.
    public Vector3 Monde(float x, float z) => origine + tour * new Vector3(x, 0, z);
    /// Length of the road.
    public float Bout => ou[^1];

    void Awake()
    {
        I = this; var L = RenderSettings.sun.transform.forward; tour = Quaternion.Euler(0, Mathf.Atan2(-L.x, -L.z) * Mathf.Rad2Deg + Porte.LUNE, 0);
        foreach (var l in TABLE) { l.centre = tour * new Vector3(l.x, 0, l.z); l.sens = tour * Quaternion.Euler(0, l.cap, 0); } origine = -(TABLE[0].centre + TABLE[0].sens * Vector3.forward * DEPART);
        var ro = new List<Vector3>(); var bouts = new List<int>(); foreach (var l in TABLE) { l.centre += origine; bouts.Add(ro.Count); foreach (var p in l.forme) { var m = l.centre + l.sens * new Vector3(p.x, 0, p.y); ro.Add(new(m.x, m.z, p.z)); } bouts.Add(ro.Count - 1); }
        route = ro.ToArray(); ou = new float[route.Length]; for (int i = 1; i < ou.Length; i++) ou[i] = ou[i - 1] + ((Vector2)(route[i] - route[i - 1])).magnitude;
        for (int i = 0; i < TABLE.Length; i++) { TABLE[i].s0 = ou[bouts[2 * i]]; TABLE[i].s1 = ou[bouts[2 * i + 1]]; } joints = new float[TABLE.Length - 1]; for (int i = 0; i < joints.Length; i++) joints[i] = (TABLE[i].s1 + TABLE[i + 1].s0) / 2;
        Porte.Poser(TABLE[^1].centre, tour.eulerAngles.y); Peindre(); bloc = new(); var ob = new List<Vector3>(); foreach (var l in TABLE)
        {
            var g = Resources.Load<GameObject>("Acte1/" + l.nom); if (!g) continue; g = Instantiate(g, l.centre, l.sens, transform); l.lieu = g.TryGetComponent<Lieu>(out var x) ? x : g.AddComponent<Lieu>();      // a place that has not been made yet is only its floor
            foreach (var o in l.lieu.obstacles) { var p = l.centre + l.sens * new Vector3(o.x, 0, o.y); ob.Add(new(p.x, p.z, o.z)); } l.boite = new Bounds(l.centre, Vector3.one); foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true)) { l.boite.Encapsulate(r.bounds); Compter(r, System.Array.IndexOf(l.lieu.hauts, r) >= 0); }
        }
        semis = new Semis(this, ob); Ouvrir(); ob.AddRange(semis.obstacles); tous = ob.ToArray();
    }
    void Start() { Aller(0); foreach (var x in new[] { "Barrage", "Anneau" }) Instantiate(Resources.Load<GameObject>("Acte1/" + x), transform); gameObject.AddComponent<Gueule>(); gameObject.AddComponent<Partie>(); }
    /// Discs that stop the feet like all the others, and may be taken away: the roots that close the way out of a place, the hearts that feed them. qui: whose; null: none any more.
    public void Barrer(object qui, Vector3[] discs) { fixes ??= tous; poses[qui] = discs; var l = new List<Vector3>(fixes); foreach (var d in poses.Values) if (d != null) l.AddRange(d); tous = l.ToArray(); ici = Vector3.one * 1e6f; compte = -9; Voisiner(Orc.I.transform.position); } Vector3[] fixes; readonly Dictionary<object, Vector3[]> poses = new();
    /// Back to the start of the act, or of this place.
    public void Revenir(int lieu = 0) => Aller(lieu);
    void OnDestroy() { I = null; foreach (var l in TABLE) l.lieu = null; Shader.SetGlobalVector(CARTEV, Vector4.zero); Shader.SetGlobalVector(CHATEAU, Vector4.zero); Shader.SetGlobalVector(AIR, Vector4.zero); }

    // ------------------------------------------------------------------ the road
    /// Metres inside the walkable ground, negative outside: exact, slow. In the game: Bord.
    float Champ(float x, float z)
    {
        float d = -1e9f; for (int i = 1; i < route.Length; i++)
        {
            Vector3 a = route[i - 1], b = route[i]; float ex = b.x - a.x, ez = b.y - a.y, l = Mathf.Sqrt(ex * ex + ez * ez); ex /= l; ez /= l; float px = x - a.x, pz = z - a.y, u = px * ex + pz * ez, v = Mathf.Abs(px * ez - pz * ex), k = Mathf.Clamp((b.z - a.z) / l, -.98f, .98f);
            u = Mathf.Clamp01((u + v * k / Mathf.Sqrt(1 - k * k)) / l); float qx = px - ex * u * l, qz = pz - ez * u * l; d = Mathf.Max(d, a.z + (b.z - a.z) * u - Mathf.Sqrt(qx * qx + qz * qz));      // the disc that reaches the furthest, between those of the two ends
        }
        return d;
    }
    /// How far along the road, by the closest point of its middle line; ecart: how far from it.
    public float Long(float x, float z, out float ecart)
    {
        float d = 1e18f, s = 0; for (int i = 1; i < route.Length; i++) { Vector3 a = route[i - 1], b = route[i]; float ex = b.x - a.x, ez = b.y - a.y, l2 = ex * ex + ez * ez, px = x - a.x, pz = z - a.y, u = Mathf.Clamp01((px * ex + pz * ez) / l2), qx = px - ex * u, qz = pz - ez * u, q = qx * qx + qz * qz; if (q < d) { d = q; s = ou[i - 1] + u * (ou[i] - ou[i - 1]); } }
        ecart = Mathf.Sqrt(d); return s;
    }
    public float Long(Vector3 p) => Long(p.x, p.z, out _);
    /// The middle of the road, s metres from its start; sens: which way it goes there.
    public Vector3 Point(float s, out Vector3 sens) { int i = 1; while (i < ou.Length - 1 && ou[i] < s) i++; Vector3 a = route[i - 1], b = route[i], p = Vector3.Lerp(a, b, Mathf.InverseLerp(ou[i - 1], ou[i], s)); sens = new Vector3(b.x - a.x, 0, b.y - a.y).normalized; return new(p.x, 0, p.y); }
    /// Which place, as a number of the table that slides from one to the next over so many metres of road. Everything that changes along the act reads this one: there is no line to cross anywhere.
    public float Rang(float s, float sur) { float r = 0; foreach (var j in joints) r += Mathf.SmoothStep(0, 1, (s - j) / sur + .5f); return r; }
    static Vector4 Sol(float rang) { int i = Mathf.Min((int)rang, TABLE.Length - 2); return Vector4.Lerp(TABLE[i].sol, TABLE[i + 1].sol, rang - i); }

    // ------------------------------------------------------------------ where one can walk
    /// Metres inside the walkable ground, negative outside.
    public float Bord(Vector3 p) { float x = Mathf.Clamp((p.x - coin.x) / maille - .5f, 0, N - 1.001f), z = Mathf.Clamp((p.z - coin.y) / maille - .5f, 0, N - 1.001f); int i = (int)x, j = (int)z, k = j * N + i; x -= i; z -= j; return Mathf.Lerp(Mathf.Lerp(champ[k], champ[k + 1], x), Mathf.Lerp(champ[k + N], champ[k + N + 1], x), z); }
    /// The shortest way inside from p.
    public Vector3 Dedans(Vector3 p) { float e = maille; var d = new Vector3(Bord(p + Vector3.right * e) - Bord(p - Vector3.right * e), 0, Bord(p + Vector3.forward * e) - Bord(p - Vector3.forward * e)); if (d.sqrMagnitude < 1e-6f) d = Point(Long(p), out _) - p; d.y = 0; return d.normalized; }
    /// Keeps a body of this radius on the walkable ground and out of what stops the feet. It slides along: the part of its step that goes along the edge is kept.
    public static Vector3 Retenir(Vector3 p, float rayon)
    {
        if (!I) return p; for (int k = 0; k < 5; k++)
        {
            bool libre = true; void Ecarter(Vector3 o) { float x = p.x - o.x, z = p.z - o.y, r = o.z + rayon, d = x * x + z * z; if (d >= r * r) return; d = Mathf.Max(Mathf.Sqrt(d), .01f); p.x = o.x + x / d * r; p.z = o.y + z / d * r; libre = false; } foreach (var o in I.obstacles) Ecarter(o); foreach (var o in Gardien.Appuis) Ecarter(o);
            float b = I.Bord(p) - rayon; if (b < -.001f) { p += I.Dedans(p) * -b; libre = false; } if (libre) break;
        }
        return p;
    }
    /// May something lie there? Never in the water. haut: how wide it is when it is tall, and then it stays off the road too; 0 for what is low.
    public static bool Libre(Vector3 p, float haut) => !I || I.Peint(p).r < 90 && (haut == 0 || I.Bord(p) < -haut) && !I.Suspendu(p, 2.5f);
    Color32 Peint(Vector3 p) => peint[Mathf.Clamp((int)((p.z - coin.y) / maille), 0, N - 1) * N + Mathf.Clamp((int)((p.x - coin.x) / maille), 0, N - 1)];
    /// Is it over the void? What falls there goes on falling.
    public static bool Vide(Vector3 p) { if (!I) return false; var c = I.Peint(p); return c.g + c.a > 380; }
    Place pont; const float TABLIER = 8.6f, ENTREE = -30, SORTIE = 46, FOND = 125;                     // the avenue is a bridge: half width where one walks, its two ends, past the cliffs, and how far the void goes on both sides of the castle
    Vector3 Local(Vector3 p) => Quaternion.Inverse(pont.sens) * (p - pont.centre);
    /// Metres to the edge of the void, positive above it.
    float Trou(float x, float z)
    {
        var v = pont.lieu.vide; int n = v.Length / 2, a = x < 0 ? 0 : n; float d = 1e9f; bool dans = false; for (int i = 0, j = n - 1; i < n; j = i++)
        {
            Vector2 p = v[a + j], e = v[a + i] - p; float px = x - p.x, pz = z - p.y, u = Mathf.Clamp01((px * e.x + pz * e.y) / e.sqrMagnitude), qx = px - e.x * u, qz = pz - e.y * u; d = Mathf.Min(d, qx * qx + qz * qz); if (p.y > z != p.y + e.y > z && x < p.x + e.x * (z - p.y) / e.y) dans = !dans;
        }
        return Mathf.Sqrt(d) * (dans ? 1 : -1);
    }
    /// Would something this wide hang over the void, or lie on the deck?
    bool Suspendu(Vector3 p, float r) { if (pont == null) return false; p = Local(p); if (p.z < ENTREE - 25 || p.z > FOND) return false; return Mathf.Abs(p.x) < TABLIER + 2 && p.z > ENTREE && p.z < SORTIE || Trou(p.x, p.z) > -r; }
    /// Keeps a light that wanders at p over the stone of the bridge.
    public static Vector3 Rentrer(Vector3 p) { if (!I || I.pont == null) return p; var q = I.Local(p); float l = q.z < 0 ? 7.8f + Mathf.Max(0, ENTREE + 3 - q.z) * 3 : 7.8f + Mathf.Clamp((q.z - 31) * 2, 0, 6.2f); return I.pont.centre + I.pont.sens * new Vector3(Mathf.Clamp(q.x, -l, l), q.y, Mathf.Min(q.z, 73)); }
    /// Where a husk at p has to walk to reach o: straight to it when the way stays on the ground, along the middle of the road when a bend lies between them.
    public static Vector3 Vers(Vector3 p, Vector3 o)
    {
        if (!I) return o; for (int i = 1; i < 5; i++) if (I.Bord(Vector3.Lerp(p, o, i / 5f)) < 0) { float a = I.Long(p); return I.Point(a + Mathf.Clamp(I.Long(o) - a, -5, 5), out _); } return o;
    }
    /// The next steps of the shortest way round from p to the orc, among everything that stops the feet. False if there is none. Counted from him over half metres, twice a second at most, and only when a husk asks.
    public static bool Contourner(Vector3 p, out Vector3 vers)
    {
        I.Compter(); int x = Mathf.Clamp((int)((p.x - I.coinTour.x) * 2), 3, TOUR - 4), z = Mathf.Clamp((int)((p.z - I.coinTour.y) * 2), 3, TOUR - 4), k = z * TOUR + x; for (int n = 0; n < 3; n++) { int m = k; for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) if (I.loin[k + j * TOUR + i] < I.loin[m] && (I.loin[k + i] < MUR || I.loin[k + j * TOUR] < MUR)) m = k + j * TOUR + i; if (m == k) break; k = m; if (k % TOUR is 0 or TOUR - 1 || k < TOUR || k >= TOUR * (TOUR - 1)) break; }
        vers = new(I.coinTour.x + (k % TOUR + .5f) * .5f, 0, I.coinTour.y + (k / TOUR + .5f) * .5f); return I.loin[k] < LIBRE;
    }
    const int TOUR = 96, LIBRE = 1 << 20, MUR = LIBRE + 1; readonly int[] loin = new int[TOUR * TOUR], file = new int[TOUR * TOUR]; Vector2 coinTour; float compte = -9;      // half metres around him, further than husks are kept; steps to him
    /// Is he out in the open, and not himself in a corner too narrow for them?
    public bool Ouvert { get; private set; }
    void Compter()
    {
        if (Time.time - compte < .5f && Time.time >= compte) return; compte = Time.time; var o = Orc.I.transform.position; coinTour = new(o.x - TOUR * .25f, o.z - TOUR * .25f); int n = 0;
        for (int z = 0; z < TOUR; z++) for (int x = 0; x < TOUR; x++) loin[z * TOUR + x] = Bord(new(coinTour.x + (x + .5f) * .5f, 0, coinTour.y + (z + .5f) * .5f)) < .5f ? MUR : LIBRE;
        foreach (var r in obstacles) { float a = (r.x - coinTour.x) * 2 - .5f, b = (r.y - coinTour.y) * 2 - .5f, c = r.z * 2 + 1; for (int z = Mathf.Max((int)(b - c), 0); z <= Mathf.Min(b + c, TOUR - 1); z++) for (int x = Mathf.Max((int)(a - c), 0); x <= Mathf.Min(a + c, TOUR - 1); x++) if ((x - a) * (x - a) + (z - b) * (z - b) < c * c) loin[z * TOUR + x] = MUR; }
        for (int z = -1; z < 1; z++) for (int x = -1; x < 1; x++) { int k = (TOUR / 2 + z) * TOUR + TOUR / 2 + x; loin[k] = 0; file[n++] = k; }
        for (int q = 0; q < n; q++) { int k = file[q], d = loin[k] + 1, x = k % TOUR; void Pas(int m) { if (loin[m] == LIBRE) { loin[m] = d; file[n++] = m; } } if (x > 0) Pas(k - 1); if (x < TOUR - 1) Pas(k + 1); if (k >= TOUR) Pas(k - TOUR); if (k < TOUR * (TOUR - 1)) Pas(k + TOUR); } Ouvert = n > 400;
    }
    /// A place to be born: p if one can stand there and be seen from the orc o, else on the road, in front of him or not, across its whole width.
    public static Vector3 Naissance(Vector3 p, Vector3 o, bool devant)
    {
        if (!I) return p; if (I.Bord(p) > 1 && I.Bord(Vector3.Lerp(p, o, .5f)) > 0) return Retenir(p, .9f);
        float s = I.Long(o); I.Point(s, out var sens); float vers = devant ? Mathf.Sign(Vector3.Dot(sens, Orc.I.transform.forward)) : Random.value < .5f ? -1 : 1; if (s + vers * LOIN < 0 || s + vers * LOIN > I.Bout) vers = -vers; p = I.Point(s + vers * LOIN, out sens); float large = Mathf.Max(I.Bord(p) - 1, 0); return Retenir(p + Vector3.Cross(Vector3.up, sens) * Random.Range(-large, large), .9f);
    }
    const float LOIN = 12.4f, VOISIN = 40;                                                               // a husk is born that far; what is within 40 m of the orc counts
    Vector3[] tous = new Vector3[0], obstacles = new Vector3[0]; Vector3 ici = Vector3.one * 1e6f, la = Vector3.one * 1e6f;
    /// What stops the feet around the orc: x, z, radius. Arene adds them to its rocks.
    public Vector3[] Obstacles => obstacles;
    /// Every few metres he walks: what is near enough to count.
    void Voisiner(Vector3 o) { if ((o - ici).sqrMagnitude < 9) return; ici = o; obstacles = System.Array.FindAll(tous, t => (t.x - o.x) * (t.x - o.x) + (t.y - o.z) * (t.y - o.z) < (VOISIN + t.z) * (VOISIN + t.z)); Arene.I.Cerner(); }

    // ------------------------------------------------------------------ the start, and the view
    /// The horde waits: he has just woken up. Until he has walked ten metres, or struck.
    public static bool Calme => I && I.calme; bool calme, premier; Vector3 reveil; float vue, vueVit;
    public void Reveiller() { calme = premier = false; vue = 0; }
    /// He moves the view himself: the first picture is over, or from far away the mist would hide the orc.
    public void Regarder() => premier = false;
    static readonly Vector3 OUVERTURE = new(-18, 1.9f, .2f);                                             // framing of the first picture: far behind him and down on the water, castle and moon above him
    /// What the first picture adds to the view: degrees of pitch, distance (times), height of what it looks at. It lasts until he moves or strikes; after it the camera is that of the player and nothing but the player moves it: neither the place, nor its walls and trees, nor time.
    public Vector3 Cadrer(Vector3 o, float dt)
    {
        if (calme && ((o - reveil).magnitude > (Partie.En ? 2 : 10) || Orc.I.Frappe || Orc.I.sorts.Occupe)) calme = false; if ((o - reveil).magnitude > .3f || !calme) premier = false; vue = Mathf.SmoothDamp(vue, premier ? 1 : 0, ref vueVit, .9f, 9, dt);
        return Vector3.Lerp(Vector3.up, OUVERTURE, vue);
    }
    /// Puts him at the start of a place, to look at them one after the other. The first one is the start of the game.
    void Aller(int i)
    {
        var l = TABLE[i]; Vector3 p = i == 0 ? Vector3.zero : Point(l.s0 + 1, out _), v = Chateau(p, out _); if (i > 0) { Point(l.s0 + 6, out v); } var o = Orc.I; var cc = o.GetComponent<CharacterController>(); cc.enabled = false; o.cap = Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg; o.transform.SetPositionAndRotation(p, Quaternion.Euler(0, o.cap, 0)); cc.enabled = true;
        calme = i == 0; reveil = p; premier = i == 0; vue = premier ? 1 : 0; vueVit = 0; Arene.I.Rejoindre(); Ecorce.Disperser();
    }
    /// The next place, or the one before.
    public static void Sauter(int pas) { if (I) I.Aller(Mathf.Clamp(I.Courant + pas, 0, TABLE.Length - 1)); }
    int Courant => Mathf.RoundToInt(Rang(Long(Orc.I.transform.position), 1));
    public static string Titre => I ? TABLE[I.Courant].titre : "–";

    // ------------------------------------------------------------------ what melts, what sleeps
    /// One piece of the scenery. gene: may stand between the camera and the orc.
    class Piece { public MeshRenderer r; public Material[] plein, fondu; public float vu = 1; public bool gene, loin; }
    readonly List<Piece> pieces = new(); readonly Dictionary<Material, Material> faits = new(); MaterialPropertyBlock bloc; int ronde; static readonly int FONDU = Shader.PropertyToID("_Fondu01");
    /// The same material, able to melt: a pixel that may be dropped costs more, so only while it is needed. Null when its shader cannot.
    public Material Fondre(Material m) { if (!m) return m; if (faits.TryGetValue(m, out var x)) return x; foreach (var k in new[] { "_P_FONDU", "_N_FONDU" }) if (m.shader.keywordSpace.FindKeyword(k).isValid) { x = new Material(m); x.EnableKeyword(k); break; } return faits[m] = x; }
    public void Compter(MeshRenderer r, bool gene) { var p = new Piece { r = r, plein = r.sharedMaterials, gene = gene }; p.fondu = System.Array.ConvertAll(p.plein, Fondre); if (System.Array.Exists(p.fondu, m => !m)) p.fondu = null; pieces.Add(p); }
    /// Draws one piece of every kind the act holds, whole and melting, in the tiny picture of Orc.Start: the graphics card builds its programs now, not when he walks into a place. A kind: a shader, its keywords, what its mesh holds. The start is on the lake, so the mirror is in it too.
    public static IEnumerable Preparer(Camera cam)
    {
        if (!I) yield break; var vus = new HashSet<string>(); var tas = new GameObject("Un de chaque"); var devant = cam.transform.position + cam.transform.forward * 8; foreach (var x in new MonoBehaviour[] { I, Porte.I, FindAnyObjectByType<Nature>() }) foreach (var r in x.GetComponentsInChildren<MeshRenderer>(true))
        {
            var f = r.GetComponent<MeshFilter>().sharedMesh; var l = r.sharedMaterials; if (!f) continue; bool neuf = false; var quoi = string.Join(" ", f.GetVertexAttributes()); foreach (var m in l) if (m) neuf |= vus.Add(m.shader.name + string.Join(" ", m.shaderKeywords) + quoi); if (!neuf) continue;
            for (int i = 0; i < 2; i++) { var c = Tornade.Objet(r.name, f, null, 0); c.sharedMaterials = i == 0 ? l : System.Array.ConvertAll(l, m => { var y = I.Fondre(m); return y ? y : m; }); c.shadowCastingMode = ShadowCastingMode.On; c.enabled = true; c.transform.SetParent(tas.transform); c.transform.position = devant - f.bounds.center; }
            cam.Render(); foreach (Transform t in tas.transform) t.gameObject.SetActive(false); yield return null;
        }
        I.GetComponentInChildren<Acte1_Ramures>(true).Preparer(); cam.Render(); tas.SetActive(false); Destroy(tas); yield return null;
    }
    /// Does it hide the orc o from the camera c, or is the lens in it? By its box, which turns with it.
    static bool Gene(MeshRenderer r, Vector3 c, Vector3 o)
    {
        var t = r.transform; var b = r.localBounds; Vector3 e = t.lossyScale, a = t.InverseTransformPoint(c), z = t.InverseTransformPoint(o) - a; b.Expand(new Vector3(1 / e.x, 1 / e.y, 1 / e.z)); return b.Contains(a) || b.IntersectRay(new Ray(a, z), out float d) && d < z.magnitude * .93f;
    }
    void Montrer(Vector3 o, Vector3 c)
    {
        bool choc = Arene.I.cam.clearFlags == CameraClearFlags.SolidColor;                              // the white flash of the slam shows nothing of the scenery
        foreach (var l in TABLE) if (l.lieu) { bool pres = !choc && l.boite.SqrDistance(c) < 92 * 92; if (l.lieu.gameObject.activeSelf != pres) l.lieu.gameObject.SetActive(pres); } if (choc) return;      // in a straight line, for the road bends: the camera draws nothing beyond 90 m
        ronde = (ronde + 1) % 8; for (int i = 0; i < pieces.Count; i++)
        {
            var p = pieces[i]; bool tour = i % 8 == ronde; if (!tour && !(p.gene && (p.vu < 1 || (p.r.bounds.center - o).sqrMagnitude < 900))) continue; if (!p.r.gameObject.activeInHierarchy) continue;
            if (tour) { bool loin = p.r.bounds.SqrDistance(c) > 56 * 56; if (loin != p.loin) { p.loin = loin; if (p.vu >= 1 && p.fondu != null) p.r.sharedMaterials = loin ? p.fondu : p.plein; } }      // far away it melts into the mist before the camera stops drawing
            if (!p.gene) continue; float veut = Gene(p.r, c, o + Vector3.up * 1.2f) ? 0 : 1; if (p.vu == veut) continue; p.vu = Mathf.MoveTowards(p.vu, veut, Time.deltaTime * 3); bool plein = p.vu >= 1;
            p.r.shadowCastingMode = p.vu <= 0 || p.fondu == null && p.vu < .5f ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On; if (p.fondu == null) continue; p.r.sharedMaterials = plein && !p.loin ? p.plein : p.fondu; bloc.SetFloat(FONDU, p.vu); p.r.SetPropertyBlock(plein ? null : bloc);
        }
    }

    // ------------------------------------------------------------------ what Semis asks
    Semis semis; public Semis Semis => semis;
    public void Etendue(out Vector2 bas, out float cote) { bas = coin; cote = maille * N; }
    T Entre<T>(float s, float sur, System.Func<Place, T> f, System.Func<T, T, float, T> g) { float r = Rang(s, sur); int i = Mathf.Min((int)r, TABLE.Length - 2); return g(f(TABLE[i]), f(TABLE[i + 1]), r - i); }
    /// How thick the forest is along the road. Things change around the middle of the way between two places, after the ground and before the air.
    public float Bois(float s) => Mathf.Max(Entre(s, 26, l => l.foret.x, Mathf.Lerp), Etroit(s) * .85f);
    /// How burnt the trees are, 0 to 1: more and more over the last 35 m before the ash, and back twice as fast after it.
    public float Brule(float s) { var c = System.Array.Find(TABLE, l => l.nom == "Cendre"); return Mathf.Min(Mathf.InverseLerp(c.s0 - 48, c.s0 - 2, s), Mathf.InverseLerp(c.s1 + 20, c.s1 - 2, s)); }
    /// The shard of the moon that burnt them, in the ash.
    public Vector3 Eclat { get { var c = System.Array.Find(TABLE, l => l.nom == "Cendre"); return c.centre + c.sens * new Vector3(-13, 0, 14); } }
    /// 1 where the road is a path, 0 where it opens.
    public float Etroit(float s) { int i = 1; while (i < ou.Length - 1 && ou[i] < s) i++; return Mathf.InverseLerp(9, 6, Mathf.Lerp(route[i - 1].z, route[i].z, Mathf.InverseLerp(ou[i - 1], ou[i], s))); }
    /// Metres that a place which has been made keeps for its own scenery beyond the edge.
    public float Marge(float s) { foreach (var l in TABLE) if (l.lieu && s > l.s0 - 1 && s < l.s1 + 1) return l.foret.y; return 0; }
    /// On this side of the wall, and not on the forecourt? The gate is not there yet when all this is sown.
    public bool Devant(Vector3 p) { var g = TABLE[^1]; p = Quaternion.Inverse(g.sens) * (p - g.centre); return p.z < -4.5f && !(p.z > -38 && Mathf.Abs(p.x) < 12.5f); }
    /// Would something tall hide the castle from somebody who enters a place that opens, or the giant skull (Ossuaire, x 4 to 13, z 28 to 42) from somebody who walks through the ribs to it?
    public bool Vue(Vector3 p)
    {
        var os = System.Array.Find(TABLE, l => l.nom == "Ossuaire"); var crane = os.centre + os.sens * new Vector3(8.5f, 0, 35); for (float s = os.s0 - 8; s < os.s1 + 1; s += 3) { Vector3 c = Point(s, out _), v = crane - c, u = p - c; float t = Vector3.Dot(u, v) / v.sqrMagnitude; if (t > 0 && t < 1.2f && (u - v * t).magnitude < 7 * t + 2.5f) return true; }
        foreach (var l in TABLE) if (l.forme.Length > 2 && l.nom != "Riviere" && l.nom != "Porte") { Vector3 e = l == TABLE[0] ? Vector3.zero : Point(l.s0, out _), v = p - e; if (v.magnitude < (l == TABLE[0] ? 95 : 70) && Vector3.Angle(v, Chateau(e, out _)) < 7) return true; } return false;
    }

    /// Would something that high seem to grow out of the top of a pillar, for somebody who walks up the forecourt? The camera follows him 10 m behind.
    public bool Juche(Vector3 p, float haut)
    {
        var g = TABLE[^1]; if (Vector3.Distance(p, g.centre) > 75) return false; if (piliers == null) { var m = Resources.Load<Porte>("Porte"); piliers = m ? System.Array.ConvertAll(m.piliers, r => { var q = m.transform.InverseTransformPoint(r.transform.position); q.y = r.transform.TransformPoint(r.localBounds.center).y + Mathf.Abs(r.transform.TransformVector(r.localBounds.extents).y); return g.centre + g.sens * new Vector3(-q.x, q.y, -q.z); }) : new Vector3[0]; }
        for (float s = g.s0 - 16; s < Bout - 22; s += 2) { var c = Point(s, out _); foreach (var q in piliers) { Vector3 a = q - c, b = p - c; float h = a.y - 3.5f; a.y = 0; float la = a.magnitude, lb = b.magnitude; if (lb > la && (haut - 3.5f) / lb > h / la && Vector3.Angle(a, b) < 5) return true; } } return false;
    }
    Vector3[] piliers;

    // ------------------------------------------------------------------ what the shaders read: see Acte1.hlsl
    static readonly int CARTE = Shader.PropertyToID("_ActeCarte"), BORD = Shader.PropertyToID("_ActeBord"), CARTEV = Shader.PropertyToID("_ActeCarteV"), CHATEAU = Shader.PropertyToID("_ActeChateau"), AIR = Shader.PropertyToID("_ActeAir");
    const int N = 1024; const float AUTOUR = 45, CHATEAU_HAUT = 80, CHATEAU_LOIN = 60; float[] champ; Color32[] peint; Vector2 coin; float maille; Texture2D carte, bord;      // side of the map; ground painted around the road; height of the castle, and how far behind the gate it stands
    public static float Bruit(float x, float z, float e) => Mathf.PerlinNoise(x * e + 57.3f, z * e + 91.7f) * 2 - 1;
    /// The ground changes first: 5 m before the middle of the way between two places, by tongues some fifteen metres long and patches of a few metres, over about 30 m.
    void Peindre()
    {
        Vector2 a = route[0], b = a; foreach (var p in route) { a = Vector2.Min(a, (Vector2)p - Vector2.one * p.z); b = Vector2.Max(b, (Vector2)p + Vector2.one * p.z); } float cote = Mathf.Max(b.x - a.x, b.y - a.y) + 2 * AUTOUR; coin = (a + b - Vector2.one * cote) / 2; maille = cote / N;
        champ = new float[N * N]; var sol = peint = new Color32[N * N]; var bords = new ushort[N * N]; Parallel.For(0, N, j =>
        {
            for (int i = 0; i < N; i++)
            {
                float x = coin.x + (i + .5f) * maille, z = coin.y + (j + .5f) * maille, d = Champ(x, z), s = Long(x, z, out float ecart), n1 = Bruit(x, z, .062f), n2 = Bruit(x, z, .19f), n3 = Bruit(x, z, .75f); champ[j * N + i] = d;
                float rang = Rang(s + 5 + 21 * n1 + 13 * n2 + 4 * n3, 8), pave = Mathf.Min(d, Mathf.Lerp(5.4f, 13, rang - 6) - ecart) + 1.1f * n2 + .7f * n3; var c = Sol(rang); c.w *= Mathf.SmoothStep(0, 1, (pave + 1) / 1.6f);      // the paving is a way, not a whole field
                sol[j * N + i] = new((byte)(c.x * 255), (byte)(c.y * 255), (byte)(c.z * 255), (byte)(c.w * 255)); bords[j * N + i] = (ushort)(65535 * Mathf.Clamp01((d + .8f * n2 + .4f * n3) / 32 + .5f));
            }
        });
        carte = new Texture2D(N, N, TextureFormat.RGBA32, false, true) { name = "ActeCarte", wrapMode = TextureWrapMode.Clamp }; bord = new Texture2D(N, N, TextureFormat.R16, false, true) { name = "ActeBord", wrapMode = TextureWrapMode.Clamp }; bord.SetPixelData(bords, 0); bord.Apply(false, true);
        Shader.SetGlobalTexture(CARTE, carte); Shader.SetGlobalTexture(BORD, bord); Shader.SetGlobalVector(CARTEV, new(coin.x, coin.y, 1 / cote, 1));
    }
    /// The avenue crosses a void. The map is painted and the forest sown as if there were none, so that nothing moves in the other places; then the deck opens to its whole width, the void is painted, the floor gets its hole, and what hung over it goes.
    void Ouvrir()
    {
        pont = System.Array.Find(TABLE, l => l.lieu && l.lieu.vide.Length > 0); if (pont != null)
        {
            Parallel.For(0, N, j =>
            {
                for (int i = 0; i < N; i++)
                {
                    float x = coin.x + (i + .5f) * maille, z = coin.y + (j + .5f) * maille; var q = Local(new(x, 0, z)); if (q.z < ENTREE - 25 || q.z > FOND || Mathf.Abs(q.x) > 160) continue; int k = j * N + i; float d = Trou(q.x, q.z), n = 1.1f * Bruit(x, z, .19f) + .7f * Bruit(x, z, .75f);
                    champ[k] = Mathf.Min(Mathf.Max(champ[k], Mathf.Min(TABLIER - Mathf.Abs(q.x), Mathf.Min(q.z - ENTREE, SORTIE - q.z))), -d - .7f); if (d > .4f) { peint[k].g = peint[k].a = 255; continue; }
                    float pave = Mathf.SmoothStep(0, 1, (Mathf.Min(13 - Mathf.Abs(q.x), Mathf.Min(q.z - ENTREE - 3, SORTIE - q.z)) + n) / 1.6f); var c = peint[k]; float g = 1 - pave * .75f; peint[k] = new(c.r, (byte)(c.g * g), (byte)(c.b * g), (byte)Mathf.Max(c.a, 255 * pave * (1 - c.g * g / 255)));
                }
            });
            semis.Elaguer(Suspendu); foreach (var l in TABLE) if (l.lieu && l != pont) foreach (var r in l.lieu.GetComponentsInChildren<MeshRenderer>(true)) if (Suspendu(r.transform.position, .8f)) r.gameObject.SetActive(false); Arene.I.Paver(pont.lieu.sol, pont.centre, pont.sens);
        }
        carte.SetPixels32(peint); carte.Apply(false, true);
    }
    /// Way to the castle seen from c, and the tangent of half its height. A cheat for the picture: from the lake it stands right under the moon, once and a half as large. Both come back to the truth along the road, before the ash ends; it only ever grows while he walks on.
    Vector3 Chateau(Vector3 c, out float haut)
    {
        var g = TABLE[^1]; Vector3 v = g.centre + g.sens * Vector3.forward * CHATEAU_LOIN - c, l = -RenderSettings.sun.transform.forward; v.y = l.y = 0; float triche = 1 - Mathf.SmoothStep(0, 1, Long(c) / 300); haut = CHATEAU_HAUT / 2 / v.magnitude * (1 + .5f * triche); return Quaternion.Euler(0, Vector3.SignedAngle(v, l, Vector3.up) * triche, 0) * v.normalized;
    }
    void LateUpdate()
    {
        Vector3 o = Arene.I.cible.position, c = Arene.I.cam.transform.position; Voisiner(o); if ((c - la).sqrMagnitude > 9) { la = c; semis.Montrer(c); } Montrer(o, c); if (Racines.I) Racines.I.Voir(c);
        // the air changes last, 8 m after the middle, and all at once: the same four weights as the floor
        Shader.SetGlobalVector(AIR, Sol(Rang(Long(c) - 8, 34)));
        // the castle that the sky draws, until the mist lets the real gate through
        var v = Chateau(c, out float haut); Shader.SetGlobalVector(CHATEAU, new(v.x, v.z, haut, Mathf.SmoothStep(0, 1, Mathf.InverseLerp(56, 78, Vector3.Distance(c, TABLE[^1].centre)))));
    }
}
