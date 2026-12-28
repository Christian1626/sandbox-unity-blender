using System.Collections.Generic;
using UnityEngine;

/// Roots as thick as trunks that close the way out of the lake. While he is too small his blade bounces off them; once he has grown enough he cuts them himself, in one blow, and the way stays open. They stop the feet by discs added to those of Acte1: him, the husks and the surf alike.
public class Racines : MonoBehaviour
{
    public static Racines I; public bool Ferme { get; private set; } Vector3 centre, sens, cote; float large; readonly List<GameObject> bois = new(); const float RAYON = .9f;
    void Awake()
    {
        I = this; var a = Acte1.I; centre = a.Point(Acte1.TABLE[1].s0 + 6.2f, out sens);      // under the first arch of the gorge
        cote = Vector3.Cross(Vector3.up, sens); large = a.Bord(centre) + 1.2f;
    }
    void OnDestroy() { if (I == this) I = null; }
    /// Does the closed wall stand between the two?
    public static bool Separe(Vector3 a, Vector3 b) => I && I.Ferme && Vector3.Dot(a - I.centre, I.sens) > 0 != Vector3.Dot(b - I.centre, I.sens) > 0;
    public void Fermer()
    {
        Oter(); Ferme = true; var l = new List<Vector3>(); for (float x = -large; x <= large; x += RAYON) { var p = centre + cote * x; l.Add(new(p.x, p.z, RAYON)); } Acte1.I.Barrer(l.ToArray());
        var d = Orc.I.donnees; for (int i = 0; i < 14; i++) { var g = Tornade.Objet("Racine", d.racines[i % d.racines.Length], d.bois, 0); g.enabled = true; g.transform.SetParent(transform); g.transform.SetPositionAndRotation(centre + cote * (large * (i / 6.5f - 1)), Quaternion.Euler(0, i * 97, 0)); g.transform.localScale = Vector3.one * 2.6f; bois.Add(g.gameObject); }
    }
    /// As if they had never been there.
    public void Oter() { foreach (var g in bois) Destroy(g); bois.Clear(); if (Ferme) { Ferme = false; Acte1.I.Barrer(null); } }
    /// Would a blow of his reach them from where he stands?
    public static bool Atteint(Orc o)
    {
        if (!Partie.En || !I || !I.Ferme) return false; var x = I.centre - o.transform.position; float d = Vector3.Dot(x, I.sens); return Mathf.Abs(d) < RAYON + 2.4f * o.Taille && Mathf.Abs(Vector3.Dot(x, I.cote)) < I.large + 1 && Vector3.Dot(o.transform.forward, I.sens) * Mathf.Sign(d) > .4f;
    }
    /// The blade is on them. True: they are cut.
    public bool Frapper(Orc o)
    {
        Vector3 av = o.transform.forward, p = o.transform.position + av * (1.6f * o.Taille) + Vector3.up * (.55f * o.Taille); if (!Partie.I.Pleine) { o.sons.Serrer(false); Effet.Lancer(o.donnees.demesure[5], 3, p, Quaternion.LookRotation(-av)); Arene.I.Percuter(p, .02f); Arene.I.Secouer(9, 16); return false; }
        o.sons.Effort(); o.sons.FrapperSol(); Arene.I.Ralentir(.28f, .34f); Arene.I.Secouer(56, 74); Arene.I.Percuter(p, .05f); Effet.Lancer(o.donnees.demesure[5], 0, p, Quaternion.LookRotation(av)); Oter(); return true;
    }
}
