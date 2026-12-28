using System;
using System.Collections.Generic;
using UnityEngine;

/// Plays one group of combo effects. Nothing is simulated: every layer is a function of V, the video frame of the Blender render.
public class Effet : MonoBehaviour
{
    [Serializable] public class Piste { public Renderer rendu; public Light lumiere; public float v0, v1; public bool solide; public Canal pos, rot, ech, lueur; public Canal[] valeurs; [NonSerialized] public bool tu; [NonSerialized] public float portee; [NonSerialized] public int[] ids; [NonSerialized] public MaterialPropertyBlock b; }
    public Piste[] pistes; public Vector3 impact; public float fin = 100, fondu0 = 1e9f, fondu1 = 1e9f; public bool enBoucle;
    [NonSerialized] public float V; Effet modele;
    /// Its lights: do they count, may they shine, and until when. The player sets how many copies of the same effect shed light at once: the first ones do, for their whole life, so that none goes out halfway.
    bool compte, sombre; float finLumiere = -1; static readonly Dictionary<Effet, int> allumes = new();
    static readonly Dictionary<Effet, Stack<Effet>> reserve = new();
    static readonly int T = Shader.PropertyToID("_T"), IMP = Shader.PropertyToID("_Imp"), FONDU = Shader.PropertyToID("_Fondu"), LUEUR = Shader.PropertyToID("_Lueur");
    const float WATT = 1f / (4 * Mathf.PI * Mathf.PI);           // Blender point light in watts to URP intensity

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Vider() { reserve.Clear(); allumes.Clear(); }
    float taille = 1;
    /// taille: how big, 0 for what comes from the orc: his own size.
    public static Effet Lancer(Effet modele, float v, Vector3 p, Quaternion r, float taille = 0)
    {
        if (!reserve.TryGetValue(modele, out var pile)) reserve[modele] = pile = new();
        var e = pile.Count > 0 ? pile.Pop() : Instantiate(modele); e.modele = modele; e.taille = taille > 0 ? taille : Orc.I.Base; e.transform.localScale = Vector3.one * e.taille; e.transform.SetPositionAndRotation(p, r); e.gameObject.SetActive(true); allumes.TryGetValue(modele, out int nb); e.Eteindre(); if (e.finLumiere >= 0) { e.sombre = nb >= Options.Lumieres; if (e.compte = !e.sombre) allumes[modele] = nb + 1; } e.V = v - Time.deltaTime * 30; e.Echantillonner(); return e;   // LateUpdate of this same frame adds the step back
    }
    /// Fills the pool, and draws the whole effect once in a tiny picture: the graphics card builds its programs now, not in the middle of the first strike.
    public static void Preparer(Effet modele, int n, Camera cam)
    {
        var l = new List<Effet>(); for (int i = 0; i < n; i++) l.Add(Lancer(modele, -1, Vector3.zero, Quaternion.identity));
        var vus = new HashSet<Piste>(); for (float v = 0; v < 96; v++) { l[0].V = v; l[0].Echantillonner(); foreach (var p in l[0].pistes) if (p.rendu && p.rendu.enabled) vus.Add(p); } foreach (var p in vus) p.rendu.enabled = true; cam.Render(); foreach (var e in l) e.Ranger();      // all its layers in one picture: thirty pictures of each effect kept the card busy for five seconds after the launch
    }
    /// Hides the layers whose name holds one of these words, until the next call.
    public void Taire(params string[] mots) { foreach (var p in pistes) p.tu = p.rendu && Array.Exists(mots, m => p.rendu.name.Contains(m)); }
    void Eteindre() { if (compte) allumes[modele]--; compte = false; }
    void Ranger() { Eteindre(); gameObject.SetActive(false); reserve[modele].Push(this); }

    void Awake()
    {
        foreach (var p in pistes) if (p.lumiere) for (float v = fin; v >= 0 && v > finLumiere; v--) if (p.valeurs[0].Lire(v) * WATT > .01f) finLumiere = v + 1;
        foreach (var p in pistes)
        {
            if (p.lumiere) p.portee = p.lumiere.range; p.b = new MaterialPropertyBlock(); p.ids = new int[p.valeurs.Length];
            for (int i = 0; i < p.ids.Length; i++) { string n = p.valeurs[i].n; p.ids[i] = Shader.PropertyToID(n == "sol" ? "_SolY" : "_" + char.ToUpper(n[0]) + n[1..]); p.b.SetFloat(p.ids[i], p.valeurs[i].d[0]); }
        }
    }
    void LateUpdate()
    {
        V += Time.deltaTime * 30; Echantillonner();
        if (!enBoucle && V > fin && modele) Ranger();
    }
    public void Echantillonner()
    {
        if (compte && V > finLumiere) Eteindre(); float fondu = 1 - Mathf.InverseLerp(fondu0, fondu1, V); Vector3 imp = transform.TransformPoint(impact);
        foreach (var p in pistes)
        {
            bool vu = !p.tu && V >= p.v0 && V < p.v1; var t = p.rendu ? p.rendu.transform : p.lumiere.transform;
            if (p.pos.d.Length > 0 && vu) { var x = p.pos.Vec(V); if (p.solide) x.y -= (1 - fondu) * .8f; t.localPosition = x; if (p.rot.d.Length > 0) { t.localRotation = p.rot.Rot(V); t.localScale = p.ech.Vec(V); } }
            if (p.lumiere) { float e = p.valeurs[0].Lire(V) * WATT * fondu; p.lumiere.intensity = e * taille * taille; p.lumiere.range = p.portee * taille; p.lumiere.enabled = e > .01f && V >= 0 && !sombre; continue; }
            p.rendu.enabled = vu; if (!vu) continue;
            for (int i = 0; i < p.ids.Length; i++) if (!p.valeurs[i].Fixe) p.b.SetFloat(p.ids[i], p.valeurs[i].Lire(V));
            p.b.SetFloat(T, V); p.b.SetVector(IMP, imp); p.b.SetFloat(FONDU, fondu); if (p.lueur.d.Length > 0) p.b.SetFloat(LUEUR, p.lueur.Lire(V) * fondu); p.rendu.SetPropertyBlock(p.b);
        }
    }
}
