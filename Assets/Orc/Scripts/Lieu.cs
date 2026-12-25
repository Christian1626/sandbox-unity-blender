using UnityEngine;

/// One place of act 1, as a prefab in Resources/Acte1. Its own space: origin on the floor at its centre, z towards the way out, x to the right. Acte1 puts it on the road and shows it when the orc is near.
public class Lieu : MonoBehaviour
{
    [Tooltip("Ce qui arrête les pas, dans le repère du lieu : x, z, rayon.")] public Vector3[] obstacles = new Vector3[0];
    [Tooltip("Morceaux hauts, qui fondent quand ils passent entre la caméra et l'orc.")] public MeshRenderer[] hauts = new MeshRenderer[0];
}
