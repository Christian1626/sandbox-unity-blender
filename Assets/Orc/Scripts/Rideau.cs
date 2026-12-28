using UnityEngine;

/// Curtain of fire that stands on the floor. Trace: two rows of flames behind something that moves fast, and slices across them: seen from behind, the rows alone are two thin lines. Anneau: a round one, to be scaled. The mesh only says where the fire stands, Sort.shader draws it: uv = (height, birth, strength, which curtain, or 10 + side on a slice).
public class Rideau : MonoBehaviour
{
    const int N = 96, S = 8; const float PAS = .17f, HAUT = 1.05f, VIE = .85f; static readonly int DUREE = Shader.PropertyToID("_Vie");
    readonly Vector3[] v = new Vector3[S * N]; readonly Vector4[] u = new Vector4[S * N]; Mesh m; MeshRenderer r; int nb; Vector3 dernier; float fin;

    static MeshRenderer Objet(string nom, Mesh m, Material x, float vie)
    {
        var g = new GameObject(nom); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = x; r.sortingOrder = 312; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; r.enabled = false;
        var b = new MaterialPropertyBlock(); b.SetFloat(DUREE, vie); r.SetPropertyBlock(b); return r;
    }
    public static MeshRenderer Anneau(string nom, Material x)
    {
        const int K = 128; var v = new Vector3[4 * (K + 1)]; var u = new Vector4[v.Length]; var t = new int[12 * K]; for (int i = 0, k = 0; i <= K; i++) for (int s = 0; s < 2; s++)
        {
            float a = i * 2 * Mathf.PI / K, f = 1 - .05f * s; var d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)); int o = 4 * i + 2 * s; v[o] = d * f; v[o + 1] = d * (f - .035f) + Vector3.up * (1 - .3f * s); u[o] = new(0, 0, 1, s); u[o + 1] = new(1, 0, 1, s);      // the flames lean back
            if (i < K) { t[k++] = o; t[k++] = o + 1; t[k++] = o + 4; t[k++] = o + 1; t[k++] = o + 5; t[k++] = o + 4; }
        }
        var m = new Mesh { name = nom, vertices = v, triangles = t, bounds = new Bounds(Vector3.zero, Vector3.one * 4) }; m.SetUVs(0, u); return Objet(nom, m, x, 0);
    }
    public static Rideau Trace(Material x)
    {
        var t = new int[18 * (N - 1)]; for (int i = 0, k = 0; i < N - 1; i++) { void Quatre(int a, int b, int c, int d) { t[k++] = a; t[k++] = b; t[k++] = c; t[k++] = b; t[k++] = d; t[k++] = c; } int o = S * i; Quatre(o, o + 1, o + S, o + S + 1); Quatre(o + 2, o + 3, o + S + 2, o + S + 3); Quatre(o + 4, o + 5, o + 6, o + 7); }
        var m = new Mesh { name = "Sillage de feu", vertices = new Vector3[S * N], triangles = t }; m.MarkDynamic(); var r = Objet("Sillage de feu", m, x, VIE); var c = r.gameObject.AddComponent<Rideau>(); c.m = m; c.r = r; return c;
    }
    /// The last one is out by now: a surf comes back long after its flames have died.
    public void Commencer() => nb = 0;
    /// p: on the floor, behind the blade. force: 0 at both ends of the trail. e: size of the orc.
    public void Suivre(Vector3 p, Vector3 av, float force, float e)
    {
        if (nb > 0 && force > 0 && (p - dernier).sqrMagnitude < PAS * PAS * e * e || nb >= N) return; dernier = p; var c = new Vector3(av.z, 0, -av.x); float t = Time.timeSinceLevelLoad, larg = Random.Range(.42f, .72f) * e, haut = HAUT * Random.Range(.65f, 1.15f) * e, ecart = Random.Range(-.16f, .16f) * e;      // no two slices alike, or they show
        for (int s = 0; s < 2; s++) { float k = 2 * s - 1; int o = S * nb + 2 * s; v[o] = p + c * (k * .16f * e); v[o + 1] = v[o] + (c * (k * .16f) + Vector3.up * HAUT) * e; u[o] = new(0, t, force, s); u[o + 1] = new(1, t, force, s); o += 4; v[o] = p + c * (k * larg + ecart); v[o + 1] = v[o] + Vector3.up * haut; u[o] = new(0, t, force, 10 + k); u[o + 1] = new(1, t, force, 10 + k); }
        nb++; for (int i = S * nb; i < S * N; i++) { v[i] = v[S * nb - S + i % S]; u[i] = u[S * nb - S + i % S]; if (i % S > 3) u[i].z = 0; }
        m.SetVertices(v); m.SetUVs(0, u); m.bounds = new Bounds(p, Vector3.one * 40); fin = Time.time + VIE; r.enabled = true;
    }
    void LateUpdate() { if (r.enabled && Time.time > fin) r.enabled = false; }
}
