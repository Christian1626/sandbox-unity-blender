using System; using System.IO; using System.Linq; using System.Collections.Generic; using System.Diagnostics; using UnityEngine; using UnityEditor; using UnityEngine.Rendering;
/// Clone only: one place of act 1 alone in the arena, turned as it is in the act (moon 21 degrees left of the act's axis), without the gate, rocks and trees.
public static class BancOs
{
    static GameObject lieu; static float cap; static Vector3 O => lieu.transform.position; static Quaternion Q => lieu.transform.rotation; static float CapActe { get { var L = RenderSettings.sun.transform.forward; return Mathf.Atan2(-L.x, -L.z) * Mathf.Rad2Deg + 21; } }
    static void Pas(int n) { for (int i = 0; i < n; i++) EditorApplication.Step(); }
    static void Photo(string n) { var rt = Arene.I.cam.targetTexture; var a = RenderTexture.active; var tx = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); RenderTexture.active = rt; tx.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = a; File.WriteAllBytes($"{BancNature.S}/{n}.png", tx.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(tx); }
    public static string Preparer(int nb) { var s = BancNature.Preparer(nb, 0, 0, 10); return s; }
    /// yaw: heading of the place in the act.
    public static string Mettre(string nom, float yaw)
    {
        if (lieu) UnityEngine.Object.DestroyImmediate(lieu); var p = Resources.Load<GameObject>("Acte1/" + nom); lieu = UnityEngine.Object.Instantiate(p); lieu.name = nom; cap = CapActe + yaw; lieu.transform.SetPositionAndRotation(new Vector3(0, 0, 0), Quaternion.Euler(0, cap, 0)); if (Porte.I) { Vector4 f = Quaternion.Euler(0, CapActe, 0) * new Vector3(-.26f, .62f, -.74f).normalized; f.w = 1; Shader.SetGlobalVector("_Appoint", f); Porte.I.gameObject.SetActive(false); }
        Vider(); Arene.I.cam.farClipPlane = 90; return $"{nom} cap {cap:0}, {lieu.GetComponentsInChildren<MeshRenderer>().Length} objets";
    }
    static void Vider() { foreach (var r in Arene.I.decor.Skip(1)) r.gameObject.SetActive(false); foreach (var t in Arene.I.GetComponentsInChildren<Transform>()) if (t.name is "Arbre mort" or "Corbeau") t.gameObject.SetActive(false); }
    public static void Aller(float x, float z, float c) { var o = Orc.I; var cc = o.GetComponent<CharacterController>(); cc.enabled = false; o.transform.SetPositionAndRotation(O + Q * new Vector3(x, 0, z), Quaternion.Euler(0, cap + c, 0)); cc.enabled = true; o.cap = cap + c; }
    public static string Vue(string n, float x, float z, float c, float incl, float dist, int pas = 60) { Aller(x, z, c); Arene.I.inclinaison = incl; Arene.I.distance = dist; Ecorce.fige = true; Pas(pas - 1); Vider(); Pas(1); Photo(n); return n; }
    /// Free camera, in the space of the place.
    public static string Libre(string n, Vector3 de, Vector3 vers, float fov) { var c = Arene.I.cam; var (p, q, f) = (c.transform.position, c.transform.rotation, c.fieldOfView); c.transform.position = O + Q * de; c.transform.LookAt(O + Q * vers); c.fieldOfView = fov; c.Render(); Photo(n); c.transform.SetPositionAndRotation(p, q); c.fieldOfView = f; return n; }
    /// The same picture at another level of detail for everything of the place.
    public static string Detail(string n, float biais) { foreach (var r in lieu.GetComponentsInChildren<MeshRenderer>()) r.meshLodSelectionBias = biais; Arene.I.cam.Render(); Photo(n); foreach (var r in lieu.GetComponentsInChildren<MeshRenderer>()) r.meshLodSelectionBias = 0; return n; }
    /// Level that each kind of object really has now, and triangles drawn.
    public static string Cout(int tours)
    {
        var a = Arene.I; Ecorce.fige = true; var c = a.cam; var avant = c.targetTexture; var gd = new RenderTexture(3024, 1898, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var un = new Texture2D(1, 1, TextureFormat.RGB24, false); c.targetTexture = gd; var R = lieu.GetComponentsInChildren<MeshRenderer>(true);
        double T() { var t = Stopwatch.StartNew(); c.Render(); var r = RenderTexture.active; RenderTexture.active = gd; un.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); RenderTexture.active = r; return t.Elapsed.TotalMilliseconds; }
        var M = new[] { new List<double>(), new List<double>(), new List<double>() }; for (int k = 0; k < tours; k++) for (int m = 0; m < 3; m++) { foreach (var r in R) { r.forceRenderingOff = m == 0; r.shadowCastingMode = m == 1 ? ShadowCastingMode.Off : r.name.StartsWith("Sol_") ? ShadowCastingMode.Off : ShadowCastingMode.On; } T(); for (int i = 0; i < 4; i++) M[m].Add(T()); } c.targetTexture = avant; UnityEngine.Object.DestroyImmediate(gd);
        foreach (var l in M) l.Sort(); double Q_(int m, int d) => M[m][M[m].Count / d]; return $"sans {Q_(0, 2):0.00} ms, sans ombre {Q_(1, 2):0.00}, avec {Q_(2, 2):0.00} (10% : {Q_(0, 10):0.00} / {Q_(1, 10):0.00} / {Q_(2, 10):0.00})";
    }
    /// Seen from above, its obstacles as bright discs; in words: triangles by material, skull and axis.
    public static string Plan(string n, float demi, float zc)
    {
        var l = lieu.GetComponent<Lieu>(); var D = new List<GameObject>(); var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")); m.SetColor("_BaseColor", new Color(1, .1f, .1f)); foreach (var o in l.obstacles) { var g = GameObject.CreatePrimitive(PrimitiveType.Cylinder); UnityEngine.Object.DestroyImmediate(g.GetComponent<Collider>()); g.transform.SetParent(lieu.transform, false); g.transform.localPosition = new Vector3(o.x, 20, o.y); g.transform.localScale = new Vector3(2 * o.z, .02f, 2 * o.z); g.GetComponent<MeshRenderer>().sharedMaterial = m; D.Add(g); }
        var c = Arene.I.cam; var (p, q) = (c.transform.position, c.transform.rotation); c.orthographic = true; c.orthographicSize = demi; c.transform.SetPositionAndRotation(O + Q * new Vector3(0, 40, zc), Q * Quaternion.Euler(90, 0, 0)); var br = RenderSettings.fog; RenderSettings.fog = false; c.Render(); Photo(n + "_obstacles"); foreach (var g in D) UnityEngine.Object.DestroyImmediate(g); c.Render(); Photo(n); RenderSettings.fog = br; c.orthographic = false; c.transform.SetPositionAndRotation(p, q);
        var T = new SortedDictionary<string, long>(); foreach (var r in lieu.GetComponentsInChildren<MeshRenderer>()) { var me = r.GetComponent<MeshFilter>().sharedMesh; for (int i = 0; i < me.subMeshCount; i++) { var k = r.name.Split('_')[0] + ">" + r.sharedMaterials[i].name; T[k] = (T.TryGetValue(k, out var v) ? v : 0) + me.GetIndexCount(i) / 3; } }
        // nearest vertex between knee and chest to each obstacle's centre, in its radius
        var V = new List<Vector3>(); foreach (var r in lieu.GetComponentsInChildren<MeshRenderer>()) if (!r.name.StartsWith("Sol_")) { var t = r.transform; foreach (var v in r.GetComponent<MeshFilter>().sharedMesh.vertices) { var w = lieu.transform.InverseTransformPoint(t.TransformPoint(v)); if (w.y > .4f && w.y < 2.2f) V.Add(w); } }
        var vides = l.obstacles.Where(o => !V.Any(v => (v.x - o.x) * (v.x - o.x) + (v.z - o.y) * (v.z - o.y) < o.z * o.z)).Select(o => o.ToString("0.0")).ToArray(); return string.Join("\n", T.Select(k => k.Key + " " + k.Value)) + $"\nobstacles {l.obstacles.Length}, sans rien dessous : {vides.Length} {string.Join(" ", vides)}\n" + string.Join("\n", lieu.GetComponentsInChildren<MeshRenderer>().Where(r => r.name is "Crane" or "Ramure_D" or "Machoire").Select(r => { var vs = r.GetComponent<MeshFilter>().sharedMesh.vertices.Select(v => lieu.transform.InverseTransformPoint(r.transform.TransformPoint(v))).ToArray(); return $"{r.name} x {vs.Min(v => v.x):0.0} a {vs.Max(v => v.x):0.0}, y {vs.Min(v => v.y):0.0} a {vs.Max(v => v.y):0.0}, z {vs.Min(v => v.z):0.0} a {vs.Max(v => v.z):0.0}"; }));
    }
    /// The place where it really stands on the road of the act, for the views and the plan.
    public static string Placer(string nom) { var l = Acte1.TABLE.First(x => x.nom == nom); lieu = l.lieu.gameObject; cap = l.sens.eulerAngles.y; return $"{nom} {l.centre} cap {cap:0} s {l.s0:0}..{l.s1:0}"; }
    /// Seen as the game frames it, from a spot of the place.
    public static string Jeu(string n, float x, float z, float c, int pas = 40) { Acte1.I.Reveiller(); Aller(x, z, c); Arene.I.Rejoindre(); Ecorce.fige = true; Pas(pas); Photo(n); return n; }
    /// The model's detail that is drawn at 10, 25 and 45 m, and the picture with everything at full detail, to compare.
    public static string Niveaux(string n) { var c = Arene.I.cam; Photo(n + "_jeu"); foreach (var r in lieu.GetComponentsInChildren<MeshRenderer>()) r.forceMeshLod = 0; c.Render(); Photo(n + "_plein"); foreach (var r in lieu.GetComponentsInChildren<MeshRenderer>()) r.forceMeshLod = -1; c.Render(); return n; }
}
