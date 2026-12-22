using UnityEngine;

/// Wisps wandering at the edge of the arena: they light the floor and, through the shader globals, the mist around them.
public class Follets : MonoBehaviour
{
    public Light[] lampes; public Color couleur = new(.16f, .86f, .74f); public float force = .15f; readonly Vector4[] pos = new Vector4[6]; static readonly int POS = Shader.PropertyToID("_Follets"), COUL = Shader.PropertyToID("_FolletCoul");
    void Update()
    {
        for (int i = 0; i < lampes.Length; i++)
        {
            float t = Time.time + i * 37.3f, a = i * Mathf.PI * 2 / lampes.Length + (i % 2 == 0 ? 1 : -1) * t * .045f + .35f * Mathf.Sin(t * .21f), r = 9.4f + 2.1f * Mathf.Sin(t * .17f + i), y = 1.25f + .45f * Mathf.Sin(t * .53f) + .18f * Mathf.Sin(t * 1.7f);
            float f = .8f + .2f * Mathf.Sin(t * 2.3f) * Mathf.Sin(t * 3.7f); var p = new Vector3(Mathf.Sin(a) * r, y, Mathf.Cos(a) * r); lampes[i].transform.position = p; lampes[i].intensity = 2.4f * f; pos[i] = new Vector4(p.x, p.y, p.z, force * f);
        }
        Shader.SetGlobalVectorArray(POS, pos); Shader.SetGlobalColor(COUL, couleur);
    }
}
