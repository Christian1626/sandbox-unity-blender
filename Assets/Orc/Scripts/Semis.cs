using System.Collections.Generic;
using UnityEngine;

/// What is sown along the road of act 1, always the same way: the forest and its edge (kit Resources/Acte1/Lisiere), and the small pieces of each place (kits Semis_<Nom>), the first ones 38 m before it, rare then many, the last ones as far after it. Two places next to each other are always mixed.
/// A kit is a prefab whose children are the pieces. A child of theirs named Rayon tells by its scale in x how wide they are for the feet, 0 for what one walks through. In Lisiere the names count: Geant, Geant_Mi (burnt on the side of its z), Geant_Noir (charred), Souche, Couche, Mur and Talus (lie along the road, by their x; the roots of Mur come down towards -z).
public class Semis
{
    /// forme: 0 to 4, the trees of the arena; 5 to 9 the same, lighter, for the rows behind; 10 to 14 charred.
    public struct Arbre { public Vector3 p; public float cap, taille; public int forme; }
    public readonly List<Arbre> arbres = new(); public readonly List<Vector3> obstacles = new();
    class Objet { public GameObject g; public Vector3 p; public float loin, r; } readonly List<Objet> objets = new();
    class Graine { public GameObject g; public string nom; public float r; }
    struct Coin { public Vector3 p; public float b, s, a, c; }                                          // a spot: metres inside the walkable ground, metres along the road, two dice of its own
    const float AVANT = 38, PROFOND = 27; readonly Acte1 acte; readonly Transform racine; readonly System.Random h = new(1912); readonly Dictionary<(int, int), List<Vector3>> pris = new(); float Al(float a, float b) => a + (b - a) * (float)h.NextDouble();

