using System;
using UnityEngine;
using UnityEngine.Rendering;

/// The river of wood of act 1: eight antlers, drawn thousands of times where blender/acte1_os/scripts/ramures.py has dropped them. On the prefab of the river, see Construire.Acte1Os. They bend under the feet, and give way where a spell opens the floor: Acte1_Os.shader, _O_RAMURE.
[DefaultExecutionOrder(120)] public class Acte1_Ramures : MonoBehaviour
{
    const int NIVEAUX = 4, MOTS = 12; const float TRANCHE = 2, LOIN = 62, OMBRE = 25;                       // floats of an antler in the file; metres of the bed that are shown or hidden at once; where the mist has taken all of it; where the real shadows stop
    static readonly float[] PORTEE = { 6, 13, 26 };                                                   // for an antler one metre long, twice as far if it is twice as big: the nearest level up to there, the next one, the third; beyond, the last
    [Tooltip("Huit formes, quatre niveaux de détail chacune, la plus fine d'abord.")] public Mesh[] formes; public Material matiere; public TextAsset places;
    static readonly int BRINS = Shader.PropertyToID("_Brins"), VUS = Shader.PropertyToID("_Vus"), DEBUT = Shader.PropertyToID("_Debut");
    /// What was drawn last, for the bench.
    public int Dessines { get; private set; } public long Triangles { get; private set; }
    Material m; GraphicsBuffer brins, vus; Vector3[] ou; byte[] forme; float[] taille; bool[] enfoui; int[] tranche; Bounds[] boites; uint[] liste; int[] cle, noir; readonly Plane[] plans = new Plane[6]; int groupes; int[] nb, debut; MaterialPropertyBlock[] blocs;

    void Awake()
    {
        var f = new float[places.bytes.Length / 4]; Buffer.BlockCopy(places.bytes, 0, f, 0, f.Length * 4); int n = 0; for (int i = 0; i < f.Length / MOTS; i++) { if (Gueule.Devant(transform.TransformPoint(f[i * MOTS], f[i * MOTS + 1], f[i * MOTS + 2]))) continue; Array.Copy(f, i * MOTS, f, n++ * MOTS, MOTS); }      // one fights in front of the skull
        var ordre = new int[n]; var rang = new float[n]; for (int i = 0; i < n; i++) { ordre[i] = i; rang[i] = f[i * MOTS + 2]; } Array.Sort(rang, ordre);      // along the river
        var d = new float[n * MOTS]; ou = new Vector3[n]; forme = new byte[n]; taille = new float[n]; enfoui = new bool[n]; var bornes = new System.Collections.Generic.List<int>(); var bo = new System.Collections.Generic.List<Bounds>(); float fin = float.MinValue;
        for (int i = 0; i < n; i++)
        {
            int a = ordre[i] * MOTS, b = i * MOTS; var q = transform.rotation * new Quaternion(f[a + 4], f[a + 5], f[a + 6], f[a + 7]); ou[i] = transform.TransformPoint(f[a], f[a + 1], f[a + 2]); forme[i] = (byte)f[a + 10]; taille[i] = f[a + 3]; enfoui[i] = f[a + 9] - f[a + 1] > .16f; (d[b], d[b + 1], d[b + 2], d[b + 3], d[b + 4], d[b + 5], d[b + 6], d[b + 7]) = (ou[i].x, ou[i].y, ou[i].z, f[a + 3], q.x, q.y, q.z, q.w); Array.Copy(f, a + 8, d, b + 8, 4);
            if (rang[i] > fin) { fin = rang[i] + TRANCHE; bornes.Add(i); bo.Add(new Bounds(ou[i], Vector3.zero)); } var t = bo[^1]; t.Encapsulate(new Bounds(ou[i], Vector3.one * 5)); bo[^1] = t;
        }
        bornes.Add(n); tranche = bornes.ToArray(); boites = bo.ToArray(); int k = formes.Length; groupes = k * 2; liste = new uint[2 * n]; cle = new int[n]; noir = new int[n]; nb = new int[groupes]; debut = new int[groupes]; blocs = new MaterialPropertyBlock[groupes]; for (int i = 0; i < groupes; i++) blocs[i] = new();      // to be seen, then to cast a shadow
        brins = new GraphicsBuffer(GraphicsBuffer.Target.Structured, n, MOTS * 4); brins.SetData(d); vus = new GraphicsBuffer(GraphicsBuffer.Target.Structured, 2 * n, 4); m = new Material(matiere); m.SetBuffer(BRINS, brins); m.SetBuffer(VUS, vus);
    }
    /// One antler for the launch pictures of Acte1.Preparer. It stands in its place, too far to be seen.
    public void Preparer() { vus.SetData(liste, 0, 0, 1); Graphics.RenderMeshPrimitives(new RenderParams(m) { worldBounds = new Bounds(Arene.I.cam.transform.position, Vector3.one * 2 * LOIN), shadowCastingMode = ShadowCastingMode.On, receiveShadows = true, layer = gameObject.layer }, formes[0], 0, 1); }
    /// The one in sight, for the pause.
    public static Acte1_Ramures I { get; private set; } void OnEnable() => I = this; void OnDisable() { if (I == this) I = null; }
    void OnDestroy() { brins?.Release(); vus?.Release(); if (m) Destroy(m); }
    void LateUpdate() => Dessiner();
    public void Dessiner()
    {
        var cam = Arene.I.cam; Vector3 c = cam.transform.position; GeometryUtility.CalculateFrustumPlanes(cam, plans); Array.Clear(nb, 0, groupes); int k = formes.Length; Dessines = 0; Triangles = 0;
        for (int t = 0; t < boites.Length; t++)
        {
            bool vu = boites[t].SqrDistance(c) < LOIN * LOIN && GeometryUtility.TestPlanesAABB(plans, boites[t]); for (int i = tranche[t]; i < tranche[t + 1]; i++)
            {
                cle[i] = noir[i] = -1; if (!vu) continue; float e = (ou[i] - c).sqrMagnitude; if (e > LOIN * LOIN) continue; bool la = true; for (int q = 0; q < 4 && la; q++) la = plans[q].GetDistanceToPoint(ou[i]) > -2.6f; if (!la) continue;
                int l = enfoui[i] ? 1 : 0; float vu1 = e / (taille[i] * taille[i]); while (l < 3 && vu1 > PORTEE[l] * PORTEE[l]) l++; nb[cle[i] = forme[i] * NIVEAUX + l]++; if (e < OMBRE * OMBRE && !enfoui[i]) nb[noir[i] = k + forme[i] * NIVEAUX + (e < 64 ? 2 : 3)]++;       // those under the others are coarser, and cast nothing
            }
        }
        int s = 0; for (int g = 0; g < groupes; g++) { debut[g] = s; s += nb[g]; nb[g] = 0; } if (s == 0) return;
        for (int i = 0; i < cle.Length; i++) { int g = cle[i]; if (g >= 0) liste[debut[g] + nb[g]++] = (uint)i; g = noir[i]; if (g >= 0) liste[debut[g] + nb[g]++] = (uint)i; }
        vus.SetData(liste, 0, 0, s); var p = new RenderParams(m) { worldBounds = new Bounds(c, Vector3.one * 2 * LOIN), receiveShadows = true, layer = gameObject.layer };
        for (int g = 0; g < groupes; g++) { if (nb[g] == 0) continue; blocs[g].SetInteger(DEBUT, debut[g]); p.matProps = blocs[g]; p.shadowCastingMode = g < k ? ShadowCastingMode.Off : ShadowCastingMode.ShadowsOnly; Graphics.RenderMeshPrimitives(p, formes[g % k], 0, nb[g]); if (g < k) Dessines += nb[g]; Triangles += nb[g] * (long)formes[g % k].GetIndexCount(0) / 3; }
    }
}
