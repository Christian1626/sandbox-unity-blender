using System.Collections.Generic;
using UnityEngine;

/// Training dummy: sliced along the real plane of the blade, blown away by the ground slam, burnt to embers, then back again.
public class Mannequin : MonoBehaviour
{
    public Mesh entier; public Material[] matieres;
    public static readonly List<Mannequin> Tous = new();
    class Morceau { public Transform t; public MeshRenderer r; public Mesh m; public Vector3 centre, vit, axe, p0; public Quaternion r0 = Quaternion.identity; public float coupe = -1e9f, lib = 1e9f, tour, sol = .12f, feu0 = 1e9f, feu1 = 1e9f, touche = -1e9f, arrivee = -1, angArr; public bool debout = true; public Vector3 axeBerce; public float[] berceT, berceA; public MaterialPropertyBlock b = new(); }
    readonly List<Morceau> morceaux = new(); float V, vide = -1; CapsuleCollider corps;
    static readonly int BR = Shader.PropertyToID("_Brulure"), CH = Shader.PropertyToID("_Chaleur"), FL = Shader.PropertyToID("_Flash");
    static readonly float[] FEU_T = { 0, 2, 6, 9 }, FEU_A = { 1, .8f, .1f, 0 };
    const float RETOUR = 75, POUSSE = 26;                          // frames before the dummy comes back, and frames it takes to grow

    public bool Debout => morceaux.Exists(m => m.debout) && vide < 0;
    void Awake() { corps = GetComponent<CapsuleCollider>(); Entier(); }
    void OnEnable() => Tous.Add(this);
    void OnDisable() => Tous.Remove(this);
    void Entier() { morceaux.Add(Creer(entier)); corps.enabled = true; }
    Morceau Creer(Mesh m)
    {
        var g = new GameObject("Morceau"); g.transform.SetParent(transform, false); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterials = matieres; return new Morceau { t = g.transform, r = r, m = m, centre = m.bounds.center };
    }
    void Retirer(Morceau m) { if (m.m != entier) Destroy(m.m); Destroy(m.t.gameObject); morceaux.Remove(m); }

    /// coup 0, 1 or 2. q turns the recorded frame of the hit onto the real one.
    public void Trancher(int coup, Vector3 point, Vector3 normale, Quaternion q)
    {
        corps.enabled = false;
        foreach (var x in morceaux.FindAll(m => m.debout))
        {
            var pl = x.t.InverseTransformPoint(point); var nl = x.t.InverseTransformDirection(normale); Decoupe.Couper(x.m, pl, nl, out var h, out var b); Vector3 p = x.t.localPosition; Quaternion r = x.t.localRotation; Retirer(x);
            for (int k = 0; k < 2; k++)
            {
                var me = k == 0 ? h : b; if (!me) continue; var m = Creer(me); m.t.localPosition = p; m.t.localRotation = r; m.p0 = p; m.r0 = r; m.coupe = m.touche = V; morceaux.Add(m); float s = k == 0 ? 1 : -1;
                if (coup == 2) { Vector3 c = Vector3.ProjectOnPlane(normale, Vector3.up).normalized * s; Voler(m, 1, c * 3.2f + q * Vector3.forward * 1.3f + Vector3.up * 3.3f, Vector3.Cross(Vector3.up, c), 330, 9, 30, .15f); }
                else if (k == 0 && coup == 0) Voler(m, 1, q * new Vector3(-1.1f, 3.6f, 1.5f), q * new Vector3(.3f, -.4f, 1), 420, 6, 20, .12f);
                else if (k == 0) Voler(m, 1, q * new Vector3(-4.2f, 2.9f, .9f), q * new Vector3(.2f, -.1f, 1), 760, 16, 28, .12f);
                else if (coup == 0) { m.axeBerce = q * new Vector3(1, 0, .35f); m.berceT = new float[] { 0, 2, 6, 10, 21 }; m.berceA = new[] { 0, .05f, .34f, .30f, .36f }; m.feu0 = V + 4; m.feu1 = V + 21; m.debout = false; }
                else { m.axeBerce = q * Vector3.forward; m.berceT = new float[] { 0, 3, 5, 8, 12, 16, 20 }; m.berceA = new[] { 0, -.03f, -.20f, .10f, -.05f, .02f, 0 }; m.feu0 = V + 45; m.feu1 = V + 62; }
            }
        }
    }
    public void Souffler(Vector3 centre)
    {
        foreach (var m in morceaux) if (m.debout)
        {
            Vector3 d = transform.position - centre; d.y = 0; d = d.sqrMagnitude < .01f ? Vector3.forward : d.normalized; m.p0 = m.t.localPosition; m.r0 = m.t.localRotation; m.touche = V;
            Voler(m, 0, d * 3.6f + Vector3.up * 3, Vector3.Cross(Vector3.up, d) + Vector3.up * .2f, 300, 5, 23, .2f);
        }
        corps.enabled = false;
    }
    void Voler(Morceau m, float delai, Vector3 vit, Vector3 axe, float tour, float f0, float f1, float sol) { m.debout = false; m.berceT = null; m.lib = V + delai; m.vit = vit; m.axe = axe; m.tour = tour; m.sol = sol; m.feu0 = V + f0; m.feu1 = V + f1; m.centre = m.m.bounds.center; }
    static float Courbe(float[] t, float[] a, float x) { if (x <= t[0]) return a[0]; for (int i = 1; i < t.Length; i++) if (x < t[i]) return Mathf.Lerp(a[i - 1], a[i], Mathf.InverseLerp(t[i - 1], t[i], x)); return a[^1]; }

