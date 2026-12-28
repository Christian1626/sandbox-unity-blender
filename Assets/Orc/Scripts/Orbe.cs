using UnityEngine;

/// Cold ball a husk breathes between its raised claws, then throws. Cut off by the red strip or by the death of its maker, it bursts in the air.
public class Orbe : MonoBehaviour
{
    const float VITESSE = 9, PORTEE = 17; Ecorce mage; float t, charge; bool parti; Vector3 vit, depart; MeshRenderer r; Light l; MaterialPropertyBlock b; static readonly int TETE = Shader.PropertyToID("_Tete"), GRAINE = Shader.PropertyToID("_Graine"), FORCE = Shader.PropertyToID("_Force");
    public static Orbe Creer(Mesh carte, Material x)
    {
        var g = new GameObject("Orbe"); var o = g.AddComponent<Orbe>(); g.AddComponent<MeshFilter>().sharedMesh = carte; o.r = g.AddComponent<MeshRenderer>(); o.r.sharedMaterial = x; o.r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; o.r.sortingOrder = 340; o.b = new(); o.b.SetFloat(GRAINE, Random.value * 50);
        o.l = g.AddComponent<Light>(); o.l.type = LightType.Point; o.l.range = 7; o.l.color = new Color(.16f, .95f, .80f); o.l.shadows = LightShadows.None; g.SetActive(false); return o;
    }
    public bool Libre => !gameObject.activeSelf;
    public void Charger(Ecorce m) { mage = m; parti = false; t = charge = 0; gameObject.SetActive(true); }
    /// 0 to 1: how far the breath has got.
    public void Grandir(float c) => charge = c;
    public void Partir(Vector3 vers) { parti = true; t = 0; depart = transform.position; vit = (vers + Vector3.up * (1.15f * Orc.I.Base) - depart).normalized * VITESSE; }
    /// It bursts where it is.
    public void Eclater() { if (Libre) return; gameObject.SetActive(false); Effet.Lancer(Orc.I.donnees.sorts[5], 0, transform.position, Quaternion.LookRotation(parti ? vit : Vector3.forward), 1); }
    void LateUpdate()
    {
        float dt = Time.deltaTime; t += dt; var cam = Arene.I.cam.transform; float f = 1 + .12f * Mathf.Sin(Time.time * 23) + .08f * Mathf.Sin(Time.time * 37);
        if (!parti) { if (!mage.Vivant || !mage.isActiveAndEnabled) { Eclater(); return; } transform.position = mage.Foyer; }
        else
        {
            Vector3 but = Orc.I.transform.position + Vector3.up * (1.15f * Orc.I.Base), d = but - transform.position; vit = Vector3.RotateTowards(vit, d.normalized * VITESSE, 34 * Mathf.Deg2Rad * dt, 0); transform.position += vit * dt; Orc.I.sorts.Souffler(transform.position, -vit * .10f, 2, true);
            if (d.magnitude < .35f + .50f * Orc.I.Base) { var h = Vector3.ProjectOnPlane(vit, Vector3.up).normalized; Eclater(); Orc.I.Encaisser(h, null); return; } if (transform.position.y < .15f || (transform.position - depart).magnitude > PORTEE) { Eclater(); return; }
        }
        float c = parti ? 1 : charge; transform.rotation = cam.rotation; transform.localScale = Vector3.one * (.45f + 1.25f * Mathf.Sqrt(c)); b.SetFloat(TETE, c); b.SetFloat(FORCE, (.6f + .8f * c) * f); r.SetPropertyBlock(b); l.intensity = (.3f + 3.2f * c) * f;
    }
}
