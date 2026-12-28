using UnityEngine;

/// Wisps wandering around the orc, over it when it comes close, and fading out in the distance to come back ahead: they light the floor and, through the shader globals, the mist around them.
public class Follets : MonoBehaviour
{
    public Light[] lampes; public Color couleur = new(.16f, .86f, .74f); public float force = .15f; readonly Vector4[] pos = new Vector4[6]; static readonly int POS = Shader.PropertyToID("_Follets"), COUL = Shader.PropertyToID("_FolletCoul");
    /// A wisp that brushes past the camera is a glow, not a lamp that fills the picture.
    void Awake() { foreach (var r in GetComponentsInChildren<ParticleSystemRenderer>()) r.maxParticleSize = Mathf.Min(r.maxParticleSize, .06f); }
    void Update()
    {
        for (int i = 0; i < lampes.Length; i++)
        {
            float t = Time.time + i * 37.3f, a = i * Mathf.PI * 2 / lampes.Length + (i % 2 == 0 ? 1 : -1) * t * .045f + .35f * Mathf.Sin(t * .21f), r = 9.4f + 2.1f * Mathf.Sin(t * .17f + i), y = 1.25f + .45f * Mathf.Sin(t * .53f) + .18f * Mathf.Sin(t * 1.7f);
            float f = .8f + .2f * Mathf.Sin(t * 2.3f) * Mathf.Sin(t * 3.7f); Vector3 orc = Orc.I.transform.position, p = Arene.Replier(new Vector3(Mathf.Sin(a) * r, y, Mathf.Cos(a) * r), orc, 28), d = p - orc; d.y = 0; f *= 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(11.5f, 14, Mathf.Max(Mathf.Abs(d.x), Mathf.Abs(d.z)))); p.y += 2.2f * (1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(1.2f, 4.5f, d.magnitude))); p = Acte1.Rentrer(p); lampes[i].transform.position = p; lampes[i].intensity = 2.4f * f; pos[i] = new Vector4(p.x, p.y, p.z, force * f);
        }
        Shader.SetGlobalVectorArray(POS, pos); Shader.SetGlobalColor(COUL, couleur);
    }
}
