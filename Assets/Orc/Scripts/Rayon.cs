using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// Great beam of the Veuve. A seal is drawn before her palms, tears stones out of the floor and builds a moon with them, a real globe, which throws a hollow beam of moonlight that she can sweep slowly. It shatters the husks it meets and ploughs the floor; then the moon falls back as stones and the floor closes.
/// Times are those of her clip: see rayon in anim.py.
[DefaultExecutionOrder(80)] public class Rayon : MonoBehaviour
{
    public MeshRenderer globe, disque, faisceau; public Material labour; public Light lampe, eclat; public ParticleSystem etincelles, echardes, pierres, feuilles, poudre, halo; public Mesh[] roches; public Material roche; public AudioSource son;                                  // one clip for the whole spell, cut to TIR and FIN
    public const float TIR = .62f, FIN = 2.80f, LONG = 18; const float LARGE = .60f, LUNE = .78f, RECHARGE = 5, REFERME = 3.8f, CORPS = .55f;                 // seconds: fires, lets go; metres: reach, radius of the beam, of the moon; seconds: cooldown, the floor closes; half width of a husk
    Veuve elle; float t = 99, libre, tete, puissance; Vector3 A, D; bool tire; int suivant; float dHalo;
    public bool Pret => t > FIN && Time.time >= libre; public const float TOTAL = FIN + RECHARGE; public float Attente => Mathf.Max(0, libre - Time.time); public bool Tire => t is > .15f and < FIN;
    static readonly int DEPART = Shader.PropertyToID("_Depart"), AXE = Shader.PropertyToID("_Axe"), ETAT = Shader.PropertyToID("_Etat"), FORME = Shader.PropertyToID("_Forme"), TEMPS = Shader.PropertyToID("_Temps"), RA = Shader.PropertyToID("_RayonA"), RB = Shader.PropertyToID("_RayonB"), SV = Shader.PropertyToID("_SillonV"), ST = Shader.PropertyToID("_SillonT"), SA = Shader.PropertyToID("_SillonA"), SB = Shader.PropertyToID("_SillonB"), HAUT = Shader.PropertyToID("_SillonHaut"), CHAMP = Shader.PropertyToID("_SillonChamp"), PALME = Shader.PropertyToID("_Palme"), SOL = Shader.PropertyToID("_SolY");
    MaterialPropertyBlock bd, bf, bg; static float Pas(float a, float b, float x) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, x));

    public void Preparer(Veuve v, Camera cam)
    {
        elle = v; bd = new(); bf = new(); bg = new(); transform.SetParent(null); transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); haut = new RenderTexture(2048, 2048, 0, RenderTextureFormat.RHalf) { useMipMap = true, autoGenerateMips = false, filterMode = FilterMode.Trilinear, wrapMode = TextureWrapMode.Clamp, name = "Sillon haut" }; champ = new RenderTexture(1024, 1024, 0, RenderTextureFormat.RGHalf) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, name = "Sillon champ" };
        for (int i = 0; i < blocs.Length; i++) { var g = new GameObject("Bloc"); g.transform.SetParent(transform); g.AddComponent<MeshFilter>().sharedMesh = roches[i % roches.Length]; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = roche; g.SetActive(false); blocs[i] = new Bloc { t = g.transform }; }
        Lancer(); for (t = .4f; t < 1.3f; t += .3f) { Avancer(.05f); foreach (var p in new[] { etincelles, echardes, pierres, feuilles, poudre, halo }) p.Emit(2); cam.Render(); } t = 99; libre = 0; Eteindre();
    }
    void OnDestroy() { if (haut) haut.Release(); if (champ) champ.Release(); Shader.SetGlobalVector(RA, Vector4.zero); Shader.SetGlobalVector(SV, Vector4.zero); }
    public void Lancer() { gameObject.SetActive(true); t = 0; tete = 0; tire = false; dHalo = 0; suivant = 0; libre = Time.time + FIN + RECHARGE; Labourer(); son.Play(); }
    void Eteindre() { foreach (var b in blocs) { b.ne = -1; b.vole = false; b.t.gameObject.SetActive(false); } Shader.SetGlobalVector(RA, Vector4.zero); Shader.SetGlobalVector(SV, Vector4.zero); foreach (var p in new[] { etincelles, echardes, pierres, feuilles, poudre, halo }) p.Clear(); gameObject.SetActive(false); }

    void LateUpdate() { if (Time.deltaTime > 0) Avancer(Time.deltaTime); }
    void Avancer(float dt)
    {
        t += dt; if (t > FIN + REFERME + 1.2f) { Eteindre(); return; }
        // the moon follows her hands; the beam dips until it grazes the floor
        var f = elle.transform.forward; if (t < FIN) { var m = (elle.MainG.position + elle.MainD.position) / 2; A = m + f * (LUNE + Mathf.Lerp(.20f, .30f, Pas(.45f, .64f, t)) - .10f * Mathf.Exp(-Mathf.Max(t - TIR, 0) * 9) * Pas(TIR - .03f, TIR, t)); A.y = Mathf.Lerp(A.y, elle.transform.position.y + 1.30f, .6f); D = (elle.transform.position + f * 17.4f - A).normalized; }
        float fait = Pas(.10f, .52f, t), plein = Pas(.34f, .62f, t), casse = Mathf.InverseLerp(FIN, FIN + .62f, t); if (t >= TIR && !tire && t < FIN) Partir(); puissance = Pas(TIR - .02f, TIR + .05f, t) * (1 - Pas(FIN, FIN + .16f, t)) * (1 + .55f * Mathf.Exp(-Mathf.Max(t - TIR, 0) * 7));
        globe.enabled = t < FIN + 3.4f; if (globe.enabled) { globe.transform.position = A; bg.SetVector(DEPART, new Vector4(A.x, A.y, A.z, LUNE)); bg.SetVector(AXE, D); bg.SetVector(ETAT, new Vector4(puissance, 0)); bg.SetFloat(TEMPS, t); bg.SetFloat(SOL, elle.transform.position.y); globe.SetPropertyBlock(bg); }
        disque.enabled = t < FIN + .7f; if (disque.enabled)
        {
            disque.transform.SetPositionAndRotation(A, Quaternion.LookRotation(D)); disque.transform.localScale = Vector3.one * (LUNE * 3.7f); var p = A - D * (LUNE + .10f);
            bd.SetVector(FORME, new Vector4(fait, plein, casse, puissance)); bd.SetFloat(TEMPS, t); bd.SetVector(DEPART, new Vector4(A.x, A.y, A.z, LUNE)); bd.SetVector(AXE, D); bd.SetVector(PALME, new Vector4(p.x, p.y, p.z, .62f)); disque.SetPropertyBlock(bd); disque.sortingOrder = Vector3.Dot(Arene.I.cam.transform.forward, D) > 0 ? 3 : 1;
        }
        // the front runs out in a quarter of a second; at the end the beam leaves her and flies off
        if (tire && t < FIN) tete = Mathf.Min(tete + 62 * dt, LONG); float queue = Mathf.Max(t - FIN, 0) * 46; faisceau.enabled = tire && queue < tete; if (faisceau.enabled)
        {
            float r = LARGE * Mathf.Lerp(.25f, 1, Pas(TIR, TIR + .10f, t)) * (1 - .75f * Pas(FIN, FIN + .30f, t)) * (1 + .22f * Mathf.Exp(-(t - TIR) * 6)); faisceau.transform.SetPositionAndRotation(A + D * (tete * .5f), Quaternion.LookRotation(D)); faisceau.transform.localScale = new Vector3(5.4f, 5.4f, tete + .6f);
            bf.SetVector(DEPART, A); bf.SetVector(AXE, D); bf.SetVector(ETAT, new Vector4(queue, tete, r, Mathf.Clamp01((t - TIR) / .04f + .3f) * (1 - Pas(FIN + .10f, FIN + .34f, t)))); bf.SetFloat(TEMPS, t); faisceau.SetPropertyBlock(bf);
        }
        Vector3 a = A + D * queue, b = A + D * Mathf.Max(tete, .1f); float bat = 1 + .10f * Mathf.Sin(t * 37) + .07f * Mathf.Sin(t * 61); Shader.SetGlobalVector(RA, new Vector4(a.x, a.y, a.z, faisceau.enabled ? puissance * bat : 0)); Shader.SetGlobalVector(RB, b);
        lampe.enabled = t < FIN + .5f; lampe.transform.position = A - D * (LUNE + .25f); lampe.intensity = (1.1f * fait * plein + 2.6f * puissance * bat) * (1 - casse); eclat.intensity = Mathf.MoveTowards(eclat.intensity, 0, dt * 16); eclat.enabled = eclat.intensity > .01f;
        if (tire && t < FIN) { Frapper(); Labourer(); }
        float ouvert = tire ? 1 - Pas(FIN + REFERME, FIN + REFERME + 1.1f, t) : 0; Shader.SetGlobalVector(SV, new Vector4(coin.x, coin.y, 1 / COTE, ouvert)); Shader.SetGlobalVector(ST, new Vector4(t, tire ? Pas(TIR, TIR + .22f, t) * (1 - Pas(FIN + .2f, FIN + 2, t)) : 0)); foreach (var x in blocs) x.Bouger(t, dt, ouvert); Semer(dt, casse);
    }
    void Partir()
    {
        tire = true; Arene.I.Secouer(56, 71); Arene.I.Percuter(A, .030f); for (int i = 0; i < 90; i++) { var d = Random.insideUnitCircle.normalized; var r = Quaternion.LookRotation(D) * new Vector3(d.x, d.y, 0); Jeter(etincelles, A + D * .35f + r * LUNE * Random.Range(.7f, 1.05f), r * Random.Range(1.5f, 7) - D * Random.Range(0, 2.5f), Random.Range(.25f, .8f), Random.Range(.010f, .026f), Brin); }
        Jeter(halo, A, Vector3.zero, .14f, 2.0f, new Color(.62f, .60f, 1, .28f)); for (int i = 0; i < 45; i++) Envoler(Random.Range(-1.2f, 5));
    }

    /// A dead leaf of the floor, z metres ahead: sucked in towards the beam, then carried along it.
    void Envoler(float z)
    {
        Vector3 av = Vector3.ProjectOnPlane(D, Vector3.up).normalized, co = Vector3.Cross(Vector3.up, av); float s = Random.value < .5f ? -1 : 1; var p = A + av * z + co * (s * Random.Range(.7f, 2.3f)); p.y = elle.transform.position.y + .06f;
        Jeter(feuilles, p, av * Random.Range(1.5f, 7) - co * (s * Random.Range(-1.2f, 2.2f)) + Vector3.up * Random.Range(1.6f, 5), Random.Range(1.3f, 2.6f), Random.Range(.09f, .16f), Color.white);
    }

    // ------------------------------------------------------------------ what it meets
    /// One husk every three frames at most: a body is cut in three steps, see Ecorce.Eclater.
    void Frapper()
    {
        if (Time.frameCount < suivant) return; Ecorce qui = null; float pres = tete; foreach (var m in Ecorce.Tous) { if (!m.Debout) continue; var w = m.Buste - A; float z = Vector3.Dot(w, D); if (z < -.6f || z > pres) continue; w -= D * z; w.y *= .35f; if (w.magnitude < LARGE * (1 + .045f * z) + CORPS) { pres = z; qui = m; } }
        if (!qui) return; suivant = Time.frameCount + 3; var p = A + D * pres; p.y = Mathf.Lerp(p.y, qui.Buste.y, .7f); qui.Eclater(p, D); Arene.I.Secouer(26, 33); Arene.I.Percuter(p, .012f); eclat.transform.position = p - D * .5f; eclat.intensity = 4.5f; Orc.I.sons.Toucher();
        Jeter(halo, p, Vector3.zero, .14f, 1.8f, new Color(.62f, .60f, 1, .45f)); Jeter(halo, p, D * 2, .26f, .9f, new Color(.80f, .79f, 1, .4f));
        for (int i = 0; i < 48; i++) Jeter(etincelles, p + Random.insideUnitSphere * .4f, (Random.onUnitSphere * .8f + D * .7f + Vector3.up * .25f) * Random.Range(2, 10), Random.Range(.25f, .9f), Random.Range(.012f, .032f), Brin);
        for (int i = 0; i < 46; i++) Jeter(echardes, p + new Vector3(Random.Range(-.35f, .35f), Random.Range(-.9f, .8f), Random.Range(-.35f, .35f)), (Random.onUnitSphere * .75f + D * .8f + Vector3.up * .45f) * Random.Range(2, 9), Random.Range(.7f, 1.6f), Random.Range(.35f, 1.15f), Color.white);
    }
    static Color Brin => new Color(.70f, .69f, 1) * Mathf.Lerp(.18f, 1.1f, Mathf.Pow(Random.value, 1.6f));                  // few bright ones, many faint ones
    public static void Jeter(ParticleSystem s, Vector3 p, Vector3 v, float vie, float taille, Color c) { var e = new ParticleSystem.EmitParams { position = p, velocity = v, startLifetime = vie, startColor = c }; if (s.main.startSize3D) e.startSize3D = new Vector3(.015f, .012f, .085f) * taille; else e.startSize = taille; s.Emit(e, 1); }

    // ------------------------------------------------------------------ the floor
    const float COTE = 40; RenderTexture haut, champ; Vector2 coin; CommandBuffer ordre; readonly Bloc[] blocs = new Bloc[64]; int prochain; float dette;
    /// Every frame of the beam digs a little more, along the shadow of the beam on the floor.
    void Labourer()
    {
        ordre ??= new CommandBuffer { name = "Sillon" }; ordre.Clear(); if (tete == 0) { var o = elle.transform.position + elle.transform.forward * 8; coin = new Vector2(o.x, o.z) - Vector2.one * COTE / 2; ordre.SetRenderTarget(champ); ordre.ClearRenderTarget(false, true, new Color(-9, 0, 0, 0)); ordre.SetRenderTarget(haut); ordre.ClearRenderTarget(false, true, Color.clear); }
        else
        {
            Vector3 a = A + D * .55f, b = A + D * tete; ordre.SetGlobalVector(SV, new Vector4(coin.x, coin.y, 1 / COTE, 1)); ordre.SetGlobalVector(SA, new Vector4(a.x, a.z, 2.4f)); ordre.SetGlobalVector(SB, new Vector4(b.x, b.z, 0, t)); ordre.SetGlobalTexture(CHAMP, champ); ordre.SetRenderTarget(champ); ordre.DrawProcedural(Matrix4x4.identity, labour, 0, MeshTopology.Triangles, 6); ordre.SetRenderTarget(haut); ordre.DrawProcedural(Matrix4x4.identity, labour, 1, MeshTopology.Triangles, 6); Soulever();
        }
        ordre.GenerateMips(haut); Graphics.ExecuteCommandBuffer(ordre); Shader.SetGlobalTexture(HAUT, haut); Shader.SetGlobalTexture(CHAMP, champ);
    }
    class Bloc
    {
        public Transform t; public float ne = -1; public bool vole; public Vector3 p, v; public Quaternion q; public float e;
        public void Bouger(float T, float dt, float ouvert)
        {
            if (ne < 0) return; if (vole)                                                            // thrown by the beam, bounces, comes to rest
            {
                v.y -= 13 * dt; p += v * dt; q = Quaternion.AngleAxis(v.magnitude * 90 * dt, Vector3.Cross(Vector3.up, v)) * q; if (p.y < .05f && v.y < 0 && !Acte1.Vide(p)) { v = new Vector3(v.x * .4f, -v.y * .28f, v.z * .4f); if (v.y < .7f) { vole = false; ne = T - 1; } }
                t.SetPositionAndRotation(p, q); return;
            }
            float x = Mathf.Clamp01((T - ne) / .34f), monte = 1 + 2.4f * Mathf.Pow(x - 1, 3) + 1.4f * Mathf.Pow(x - 1, 2), tr = Mathf.Exp(-(T - ne) * 3) * 5; if (ouvert <= 0) { t.gameObject.SetActive(false); ne = -1; return; }      // springs out of the floor a little too far, settles
            t.SetPositionAndRotation(p + Vector3.up * ((monte - 1) * .62f * e - (1 - ouvert) * .8f), q * Quaternion.Euler(tr * Mathf.Sin(T * 41 + p.x), 0, tr * Mathf.Sin(T * 37 + p.z))); t.localScale = Vector3.one * e;
        }
    }
    /// Slabs torn up along both edges, facing away from the furrow. Those the beam passes over later are thrown away.
    void Soulever()
    {
        Vector3 av = Vector3.ProjectOnPlane(D, Vector3.up).normalized, co = Vector3.Cross(Vector3.up, av), o = A; o.y = elle.transform.position.y; float Large(float z) => Mathf.Lerp(.02f, .66f, Pas(.2f, 5.5f, z - .55f)) + .025f * Mathf.Max(z - 5, 0); float Cote(Vector3 p, out float z) { var w = p - o; z = Vector3.Dot(w, av); return Vector3.Dot(w, co); }
        foreach (var b in blocs) if (b.ne >= 0 && !b.vole && t - b.ne > .15f && Mathf.Abs(Cote(b.p, out var z)) < Large(z) * .55f && z > .5f && z < tete) { b.vole = true; b.v = (Random.insideUnitSphere * .8f + av * .5f + Vector3.up * 1.1f) * Random.Range(2.5f, 6.5f); }
        for (int k = 0; k < 14; k++)
        {
            float z = Random.Range(1.6f, tete), s = Random.value < .5f ? -1 : 1, e = Mathf.Lerp(.28f, 1.35f, Mathf.Pow(Random.value, 1.7f)) * Mathf.Lerp(.5f, 1, Pas(1.5f, 7, z)); if (z > tete || tete < 2) continue; var p = o + av * z + co * (s * (Large(z) * 1.02f + e * .22f + Random.Range(0, .45f))); var x = blocs[prochain]; if (x.ne >= 0) return; bool libre = true; foreach (var b in blocs) if (b.ne >= 0 && (b.p - p).sqrMagnitude < (b.e + e) * (b.e + e) * .10f) { libre = false; break; }
            if (!libre) continue; x.p = p + Vector3.up * (.10f * e); x.e = e; x.ne = t; x.q = Quaternion.AngleAxis(-s * Random.Range(6, 72), av) * Quaternion.Euler(Random.Range(-16, 16), Random.Range(0, 360), 0); x.t.gameObject.SetActive(true); prochain = (prochain + 1) % blocs.Length;
        }
    }

    // ------------------------------------------------------------------ grains
    void Semer(float dt, float casse)
    {
        var q = Quaternion.LookRotation(D); if (tire && t < FIN && t > dHalo) { dHalo = t + .07f; Jeter(halo, A + D * (tete - 1.5f), Vector3.zero, .22f, Random.Range(2.2f, 3.6f), new Color(.60f, .59f, 1, .40f)); }
        float bas = elle.transform.position.y; Vector3 Autour(float a, float b) { float x = Random.value * 6.283f, l = Random.Range(a, b); return new Vector3(A.x + l * Mathf.Cos(x), bas + .06f, A.z + l * Mathf.Sin(x)); }
        if (t < TIR)                                             // light and gravel come to the globe from all around, dust rises where the plates are torn out
            for (dette += dt * 330 * Pas(.02f, .3f, t); dette >= 1; dette--)
            {
                int quoi = Random.Range(0, 100); if (quoi < 68) { var c = Random.onUnitSphere; float vie = Random.Range(.22f, .42f); var p = A + c * Random.Range(1.3f, 2.3f); if (p.y > bas + .1f) Jeter(etincelles, p, (A + c * LUNE - p) / vie + Vector3.Cross(D, c) * 1.6f, vie, Random.Range(.012f, .030f), Brin); }
                else if (quoi < 84) { var p = Autour(.8f, 2.4f); float vie = Random.Range(.30f, .50f); Jeter(pierres, p, (A - p) / vie * .8f + Vector3.up * 2.5f, vie, Random.Range(.03f, .10f), Color.white); }
                else { var p = Autour(.8f, 2.4f); Jeter(poudre, p, (p - A) * .25f + Vector3.up * Random.Range(.6f, 1.6f), Random.Range(.7f, 1.4f), Random.Range(.30f, .70f), new Color(.45f, .47f, .57f, Random.Range(.10f, .22f))); }
            }
        else if (t < FIN) for (dette += dt * 1000; dette >= 1; dette--)
        {
            float z = Random.value < .22f ? tete - Random.Range(.4f, 2f) : Random.Range(0, tete); var c = Random.insideUnitCircle.normalized; var r = q * (Vector3)c; var p = A + D * z; float sol = elle.transform.position.y; int quoi = Random.Range(0, 100);
            if (quoi < 52)                                       // dust along the three ribbons that coil around the beam, see Rayon.shader
            {
                float a = t * 7 + Random.Range(0, 3) * 2.094f - z * .62f + Random.Range(-.12f, .12f), l = LARGE * (Mathf.Lerp(.66f, 1, Pas(0, 1.8f, z)) + .045f * z) * Random.Range(1.20f, 1.42f), x = Mathf.Cos(a), y = Mathf.Sin(a);
                Jeter(etincelles, p + q * new Vector3(x, y) * l, D * 9 + q * new Vector3(-y, x) * (1.4f * l), Random.Range(.25f, .55f), Random.Range(.024f, .056f), Brin * 1.7f);
            }
            else if (quoi < 66) Jeter(etincelles, p + r * LARGE * Random.Range(.9f, 1.3f), D * Random.Range(4, 13) + r * Random.Range(.2f, 1.6f), Random.Range(.25f, .75f), Random.Range(.012f, .030f), Brin);
            else if (quoi < 70) Envoler(z);
            else if (z > 1.6f && quoi < 87) Jeter(pierres, new Vector3(p.x, sol + .05f, p.z) + q * Vector3.right * Random.Range(-.6f, .6f), Vector3.up * Random.Range(1.8f, 6.5f) + q * Vector3.right * Random.Range(-2.6f, 2.6f) + D * Random.Range(0, 2.5f), Random.Range(.6f, 1.3f), Mathf.Lerp(.035f, .13f, Mathf.Pow(Random.value, 2)), Color.white);
            else if (z > 1.2f) Jeter(poudre, new Vector3(p.x, sol + .12f, p.z) + q * Vector3.right * Random.Range(-.9f, .9f), Vector3.up * Random.Range(.3f, 1.3f) + q * Vector3.right * Random.Range(-1.6f, 1.6f) + D * .8f, Random.Range(.9f, 2.2f), Random.Range(.40f, .95f), new Color(.45f, .47f, .57f, Random.Range(.10f, .24f)));
        }
        else if (t < FIN + 1.1f) for (dette += dt * (casse < .5f ? 420 : 60); dette >= 1; dette--)                      // the core goes out in dust of light, then the stones hit the floor
        {
            var c = Random.onUnitSphere; if (casse < .5f) Jeter(etincelles, A + c * LUNE * Random.Range(.5f, 1), c * Random.Range(.4f, 2.2f) + Vector3.up * Random.Range(-.2f, .6f), Random.Range(.4f, 1.2f), Random.Range(.012f, .028f), Brin);
            if (t > FIN + .35f && Random.value < .5f) { var p = Autour(.2f, 1.3f); Jeter(poudre, p, (p - A) * .5f + Vector3.up * Random.Range(.2f, .7f), Random.Range(.8f, 1.7f), Random.Range(.30f, .70f), new Color(.45f, .47f, .57f, Random.Range(.08f, .18f))); }
        }
    }
}
