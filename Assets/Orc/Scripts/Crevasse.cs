using UnityEngine;

/// Tells the floor where it is broken: see Crevasse.hlsl. Sits on the prefab of the rift; two may be open at once.
[DefaultExecutionOrder(50), RequireComponent(typeof(Effet))] public class Crevasse : MonoBehaviour
{
    public Texture2D carte, champs; public Canal tete, chaleur;
    static readonly Crevasse[] places = new Crevasse[2]; static readonly Matrix4x4[] M = new Matrix4x4[2]; static readonly Vector4[] E = new Vector4[2];
    static readonly int CARTE = Shader.PropertyToID("_FailleCarte"), CHAMPS = Shader.PropertyToID("_FailleChamps"), MAT = Shader.PropertyToID("_FailleM"), ETAT = Shader.PropertyToID("_FailleV"); Effet effet;
    void OnEnable() { effet = GetComponent<Effet>(); int i = !places[0] ? 0 : !places[1] ? 1 : places[0].effet.V > places[1].effet.V ? 0 : 1; places[i] = this; }
    void OnDisable() { for (int i = 0; i < 2; i++) if (places[i] == this) { places[i] = null; E[i] = Vector4.zero; } Shader.SetGlobalVectorArray(ETAT, E); }
    void LateUpdate()
    {
        int i = System.Array.IndexOf(places, this); if (i < 0) return; float v = effet.V, ouvert = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(effet.fondu0, effet.fondu1, v));
        M[i] = transform.worldToLocalMatrix; E[i] = new Vector4(tete.Lire(v), chaleur.Lire(v), ouvert, v >= 57 && ouvert > 0 ? 1 : 0); Shader.SetGlobalTexture(CARTE, carte); Shader.SetGlobalTexture(CHAMPS, champs); Shader.SetGlobalMatrixArray(MAT, M); Shader.SetGlobalVectorArray(ETAT, E);
    }
}
