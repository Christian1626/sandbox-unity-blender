using UnityEngine;

/// The broken ring of moonstone that floats behind the head of the strong one of a place: how he is known from afar. It follows his chest, a little late; when he dies its pieces fall one after the other. Only one, for there is one strong one at a time. Shader: Orc/Sceau, _S_ANNEAU.
public class Anneau : MonoBehaviour
{
    static Anneau I; public MeshRenderer r; Ecorce porteur; float mort = -1; Vector3 ici; MaterialPropertyBlock bloc; static readonly int COUPE = Shader.PropertyToID("_CoupeT"), SOL = Shader.PropertyToID("_SolPied");
    void Awake() { I = this; bloc = new(); r.enabled = false; r.localBounds = new Bounds(Vector3.zero, new(4, 5, 4)); }
    void OnDestroy() { if (I == this) I = null; }
    public static void Ceindre(Ecorce e) { if (!I) return; I.porteur = e; I.mort = -1; I.ici = I.Place; I.transform.localScale = Vector3.one * e.Ech; I.Poser(); }
    Vector3 Place => porteur.Buste + porteur.transform.rotation * new Vector3(0, .36f, -.34f) * porteur.Ech;
    void Poser() { transform.SetPositionAndRotation(ici, porteur.transform.rotation); bloc.SetFloat(COUPE, mort); r.SetPropertyBlock(bloc); }
    void LateUpdate()
    {
        r.enabled = porteur && Partie.En && (mort < 0 ? porteur.Elite : mort < 2.6f); if (!r.enabled) return;
        if (porteur.Vivant && mort < 0) { ici = Vector3.Lerp(Place, ici, Mathf.Exp(-9 * Time.deltaTime)); if ((ici - Place).sqrMagnitude > 1) ici = Place; Poser(); return; }
        if (mort < 0) { mort = 0; bloc.SetFloat(SOL, (porteur.transform.position.y + .04f - ici.y) / transform.lossyScale.y); } mort += Time.deltaTime; bloc.SetFloat(COUPE, mort); r.SetPropertyBlock(bloc);
    }
}
