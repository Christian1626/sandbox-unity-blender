using UnityEngine;
using UnityEngine.Rendering;

/// The gate of antlers of act 1, closed, with its rampart and the pillars of its forecourt. The only place of the arena that does not repeat: the ground is endless on this side of the wall, and the wall itself never ends.
/// Prefab Resources/Porte, made by Editor/Portes.cs and put there by Arene. Without the prefab the arena is what it was before.
/// Its own space: x along the wall, z towards the arena, 0 on the face of the wall.
[DefaultExecutionOrder(110)] public class Porte : MonoBehaviour
{
    public static Porte I;
    public Transform[] remparts; public MeshRenderer[] piliers, fixes, fonds; public BoxCollider mur; public BoxCollider[] pierres;
    public const float DEVANT = 46, MODULE = 12, BORD = 9.72f, PILIER = 1.15f, LUNE = 21;            // from the start of the game to the wall; length of a stretch of rampart; where the first one begins; radius of a pillar for the husks; degrees from the moon to the gate, seen from the start
    static readonly int FONDU = Shader.PropertyToID("_Fondu01"), APPOINT = Shader.PropertyToID("_Appoint"); MaterialPropertyBlock bloc; float[] vus; float libre = 20, libreVit; Material[][] pleins, fondus; bool loin; Material pierre, pierreFondue;

    static Vector3 ou; static float? vers; static bool regarde = true;
    /// Where it stands, and the heading in degrees of somebody who walks up to it. To be called before Arene wakes up: that is when rocks, trees and pillars are sorted out. accueil: does the game open with the orc looking at it?
    /// Never called: DEVANT metres from the start, LUNE degrees to the right of the moon, orc looking at it. The moonlight baked in the walls is only exact at that angle from the moon.
    /// The wall runs on for ever on both sides: whatever is behind its line cannot be reached and stays empty.
    public static void Poser(Vector3 position, float cap, bool accueil = false) { ou = position; vers = cap; regarde = accueil; }
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Oublier() { vers = null; regarde = true; }      // the editor keeps static fields from one play to the next

    void Awake()
    {
        I = this; Arene.I.cam.farClipPlane = 90;                                                     // it was 60: from the start of the game the gate would have been cut in two
        bloc = new(); Shader.SetGlobalFloat(FONDU, 1); vus = new float[piliers.Length]; System.Array.Fill(vus, 1); casse = new bool[piliers.Length]; pleins = System.Array.ConvertAll(fixes, r => r.sharedMaterials);
        // same stone, oak, iron and bone, but able to melt away: only where it is needed, a pixel that may be dropped costs more
        var faits = new System.Collections.Generic.Dictionary<Material, Material>(); Material Fondre(Material m) { if (!faits.TryGetValue(m, out var x)) { faits[m] = x = new Material(m); x.EnableKeyword("_P_FONDU"); } return x; }
        fondus = System.Array.ConvertAll(pleins, l => System.Array.ConvertAll(l, Fondre)); pierre = piliers[0].sharedMaterial; pierreFondue = Fondre(pierre);
        // by default under the moon, which goes down behind its left tower when he walks up to it
        var L = RenderSettings.sun.transform.forward; float cap = vers ?? Mathf.Atan2(-L.x, -L.z) * Mathf.Rad2Deg + LUNE; transform.SetPositionAndRotation(vers.HasValue ? ou : Quaternion.Euler(0, cap, 0) * Vector3.forward * DEVANT, Quaternion.Euler(0, cap + 180, 0));
        Vector4 f = transform.TransformDirection(new Vector3(.26f, .62f, .74f).normalized); f.w = 1; Shader.SetGlobalVector(APPOINT, f);                                                             // same direction as APPOINT in porte.py, where its shadows are baked
    }
    /// The game opens on it.
    void Start() { if (!regarde) return; Orc.I.cap = transform.eulerAngles.y - 180; Orc.I.transform.rotation = Quaternion.Euler(0, Orc.I.cap, 0); }

    /// May a rock, a root or a tree stand there? Not on the forecourt, nor in the wall, nor behind it.
    public static bool Libre(Vector3 p) { if (!I) return true; p = I.transform.InverseTransformPoint(p); return p.z > 4.5f && !(p.z < 38 && Mathf.Abs(p.x) < 12.5f); }
    /// Keeps a husk on this side of the wall and out of the towers.
    public static Vector3 Retenir(Vector3 p)
    {
        if (!I) return p; var l = I.transform.InverseTransformPoint(p); if (l.z > 3) return p; float x = Mathf.Abs(l.x);
        if (x < 4.9f) { l.z = Mathf.Max(l.z, 1); if (l.z < 2.6f) l.x = Mathf.Clamp(l.x, -4.3f, 4.3f); } else l.z = Mathf.Max(l.z, x < 10.2f ? 3 : 2); return I.transform.TransformPoint(l);
    }
    /// A husk that would be born behind the wall comes along it instead, as far from the orc o.
    public static Vector3 Naissance(Vector3 p, Vector3 o)
    {
        if (!I) return p; var l = I.transform.InverseTransformPoint(p); if (l.z > 3.4f) return p; var c = I.transform.InverseTransformPoint(o); float loin = Vector3.Distance(p, o); l.z = 3.4f + Random.value * 4; float dz = l.z - c.z;
        l.x = c.x + (l.x < c.x ? -1 : 1) * Mathf.Sqrt(Mathf.Max(loin * loin - dz * dz, 1)); return I.transform.TransformPoint(l);
    }
    /// With the stone of the gate behind him there is no room for the camera: it climbs instead of going into it. Only that stone: trees and walls along the road melt, the camera does not move for them. vise: what it looks at; pente, lacet: its angles.
    public static void Cadrer(Vector3 vise, float pente, float lacet, ref Quaternion q, ref float dist)
    {
        if (!I) return; float place = 99; var dos = new Ray(vise, Quaternion.Euler(0, lacet, 0) * Vector3.back); foreach (var p in I.pierres) if (p.Raycast(dos, out var h, 20)) place = Mathf.Min(place, h.distance + .25f);      // the boxes stand a little in front of the stone
        I.libre = Mathf.SmoothDamp(Mathf.Min(I.libre, 20), Mathf.Min(place, 20), ref I.libreVit, place < I.libre ? .05f : .25f); place = Mathf.Max(I.libre, .3f); if (dist * Mathf.Cos(pente * Mathf.Deg2Rad) <= place) return;
        pente = Mathf.Clamp(Mathf.Acos(Mathf.Min(place / dist, 1)) * Mathf.Rad2Deg, pente, 80); q = Quaternion.Euler(pente, lacet, 0); dist = Mathf.Min(dist, place / Mathf.Cos(pente * Mathf.Deg2Rad));
    }

    // ------------------------------------------------------------------ the guardian breaks the pillars
    bool[] casse; Material pierreCoupee; static readonly int TRANCHE = Shader.PropertyToID("_Tranche"); const float SOUCHE = 1.5f, TAMBOUR = 1.65f;      // what stays up; how tall each piece is
    /// The pieces on the floor.
    public Transform Gravats { get; private set; }
    void Trancher(MeshRenderer r, float de, float a) { if (!pierreCoupee) { pierreCoupee = new Material(pierreFondue); pierreCoupee.SetFloat("_Face", 0); } r.sharedMaterial = pierreCoupee; r.shadowCastingMode = ShadowCastingMode.On; bloc.Clear(); bloc.SetFloat(FONDU, 1); bloc.SetVector(TRANCHE, new(de, a)); r.SetPropertyBlock(bloc); }
    /// Something of this radius goes through p at speed v. The pillar it meets breaks: a stump stays, the rest falls outwards in pieces. True if there was one.
    public bool Casser(Vector3 p, float rayon, Vector3 v)
    {
        bool un = false; for (int i = 0; i < piliers.Length; i++)
        {
            var r = piliers[i]; var d = p - r.transform.position; d.y = 0; if (casse[i] || d.magnitude > rayon + .95f) continue; casse[i] = un = true; var forme = r.GetComponent<MeshFilter>().sharedMesh; Trancher(r, -1, SOUCHE); var b = r.GetComponent<BoxCollider>(); b.size = new(1.95f, SOUCHE, 1.95f); b.center = Vector3.up * (SOUCHE / 2);
            if (!Gravats) { Gravats = new GameObject("Gravats").transform; Gravats.position = r.transform.position; var sol = Gravats.gameObject.AddComponent<BoxCollider>(); sol.size = new(90, 2, 90); sol.center = Vector3.down; Physics.IgnoreCollision(sol, Orc.I.GetComponent<CharacterController>()); }
            v.y = 0; v = Vector3.ClampMagnitude(v, 9) * .45f + transform.right * (Mathf.Sign(transform.InverseTransformPoint(r.transform.position).x) * 2.2f); float h = forme.bounds.max.y;
            for (float y = SOUCHE; y < h - .5f; y += TAMBOUR)
            {
                float a = y + TAMBOUR > h - .5f ? h + 1 : y + TAMBOUR, m = (y + Mathf.Min(a, h)) / 2; var g = new GameObject("Tambour"); g.transform.SetParent(Gravats); g.transform.SetPositionAndRotation(r.transform.position, r.transform.rotation); g.AddComponent<MeshFilter>().sharedMesh = forme; var q = g.AddComponent<MeshRenderer>(); q.reflectionProbeUsage = ReflectionProbeUsage.Off; q.lightProbeUsage = LightProbeUsage.Off; Trancher(q, y, a);
                var c = g.AddComponent<BoxCollider>(); c.center = Vector3.up * m; c.size = new(1.75f, Mathf.Min(a, h) - y - .1f, 1.75f); var k = g.AddComponent<Rigidbody>(); k.mass = 9000; k.interpolation = RigidbodyInterpolation.Interpolate; k.linearVelocity = v * (.7f + m * .14f); k.angularVelocity = Vector3.Cross(Vector3.up, v.normalized) * Random.Range(.8f, 1.9f) + Random.insideUnitSphere * .5f;
            }
        }
        return un;
    }
    /// All of them stand again.
    public void Relever()
    {
        if (Gravats) { Destroy(Gravats.gameObject); Gravats = null; } for (int i = 0; i < piliers.Length; i++) if (casse[i]) { casse[i] = false; vus[i] = 1; var r = piliers[i]; r.sharedMaterial = pierre; r.SetPropertyBlock(null); var b = r.GetComponent<BoxCollider>(); b.size = new(1.95f, 7, 1.95f); b.center = Vector3.up * 3.4f; }
    }
    /// One drawn broken, for the picture taken while the game loads.
    public void Couper(Camera cam) { var r = piliers[0]; var p = r.transform.position; r.transform.position = cam.transform.position + cam.transform.forward * 14 + Vector3.down * 2; Trancher(r, 1, 3); cam.Render(); r.transform.position = p; r.sharedMaterial = pierre; r.SetPropertyBlock(null); }

    void LateUpdate()
    {
        var ar = Arene.I; bool choc = ar.cam.clearFlags == CameraClearFlags.SolidColor; Vector3 o = ar.cible.position, c = ar.cam.transform.position;                     // the white flash of the slam shows nothing of the arena
        // the rampart goes along with the orc: a stretch left behind is used again at the other end
        float x = transform.InverseTransformPoint(o).x; int ici = Mathf.RoundToInt(x / MODULE), nb = remparts.Length; mur.center = new((x < 0 ? -1 : 1) * Mathf.Max(Mathf.Abs(x), 39.5f), mur.center.y, mur.center.z);
        for (int k = 0; k < nb; k++) { int n = ici - nb / 2 + k; int i = (n % nb + nb) % nb; var r = remparts[i]; r.localPosition = new(n == 0 ? 0 : Mathf.Sign(n) * (BORD + MODULE * (Mathf.Abs(n) - .5f)), 0, 0); r.gameObject.SetActive(n != 0 && !choc); var p = r.GetComponent<MeshRenderer>(); var m = Mathf.Sqrt(p.bounds.SqrDistance(c)) > 56 ? pierreFondue : pierre; if (p.sharedMaterial != m) p.sharedMaterial = fonds[i].sharedMaterial = m; }
        bool l = Vector3.Distance(transform.position, c) > 60; if (l != loin) { loin = l; for (int i = 0; i < fixes.Length; i++) fixes[i].sharedMaterials = (l ? fondus : pleins)[i]; } foreach (var r in fixes) r.enabled = !choc;
        for (int i = 0; i < piliers.Length; i++)
        {
            var r = piliers[i]; r.enabled = !choc; if (casse[i]) continue; float veut = Nature.Gene(r.transform.position, c, o) ? 0 : 1; if (vus[i] == veut) continue; vus[i] = Mathf.MoveTowards(vus[i], veut, Time.deltaTime * 3); bool plein = vus[i] >= 1;
            r.shadowCastingMode = vus[i] <= 0 ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On; r.sharedMaterial = plein ? pierre : pierreFondue; bloc.SetFloat(FONDU, vus[i]); r.SetPropertyBlock(plein ? null : bloc);
        }
    }
}
