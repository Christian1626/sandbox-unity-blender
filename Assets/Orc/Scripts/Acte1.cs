using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

/// Act 1: one road, from the black lake to the gate of antlers. TABLE says where everything is; the walkable ground, the painted floor, the places, the framing of the camera and the way of the husks all come from it. Added by Arene.
/// Frame of the act: x to the right, z towards the gate, in metres. The moon stands Porte.LUNE degrees to the left of z. The game starts at the origin of the world, in the lake.
[DefaultExecutionOrder(110)] public class Acte1 : MonoBehaviour
{
    public static Acte1 I;
    /// False: the endless arena of before, nothing else to change.
    public static bool Voulu = true;

    /// One line of the table. x, z, cap: its centre and its heading in the frame of the act. forme: its walkable ground in its own frame, a chain of discs (x, z, radius) and the straight sides between two of them; the last disc of a place is joined to the first one of the next. sol: water, ash, bare earth, paving, as in _ActeCarte.
    public class Place
    {
        public readonly string nom, titre; public readonly float x, z, cap; public readonly Vector4 sol; public readonly Vector3[] forme;
        public Lieu lieu; public Vector3 centre; public Quaternion sens; public float s0, s1;                                       // put on the road at launch; s0, s1: where it starts and ends along the road
        public Place(string nom, string titre, float x, float z, float cap, Vector4 sol, params Vector3[] forme) { this.nom = nom; this.titre = titre; this.x = x; this.z = z; this.cap = cap; this.sol = sol; this.forme = forme; }
    }
    static Vector3 P(float x, float z, float r) => new(x, z, r);
    public static readonly Place[] TABLE =
    {
        new("Lac",      "lac noir",          100,   0, -10, new(1, 0, 0, 0),     P(0, -9, 25), P(0, 0, 30), P(0, 9, 25), P(0, 30, 5)),      // about an ellipse, 30 m to each side, 34 m to each end
        new("Gorge",    "gorge de racines",   93,  58, -12, new(0, 0, .35f, 0),  P(0, -20, 4.5f), P(0, 20, 4.5f)),
        new("Ossuaire", "ossuaire",           83, 106, -14, new(0, 0, 1, 0),     P(0, -20, 4.5f), P(0, -11, 11), P(0, 11, 11), P(-.8f, 20, 4.5f)),
        new("Riviere",  "rivière de bois",    62, 156, -28, new(0, 0, .45f, 0),  Riviere()),
        new("Vaincus",  "champ des vaincus",  38, 208, -20, new(0, 0, .8f, 0),   P(0, -21, 5), P(0, 0, 23), P(0, 21, 5), P(3.5f, 28, 4.5f)),
        new("Cendre",   "forêt de cendre",    14, 264, -14, new(0, 1, 0, 0),     P(0, -23, 5), P(0, 0, 25), P(0, 23, 5)),
        new("Allee",    "allée des gardes",    0, 322,   0, new(0, 0, 0, 1),     P(0, -28, 5), P(0, 28, 5)),
        new("Porte",    "porte aux ramures",   0, 400,   0, new(0, 0, 0, 1),     P(0, -44, 6), P(0, -34, 13), P(0, -10, 13)),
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
        var r = new List<Vector3>(); var bouts = new List<int>(); foreach (var l in TABLE) { l.centre += origine; bouts.Add(r.Count); foreach (var p in l.forme) { var m = l.centre + l.sens * new Vector3(p.x, 0, p.y); r.Add(new(m.x, m.z, p.z)); } bouts.Add(r.Count - 1); }
        route = r.ToArray(); ou = new float[route.Length]; for (int i = 1; i < ou.Length; i++) ou[i] = ou[i - 1] + ((Vector2)(route[i] - route[i - 1])).magnitude;
        for (int i = 0; i < TABLE.Length; i++) { TABLE[i].s0 = ou[bouts[2 * i]]; TABLE[i].s1 = ou[bouts[2 * i + 1]]; } joints = new float[TABLE.Length - 1]; for (int i = 0; i < joints.Length; i++) joints[i] = (TABLE[i].s1 + TABLE[i + 1].s0) / 2;
        Porte.Poser(TABLE[^1].centre, tour.eulerAngles.y); Peindre(); foreach (var l in TABLE) { var g = Resources.Load<GameObject>("Acte1/" + l.nom); if (!g) continue; g = Instantiate(g, l.centre, l.sens, transform); l.lieu = g.TryGetComponent<Lieu>(out var x) ? x : g.AddComponent<Lieu>(); }      // a place that has not been made yet is only its floor
    }
    /// He wakes up in the water, looking at the castle.
    void Start() { var v = TABLE[^1].centre - Orc.I.transform.position; Orc.I.cap = Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg; Orc.I.transform.rotation = Quaternion.Euler(0, Orc.I.cap, 0); }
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

    // ------------------------------------------------------------------ what the shaders read: see Acte1.hlsl
    static readonly int CARTE = Shader.PropertyToID("_ActeCarte"), BORD = Shader.PropertyToID("_ActeBord"), CARTEV = Shader.PropertyToID("_ActeCarteV"), CHATEAU = Shader.PropertyToID("_ActeChateau"), AIR = Shader.PropertyToID("_ActeAir");
    const int N = 1024; const float AUTOUR = 45, CHATEAU_HAUT = 80, CHATEAU_LOIN = 60; float[] champ; Vector2 coin; float maille; Texture2D carte, bord;      // side of the map; ground painted around the road; height of the castle, and how far behind the gate it stands
    static float Bruit(float x, float z, float e) => Mathf.PerlinNoise(x * e + 57.3f, z * e + 91.7f) * 2 - 1;
    /// The ground changes first: 5 m before the middle of the way between two places, by tongues some fifteen metres long and patches of a few metres, over about 30 m.
    void Peindre()
    {
        Vector2 a = route[0], b = a; foreach (var p in route) { a = Vector2.Min(a, (Vector2)p - Vector2.one * p.z); b = Vector2.Max(b, (Vector2)p + Vector2.one * p.z); } float cote = Mathf.Max(b.x - a.x, b.y - a.y) + 2 * AUTOUR; coin = (a + b - Vector2.one * cote) / 2; maille = cote / N;
        champ = new float[N * N]; var sol = new Color32[N * N]; var bords = new ushort[N * N]; Parallel.For(0, N, j =>
        {
            for (int i = 0; i < N; i++)
            {
                float x = coin.x + (i + .5f) * maille, z = coin.y + (j + .5f) * maille, d = Champ(x, z), s = Long(x, z, out float ecart), n1 = Bruit(x, z, .062f), n2 = Bruit(x, z, .19f), n3 = Bruit(x, z, .75f); champ[j * N + i] = d;
                float rang = Rang(s + 5 + 21 * n1 + 13 * n2 + 4 * n3, 8), pave = Mathf.Min(d, Mathf.Lerp(5.4f, 13, rang - 6) - ecart) + 1.1f * n2 + .7f * n3; var c = Sol(rang); c.w *= Mathf.SmoothStep(0, 1, (pave + 1) / 1.6f);      // the paving is a way, not a whole field
                sol[j * N + i] = new((byte)(c.x * 255), (byte)(c.y * 255), (byte)(c.z * 255), (byte)(c.w * 255)); bords[j * N + i] = (ushort)(65535 * Mathf.Clamp01((d + .8f * n2 + .4f * n3) / 32 + .5f));
            }
        });
        carte = new Texture2D(N, N, TextureFormat.RGBA32, false, true) { name = "ActeCarte", wrapMode = TextureWrapMode.Clamp }; carte.SetPixels32(sol); carte.Apply(false, true); bord = new Texture2D(N, N, TextureFormat.R16, false, true) { name = "ActeBord", wrapMode = TextureWrapMode.Clamp }; bord.SetPixelData(bords, 0); bord.Apply(false, true);
        Shader.SetGlobalTexture(CARTE, carte); Shader.SetGlobalTexture(BORD, bord); Shader.SetGlobalVector(CARTEV, new(coin.x, coin.y, 1 / cote, 1));
    }
    void LateUpdate()
    {
        Vector3 o = Arene.I.cible.position, c = Arene.I.cam.transform.position; float s = Long(o); foreach (var l in TABLE) if (l.lieu) { bool pres = s > l.s0 - 90 && s < l.s1 + 90; if (l.lieu.gameObject.activeSelf != pres) l.lieu.gameObject.SetActive(pres); }      // the camera draws nothing beyond 90 m
        // the air changes last, 8 m after the middle, and all at once: the same four weights as the floor
        Shader.SetGlobalVector(AIR, Sol(Rang(Long(c) - 8, 34)));
        // the castle that the sky draws, until the mist lets the real gate through
        var g = TABLE[^1]; Vector3 v = g.centre + g.sens * Vector3.forward * CHATEAU_LOIN - c; v.y = 0; float loin = v.magnitude; Shader.SetGlobalVector(CHATEAU, new(v.x / loin, v.z / loin, CHATEAU_HAUT / 2 / loin, Mathf.SmoothStep(0, 1, Mathf.InverseLerp(56, 78, loin - CHATEAU_LOIN))));
    }
}
