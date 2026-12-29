using System.Collections.Generic;
using UnityEngine;

/// Pale roots that close the way out of the lake, and the seal of moonstone they hold, whose phase is how much he has grown. While it is not full his blade bounces off them; once it is he cuts them himself, in one blow, and the way stays open. They stop the feet by discs added to those of Acte1: him, the husks and the surf alike.
/// The prefab is made by Editor/Acte1_Barrage.cs; the wood is cut beforehand and falls in the shader, see Acte1_Coupe.hlsl.
public class Racines : MonoBehaviour
{
    public static Racines I; public bool Ferme { get; private set; } public MeshRenderer bois, coupe, sceau; public Light lueur; Vector3 centre, sens, cote; float large, phase, plein, refus, tCoupe = -1; MaterialPropertyBlock bloc; float vu = 1; Material entier, fondu;
    const float RAYON = .9f, HAUT = 2.25f, FIN = 3.2f; static readonly int COUPE = Shader.PropertyToID("_CoupeT"), PHASE = Shader.PropertyToID("_Phase"), SCEAU = Shader.PropertyToID("_Sceau"), PLEIN = Shader.PropertyToID("_SceauPlein"), FONDU = Shader.PropertyToID("_Fondu01");
    void Awake()
    {
        I = this; bloc = new(); entier = bois.sharedMaterial; fondu = Acte1.I.Fondre(entier); Poser(0); Montrer(false, false);
    }
    /// Across the way out of this place: under the first arch of the gorge after the lake, at the head of the dry bed after the ossuary.
    void Poser(int lieu)
    {
        var a = Acte1.I; centre = a.Point(Acte1.TABLE[lieu + 1].s0 + 6.2f, out sens); cote = Vector3.Cross(Vector3.up, sens); large = a.Bord(centre) + 1.2f; transform.SetPositionAndRotation(centre, Quaternion.LookRotation(sens));
    }
    void OnDestroy() { if (I == this) I = null; }
    void Montrer(bool entier, bool tranche) { bois.gameObject.SetActive(entier); coupe.enabled = tranche; sceau.enabled = entier || tranche; lueur.enabled = entier || tranche; }
    /// Does the closed wall stand between the two?
    public static bool Separe(Vector3 a, Vector3 b) => I && I.Ferme && Vector3.Dot(a - I.centre, I.sens) > 0 != Vector3.Dot(b - I.centre, I.sens) > 0;
    public void Fermer(int lieu)
    {
        Oter(); Poser(lieu); Ferme = true; phase = plein = refus = 0; var l = new List<Vector3>(); for (float x = -large; x <= large; x += RAYON) { var p = centre + cote * x; l.Add(new(p.x, p.z, RAYON)); } Acte1.I.Barrer(this, l.ToArray()); Montrer(true, false); Eclairer();
    }
    /// As if they had never been there.
    public void Oter() { tCoupe = -1; Montrer(false, false); Ouvrir(); }
    void Ouvrir() { if (Ferme) { Ferme = false; Acte1.I.Barrer(this, null); } }
    /// Would a blow of his reach them from where he stands?
    public static bool Atteint(Orc o)
    {
        if (!Partie.En || !I || !I.Ferme) return false; var x = I.centre - o.transform.position; float d = Vector3.Dot(x, I.sens); return Mathf.Abs(d) < RAYON + 2.4f * o.Taille && Mathf.Abs(Vector3.Dot(x, I.cote)) < I.large + 1 && Vector3.Dot(o.transform.forward, I.sens) * Mathf.Sign(d) > .4f;
    }
    /// The blade is on them. True: they are cut.
    public bool Frapper(Orc o)
    {
        Vector3 av = o.transform.forward, p = o.transform.position + av * (1.6f * o.Taille) + Vector3.up * (.55f * o.Taille); if (!Partie.I.Pleine) { refus = 1; o.sons.Serrer(false); Effet.Lancer(o.donnees.demesure[5], 3, p, Quaternion.LookRotation(-av)); Arene.I.Percuter(p, .02f); Arene.I.Secouer(9, 16); return false; }
        o.sons.Effort(); o.sons.FrapperSol(); Arene.I.Ralentir(.28f, .34f); Arene.I.Secouer(56, 74); Arene.I.Percuter(p, .05f); Effet.Lancer(o.donnees.demesure[5], 0, p, Quaternion.LookRotation(av)); Ouvrir(); tCoupe = 0; phase = plein = 1; Montrer(false, true); return true;
    }
    void LateUpdate()
    {
        if (!Ferme && tCoupe < 0) return; float dt = Time.deltaTime; refus = Mathf.MoveTowards(refus, 0, dt * 2.2f);
        if (tCoupe >= 0) { tCoupe += dt; if (tCoupe > FIN) { Oter(); return; } } else { phase = Mathf.MoveTowards(phase, Partie.I.Barre, dt * .35f); plein = Mathf.MoveTowards(plein, Partie.I.Pleine ? 1 : 0, dt * .8f); } Eclairer();
    }
    /// When the camera goes round him it may pass behind them: they melt away. Not by their box, as the rest of the scenery: he stands in it as soon as he comes near.
    public void Voir(Vector3 oeil)
    {
        if (!Ferme) return; vu = Mathf.MoveTowards(vu, Separe(oeil, Orc.I.transform.position) ? 0 : 1, Time.unscaledDeltaTime * 4); bois.sharedMaterial = vu < 1 ? fondu : entier; bois.enabled = vu > 0; sceau.enabled = vu > .5f; bloc.SetFloat(FONDU, vu); bois.SetPropertyBlock(vu < 1 ? bloc : null);
    }
    /// The seal lights what holds it: a thread of light at first, then more with its phase; a blow it refuses makes it start.
    void Eclairer()
    {
        float reste = tCoupe < 0 ? 1 : Mathf.Exp(-tCoupe * 1.6f) * (1 + .8f * Mathf.Exp(-tCoupe * 9)), f = (.12f + .88f * phase + .5f * plein + 1.1f * refus * refus) * reste; bloc.SetFloat(COUPE, Mathf.Max(0, tCoupe)); bloc.SetFloat(PHASE, Mathf.Lerp(.035f, 1, phase)); coupe.SetPropertyBlock(bloc); sceau.SetPropertyBlock(bloc);
        Vector4 v = centre + Vector3.up * HAUT - sens * .75f; v.w = f * 1.1f; Shader.SetGlobalVector(SCEAU, v); Shader.SetGlobalFloat(PLEIN, Mathf.Max(plein * reste, refus * refus)); lueur.intensity = f * 1.8f;
    }
}
