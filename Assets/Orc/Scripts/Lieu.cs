using UnityEngine;

/// One place of act 1, as a prefab in Resources/Acte1. Its own space: origin on the floor at its centre, z towards the way out, x to the right. Acte1 puts it on the road and shows it when the orc is near.
public class Lieu : MonoBehaviour
{
    [Tooltip("Ce qui arrête les pas, dans le repère du lieu : x, z, rayon.")] public Vector3[] obstacles = new Vector3[0];
    [Tooltip("Morceaux hauts, qui fondent quand ils passent entre la caméra et l'orc.")] public MeshRenderer[] hauts = new MeshRenderer[0];
    [Tooltip("Bords du vide, dans le repère du lieu (x, z) : celui de gauche, puis celui de droite, autant de points chacun.")] public Vector2[] vide = new Vector2[0];
    [Tooltip("Le sol de tout l'acte, troué au-dessus du vide ; il remplace celui qui suit l'orc.")] public Mesh sol;
}
