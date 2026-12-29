using UnityEngine;

/// The prowler: the second kind of Ecorce, on four legs, as fast as the orc is slow. It never walks straight up to him as the husks do: a pack circles at the edge of the mist, then one of them runs in, crouches, its heart racing for .7 s, and leaps where he stands. One step aside is enough, and one blow kills it.
/// Everything the blade and the spells do to it is that of Ecorce: its body is modelled as if it were as tall as a husk, and Ech brings it down to its size, that of a small one. The prefab: menu Orc > 3 ter Rodeur.
public partial class Ecorce
{
    /// Metres, and how much it fills the bar. RONDE: the circle it runs around him; PRES: where it crouches; TOMBE: how close it has to land to claw him. FIXE: when it stops following him with its eyes. BOND: the leap in its clip. In seconds.
    public const float GRAND = 1.05f; const float RONDE = 6.2f, PRES = 2.9f, TOMBE = .60f, FIXE = .25f, BOND0 = .72f, BOND1 = 1.13f; const int ENSEMBLE_BOND = 2;
    bool chasse; float guette, tour = 1; Vector3 saut; static int Chassent { get { int n = 0; foreach (var e in Tous) if (e.vivant && e.chasse) n++; return n; } }
    /// Out of the mist, on the side he looks at more often than not; out of the mouth once it is open and near.
    void Surgir()
    {
        Ech = GRAND / HAUT; tour = Random.value < .35f ? -1 : 1; if (Gueule.Crache(this, false, false)) return; Vector3 orc = Orc.I.transform.position, place = orc; float note = -1;
        for (int i = 0; i < 14; i++) { var p = orc + Quaternion.Euler(0, Orc.I.cap + Random.Range(-95f, 95f), 0) * Vector3.forward * Random.Range(10f, 14f); float b = Acte1.I ? Acte1.I.Bord(p) : 1; if (b < .4f || Racines.Separe(p, orc)) continue; float n = Vector3.Distance(p, orc) * .2f; foreach (var e in Tous) if (e != this && e.vivant) n = Mathf.Min(n, Vector3.Distance(p, e.ici)); if (n > note) { note = n; place = p; } }
        Placer(note < 0 ? Acte1.Naissance(orc - Orc.I.transform.forward * 8, orc, false) : place);
    }
    /// What it decides; returns how fast it runs, 1 for its full speed.
    float Roder(float dt, Vector3 d, float dist, bool enrage)
    {
        saut = Vector3.zero; if (pause > 0) { pause -= dt; tAttaque = -1; chasse = false; return 0; }
        if (tAttaque >= 0)
        {
            float t0 = tAttaque; tAttaque += dt; if (tAttaque < FIXE || t0 < FIXE) elan = d / Mathf.Max(dist, .01f) * Mathf.Clamp(dist - .25f, .8f, 3.4f); if (tAttaque < BOND0) { Tourner(elan, 260 * dt); return 0; }
            if (t0 < BOND0) { souffle.Play(); griffe = false; }
            if (tAttaque < BOND1) saut = elan / (BOND1 - BOND0);      // it goes where he was half a second before: he who has moved is not bitten
            if (!griffe && tAttaque > BOND1 - .10f) { if (dist < TOMBE * Mathf.Max(1, Orc.I.Taille * 2) && Vector3.Dot(d, elan) > 0) { griffe = true; Orc.I.Encaisser(elan.normalized, this); if (!vivant) return 0; } else if (tAttaque > BOND1 + .06f) griffe = true; }
            if (tAttaque >= attaque.length) { tAttaque = -1; chasse = false; guette = Random.Range(1.8f, 4.5f); } return 0;
        }
        // in sight of the player, or he would be struck from behind without a warning
        var cam = Arene.I.cam.transform; bool vu = Vector3.Dot(transform.position - cam.position, cam.forward) > 0; Vector3 x = -d / Mathf.Max(dist, .01f), cap; float allure;
        guette -= dt; if (!chasse && vu && (guette <= 0 || enrage) && dist < RONDE + 4 && Chassent < (enrage ? 5 : ENSEMBLE_BOND)) chasse = true;
        if (chasse)
        {
            cap = Plat(Acte1.Vers(transform.position, Orc.I.transform.position) - transform.position).normalized; allure = Mathf.Lerp(.55f, 1, Mathf.InverseLerp(PRES, PRES + 3, dist));
            if (dist < PRES && vu) { tAttaque = 0; return 0; }
        }
        else { float loin = Mathf.Clamp((dist - RONDE) / 2.5f, -1, 1); cap = Vector3.Cross(Vector3.up, x) * (tour * (1 - .7f * Mathf.Abs(loin))) - x * loin; allure = dist > RONDE + 5 ? 1 : .52f; }
        Vector3 oeil = Plat(cam.position - Orc.I.transform.position); if (Vector3.Dot(x, oeil.normalized) > .35f && dist < oeil.magnitude + 1.2f) { var c = Vector3.Cross(Vector3.up, oeil.normalized); cap = c * (Vector3.Dot(c, x) < 0 ? -1 : 1) + x * .3f; allure = .8f; }      // never between the camera and him
        foreach (var e in Tous) { if (!e.vivant || e == this) continue; var v = new Vector3(transform.position.x - e.ici.x, 0, transform.position.z - e.ici.z); float l = v.magnitude; if (l < 1.5f) cap += v / Mathf.Max(l, .1f) * (1.5f - l) * (e.rodeur ? 1.6f : .9f); }
        foreach (var r in Arene.I.Rochers) { var v = new Vector3(transform.position.x - r.x, 0, transform.position.z - r.y); float l = v.magnitude, bord = l - r.z; if (bord < 1.2f && Vector3.Dot(v, cap) < 0) { v /= l; var c = Vector3.Cross(Vector3.up, v); cap += (c * (Vector3.Dot(c, cap) < 0 ? -1 : 1) + v * .6f) * (1 - Mathf.Clamp01(bord / 1.2f)) * 1.8f; } }
        Tourner(cap, 420 * dt); return allure * (1 + .2f * ton);
    }
    Vector3 elan;

    // ------------------------------------------------------------------ out of the mouth, all kinds
    float jet = 1; Vector3 jetDe, jetVers;
    /// Thrown out of the mouth of the skull, from inside it to the ground in front: see Gueule.cs.
    public void Cracher(Vector3 de, Vector3 vers, float metres, bool elite = false) { Ech = metres / HAUT; Elite = elite; Placer(de); jetDe = de; jetVers = vers; jet = 0; transform.rotation = Quaternion.LookRotation(Plat(vers - de)); }
    void Jaillir(float dt)
    {
        float l = Plat(jetVers - jetDe).magnitude, v = rodeur ? 6.5f : 3.2f; jet = Mathf.Min(1, jet + dt * v / l); var avant = transform.position; var p = Vector3.Lerp(jetDe, jetVers, jet); p.y = Mathf.Lerp(jetDe.y, 0, jet) + (rodeur ? 5.6f * jet * (1 - jet) : 0); transform.position = p; ici = p;      // the prowlers leap over the others
        Vitesse = dt > 0 ? (p - avant) / dt : Vector3.zero; pMarche = 1; pas = Mathf.Repeat(pas + dt * (rodeur ? .8f : 2.2f) / marche.length, 1); if (jet >= 1) { p.y = 0; transform.position = ici = p; } Poser();
    }
}