    /// 0 healthy, 1 burnt on one side, 2 charred: healthy ones, then a few half-burnt among them, then mostly those, then the black ones.
    int Brule(Coin q, float melange) { float b = acte.Brule(q.s + melange * Acte1.Bruit(q.p.x, q.p.z, .11f)); return q.c < Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.55f, 1, b)) ? 2 : q.c < Mathf.SmoothStep(0, 1, b / .7f) ? 1 : 0; }
    static Graine[] Kit(string nom)
    {
        var m = Resources.Load<GameObject>("Acte1/" + nom); var l = new List<Graine>(); if (m) foreach (Transform t in m.transform) { var r = t.Find("Rayon"); l.Add(new Graine { g = t.gameObject, nom = t.name, r = r ? r.localScale.x : 0 }); } return l.ToArray();
    }
    /// Is this spot at least this far from all that has been put down? If so it is taken, for a piece this wide.
    bool Prendre(Vector3 p, float r, float large = -1)
    {
        int i = Mathf.FloorToInt(p.x / 8), j = Mathf.FloorToInt(p.z / 8); for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) if (pris.TryGetValue((i + x, j + y), out var l)) foreach (var o in l) { float d = r + o.z; if ((o.x - p.x) * (o.x - p.x) + (o.y - p.z) * (o.y - p.z) < d * d) return false; }
        Occuper(p.x, p.z, large < 0 ? r : large); return true;
    }
    void Occuper(float x, float z, float r) { var k = (Mathf.FloorToInt(x / 8), Mathf.FloorToInt(z / 8)); if (!pris.TryGetValue(k, out var l)) pris[k] = l = new(); l.Add(new(x, z, r)); }
    void Mettre(Graine g, Vector3 p, float cap, float e, float b)
    {
        var o = Object.Instantiate(g.g, racine); var t = g.g.transform; o.transform.SetPositionAndRotation(p + Vector3.up * t.localPosition.y * e, Quaternion.Euler(0, cap, 0) * t.localRotation); o.transform.localScale = t.localScale * e; float haut = 0; foreach (var r in o.GetComponentsInChildren<MeshRenderer>()) { haut = Mathf.Max(haut, r.bounds.max.y); if (r.bounds.max.y > 1.2f) acte.Compter(r, true); }
        float ray = g.r * e; if (ray > 0 && b > -ray) obstacles.Add(new(p.x, p.z, ray)); objets.Add(new Objet { g = o, p = p, r = ray, loin = haut > 4 ? 92 : 60 }); o.SetActive(false);
    }

    public Semis(Acte1 a, List<Vector3> deja)
    {
        acte = a; racine = new GameObject("Semis").transform; racine.SetParent(a.transform); foreach (var o in deja) Occuper(o.x, o.y, o.z + .3f);
        var os = System.Array.Find(Acte1.TABLE, l => l.nom == "Ossuaire"); for (float x = 4; x <= 13; x += 3) for (float z = 28; z <= 42; z += 2.8f) { var p = os.centre + os.sens * new Vector3(x, 0, z); Occuper(p.x, p.z, 2.5f); }      // the giant skull lies there, past the way out of the ossuary, and has to be seen
        // every spot of the act that is near enough to the road, in a random order
        var coins = new List<Coin>(); a.Etendue(out var bas, out float cote); const float PAS = 1.5f; for (float z = 0; z < cote; z += PAS) for (float x = 0; x < cote; x += PAS) { var p = new Vector3(bas.x + x + Al(0, PAS), 0, bas.y + z + Al(0, PAS)); float b = a.Bord(p); if (b < -PROFOND || !a.Devant(p)) continue; coins.Add(new Coin { p = p, b = b, s = a.Long(p), a = Al(0, 1), c = Al(0, 1) }); }
        for (int i = coins.Count - 1; i > 0; i--) { int j = h.Next(i + 1); (coins[i], coins[j]) = (coins[j], coins[i]); }
        // edge of the forest: banks and walls of roots first, for they need the room; then what lies there, then the giants
        var lisiere = Kit("Lisiere"); Graine[] G(System.Predicate<string> f) => System.Array.FindAll(lisiere, g => f(g.nom)); Graine[] murs = G(n => n.StartsWith("Mur") || n.StartsWith("Talus")), couches = G(n => n.StartsWith("Couche")), souches = G(n => n.StartsWith("Souche")), noirs = G(n => n.StartsWith("Geant_Noir")), demis = G(n => n.StartsWith("Geant_Mi")), geants = G(n => n.StartsWith("Geant") && !n.StartsWith("Geant_Noir") && !n.StartsWith("Geant_Mi"));
        float Cap(Vector3 d) => Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; Graine Un(Graine[] l) => l[h.Next(l.Length)];
        foreach (var q in coins)
        {
            if (murs.Length == 0 || q.b > -1.9f || q.b < -2.7f || q.a > a.Etroit(q.s) || a.Marge(q.s) > 4 || !Prendre(q.p, 3.6f, 1.6f)) continue; var g = Un(murs); float cap = Cap(a.Dedans(q.p)) + (g.nom.StartsWith("Mur") || q.c < .5f ? 180 : 0); var x = Quaternion.Euler(0, cap, 0) * Vector3.right; Occuper(q.p.x + x.x * 3.4f, q.p.z + x.z * 3.4f, 1.2f); Occuper(q.p.x - x.x * 3.4f, q.p.z - x.z * 3.4f, 1.2f); Mettre(g, q.p, cap + Al(-7, 7), Al(.85f, 1.15f), q.b - 2);      // the roots of a wall come down on the side of the road
        }
        foreach (var q in coins) if (couches.Length > 0 && q.b < -2.4f && q.b > -7 && q.a < .5f && a.Marge(q.s) < 4 && a.Brule(q.s) < .6f && Prendre(q.p, 5, 2)) Mettre(Un(couches), q.p, Cap(a.Dedans(q.p)) + (q.c < .5f ? 180 : 0) + Al(-18, 18), Al(.8f, 1.1f), q.b);
        foreach (var q in coins)
        {
            int brule = Brule(q, 7); var l = brule == 2 ? noirs : brule == 1 ? demis : geants; if (l.Length == 0) continue; var g = l[(int)(q.a * 977) % l.Length]; float e = .8f + .45f * (q.a * 31 % 1), bois = a.Bois(q.s); if (q.b > -Mathf.Max(g.r * e + .7f, a.Marge(q.s)) || q.b < -15 || q.a > bois || a.Vue(q.p) || a.Juche(q.p, 18) || !Prendre(q.p, Mathf.Lerp(7, 3.8f, bois), 1.9f)) continue; Mettre(g, q.p, brule == 1 ? Cap(a.Eclat - q.p) + Al(-25, 25) : q.c * 360, e, q.b);      // the black side is its z
        }
        foreach (var q in coins) if (souches.Length > 0 && q.b < -1 && q.b > -9 && q.a < .4f && a.Marge(q.s) < 4 && a.Brule(q.s) < .6f && Prendre(q.p, 2, 1.3f)) Mettre(Un(souches), q.p, q.c * 360, Al(.7f, 1.2f), q.b);
        // the trees: thick along the ways, thin around the places that open
        foreach (var q in coins)
        {
            float bois = a.Bois(q.s), fond = Mathf.InverseLerp(0, -PROFOND, q.b); if (q.b > -Mathf.Max(1.3f, a.Marge(q.s)) || a.Vue(q.p) || a.Juche(q.p, 9) || !Prendre(q.p, Mathf.Lerp(1.35f, 2.3f, fond) / Mathf.Sqrt(bois))) continue;
            int n = h.Next(5); arbres.Add(new Arbre { p = q.p, cap = q.c * 360, taille = Al(.8f, 1.3f), forme = Brule(q, 9) == 2 ? 10 + n : q.b < -8 ? 5 + n : n });
        }
        // the small pieces. Those that stop the feet stay against the edge; the others lie everywhere, but few in the middle, and hardly any on the open water where he wakes up
        var kits = System.Array.ConvertAll(Acte1.TABLE, l => Kit("Semis_" + l.nom)); var poids = new float[kits.Length]; foreach (var q in coins)
        {
            if (q.b < -7) continue; float somme = 0, s = q.s + 6 * Acte1.Bruit(q.p.x, q.p.z, .13f); for (int i = 0; i < kits.Length; i++) { var l = Acte1.TABLE[i]; float d = kits[i].Length == 0 ? 0 : Mathf.Clamp01(1 - Mathf.Max(l.s0 - s, s - l.s1, 0) / AVANT); somme += poids[i] = d * d; }
            if (q.a > Mathf.Min(somme, 1) * (q.b > 1.5f ? .05f : .24f) * (q.p.sqrMagnitude < 484 ? .2f : 1)) continue; float x = q.c * somme; int k = 0; while (k < kits.Length - 1 && (x -= poids[k]) > 0) k++; if (kits[k].Length == 0) continue; var g = Un(kits[k]); float e = Al(.75f, 1.25f); if (g.r > 0 && q.b > .3f || !Prendre(q.p, Mathf.Max(g.r * e, .45f))) continue; Mettre(g, q.p, Al(0, 360), e, q.b);
        }
    }
    /// Takes away what hangs over the void (place, radius: does it?). A tree goes out of sight instead: Nature and the crows throw their dice once for each.
    public void Elaguer(System.Func<Vector3, float, bool> pend) { objets.RemoveAll(o => pend(o.p, o.r + .8f)); obstacles.RemoveAll(o => pend(new(o.x, 0, o.y), o.z + .8f)); for (int i = 0; i < arbres.Count; i++) if (pend(arbres[i].p, 1.6f)) { var a = arbres[i]; a.p += Vector3.down * 9000; arbres[i] = a; } }
    /// Wakes up what is near the camera c. Beyond, the mist hides it, and what stands above the mist has melted.
    public void Montrer(Vector3 c) { foreach (var o in objets) { bool b = (o.p - c).sqrMagnitude < o.loin * o.loin; if (o.g.activeSelf != b) o.g.SetActive(b); } }
}
