using UnityEngine;

/// Tells the floor where it is broken: see Crevasse.hlsl. Sits on the prefab of the rift and on those of the gash cut by the giant steel; two may be open at once.
[DefaultExecutionOrder(50), RequireComponent(typeof(Effet))] public class Crevasse : MonoBehaviour
{
    public Texture2D carte, champs; public Canal tete, chaleur; public bool entaille; public float debut = 57;
    /// Set by the spell: how far it may open for now, in metres, and a part of its depth.
    [System.NonSerialized] public float avance = 1e9f, profond = 1;
    static readonly Crevasse[] places = new Crevasse[2]; static readonly Matrix4x4[] M = new Matrix4x4[2]; static readonly Vector4[] E = new Vector4[2];
    static readonly int CARTE = Shader.PropertyToID("_FailleCarte"), CHAMPS = Shader.PropertyToID("_FailleChamps"), CARTE2 = Shader.PropertyToID("_EntailleCarte"), CHAMPS2 = Shader.PropertyToID("_EntailleChamps"), MAT = Shader.PropertyToID("_FailleM"), ETAT = Shader.PropertyToID("_FailleV"); Effet effet;
    void OnEnable() { effet = GetComponent<Effet>(); int i = !places[0] ? 0 : !places[1] ? 1 : places[0].effet.V > places[1].effet.V ? 0 : 1; places[i] = this; }
    void OnDisable() { for (int i = 0; i < 2; i++) if (places[i] == this) { places[i] = null; E[i] = Vector4.zero; } Shader.SetGlobalVectorArray(ETAT, E); }
    void LateUpdate()
    {
        int i = System.Array.IndexOf(places, this); if (i < 0) return; float v = effet.V, ouvert = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(effet.fondu0, effet.fondu1, v));
        M[i] = transform.worldToLocalMatrix; E[i] = new Vector4(Mathf.Min(tete.Lire(v), avance), chaleur.Lire(v), ouvert * profond, v >= debut && ouvert > 0 ? entaille ? 2 : 1 : 0); Shader.SetGlobalTexture(entaille ? CARTE2 : CARTE, carte); Shader.SetGlobalTexture(entaille ? CHAMPS2 : CHAMPS, champs); Shader.SetGlobalMatrixArray(MAT, M); Shader.SetGlobalVectorArray(ETAT, E);
    }
}