    void Update()
    {
        V += Time.deltaTime * 30; float pousse = 0;
        if (morceaux.Count == 0)
        {
            if (vide < 0) vide = V;
            if (V - vide > RETOUR && Orc.I && Vector3.Distance(Orc.I.transform.position, transform.position) > 1.1f) { Entier(); morceaux[0].touche = -1e9f; vide = V; }
        }
        else if (vide >= 0) { pousse = 1.05f * (1 - (V - vide) / POUSSE); if (pousse <= 0) { pousse = 0; vide = -1; } }
        for (int i = morceaux.Count - 1; i >= 0; i--)
        {
            var m = morceaux[i]; if (V > m.feu1) { Retirer(m); if (morceaux.Count == 0) vide = -1; continue; }
            if (V >= m.lib)
            {
                // ballistic flight about the centre of the piece, settles on the floor
                float t = (V - m.lib) / 30, f = (1 - Mathf.Exp(-1.2f * t)) / 1.2f, ang = m.tour * t; Vector3 c0 = m.p0 + m.r0 * m.centre, d = new Vector3(m.vit.x * f, m.vit.y * t - 4.905f * t * t, m.vit.z * f);
                if (c0.y + d.y < m.sol && t > .05f) { if (m.arrivee < 0) { m.arrivee = V; m.angArr = ang; } float a = V - m.arrivee; d.y = m.sol - c0.y + .10f * Mathf.Abs(Mathf.Sin(a * .55f)) * Mathf.Exp(-a * .25f); ang = m.angArr + (ang - m.angArr) * Mathf.Exp(-a * .3f) * .3f; }
                var r = Quaternion.AngleAxis(ang, transform.InverseTransformDirection(m.axe)) * m.r0; m.t.localRotation = r; m.t.localPosition = c0 + transform.InverseTransformDirection(d) - r * m.centre;
            }
            else if (m.berceT != null) { m.t.localRotation = Quaternion.AngleAxis(Courbe(m.berceT, m.berceA, V - m.coupe) * Mathf.Rad2Deg, transform.InverseTransformDirection(m.axeBerce)) * m.r0; }
            m.b.SetFloat(BR, Mathf.Max(pousse, 1.05f * Mathf.InverseLerp(m.feu0, m.feu1, V))); m.b.SetFloat(CH, m.coupe < 0 ? 0 : Mathf.Lerp(1, .1f, (V - m.coupe - 3) / 11)); m.b.SetFloat(FL, Courbe(FEU_T, FEU_A, V - m.touche)); m.r.SetPropertyBlock(m.b);
        }
    }
}
