using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

/// What the black lake of act 1 mirrors: the scene drawn once more, seen from under the floor, before anything else. Orc, husks, trunks, blows and sky are all in it; Sol.shader bends it with its rings.
/// Not the grass, which only grows where the stone comes out. Only while some water of the lake is in sight. Same culling and same shadows as the picture: what is reflected is nearly always in it too.
/// Nothing to put in the scene: it plugs itself into the camera, and stays out of the way when act 1 is off.
public static class Reflet
{
    /// Lines of the mirror. False: puddles worked out as in the old arena, for the comparisons.
    public static int lignes = 720; public static bool actif = true;
    static readonly int VIF = Shader.PropertyToID("_RefletVif"), CARTE = Shader.PropertyToID("_ActeCarte"), CARTEV = Shader.PropertyToID("_ActeCarteV"), AXE = Shader.PropertyToID("_ActeAxe");
    static Passe passe; static Texture lue; static readonly List<Vector3> eau = new(); static readonly Plane[] plans = new Plane[6]; const int COTE = 32; const float LOIN = 80;      // the lake as a few balls; further than that the mist hides it

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Brancher() { passe = new Passe { renderPassEvent = RenderPassEvent.BeforeRenderingOpaques }; lue = null; RenderPipelineManager.beginCameraRendering -= Avant; RenderPipelineManager.beginCameraRendering += Avant; }
    static void Avant(ScriptableRenderContext _, Camera c)
    {
        if (c.cameraType != CameraType.Game || !Arene.I) return; bool vu = actif && c.clearFlags == CameraClearFlags.Skybox && EnVue(c); Shader.SetGlobalFloat(VIF, vu ? 1 : 0); if (vu) c.GetUniversalAdditionalCameraData().scriptableRenderer.EnqueuePass(passe);
        if (Porte.I) { Vector3 a = -Porte.I.transform.forward, p = Porte.I.transform.position; Shader.SetGlobalVector(AXE, new(a.x, a.z, a.z * p.x - a.x * p.z, a.x * p.x + a.z * p.z)); }      // the paving runs towards the gate
    }
    static bool EnVue(Camera c)
    {
        var v = Shader.GetGlobalVector(CARTEV); if (v.w < .5f) return false; var t = Shader.GetGlobalTexture(CARTE); if (!t) return false;
        if (t != lue)
        {
            // where the water is, read back once from the painted map
            lue = t; eau.Clear(); int n = COTE * 4; var a = RenderTexture.active; var r = RenderTexture.GetTemporary(n, n, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear); Graphics.Blit(t, r); RenderTexture.active = r; var x = new Texture2D(n, n, TextureFormat.RGBA32, false, true); x.ReadPixels(new Rect(0, 0, n, n), 0, 0); var p = x.GetPixels32(); RenderTexture.active = a; RenderTexture.ReleaseTemporary(r); Object.Destroy(x);
            float cote = 1 / v.z, m = cote / COTE; for (int j = 0; j < COTE; j++) for (int i = 0; i < COTE; i++) { bool y = false; for (int k = 0; k < 16; k++) y |= p[(j * 4 + k / 4) * n + i * 4 + k % 4].r > 4; if (y) eau.Add(new(v.x + (i + .5f) * m, m * .75f, v.y + (j + .5f) * m)); }
            if (!Arene.I.fixe) Arene.I.decor[0].transform.localScale = new(1.5f, 1, 1.5f);                 // the floor stopped 48 m away: the water has to reach the haze
        }
        if (eau.Count == 0) return false; GeometryUtility.CalculateFrustumPlanes(c, plans); Vector3 o = c.transform.position;
        foreach (var b in eau)
        {
            float x = b.x - o.x, z = b.z - o.z; if (x * x + z * z > (LOIN + b.y) * (LOIN + b.y)) continue; var q = new Vector3(b.x, 0, b.z); bool dedans = true; foreach (var p in plans) if (p.GetDistanceToPoint(q) < -b.y) { dedans = false; break; } if (dedans) return true;
        }
        return false;
    }

    class Passe : ScriptableRenderPass
    {
        class Donnees { public RendererListHandle pleins, percees, ciel, voiles; public Matrix4x4 v, p, v0, p0; public Vector4 oeil, oeil0, ecran, ecran0; public TextureHandle noir; public bool lampes; }
        static readonly List<ShaderTagId> TAGS = new() { new("UniversalForward"), new("SRPDefaultUnlit"), new("UniversalForwardOnly") };
        static readonly int COULEUR = Shader.PropertyToID("_Reflet"), PROFONDEUR = Shader.PropertyToID("_RefletProf"), OEIL = Shader.PropertyToID("_WorldSpaceCameraPos"), ECRAN = Shader.PropertyToID("_ScreenParams"), DEVANT = Shader.PropertyToID("_CameraDepthTexture");
        static readonly GlobalKeyword LAMPES = GlobalKeyword.Create("_ADDITIONAL_LIGHTS");
        public override void RecordRenderGraph(RenderGraph g, ContextContainer cadre)
        {
            var x = cadre.Get<UniversalRenderingData>(); var c = cadre.Get<UniversalCameraData>(); var l = cadre.Get<UniversalLightData>(); var t = c.cameraTargetDescriptor; int h = Mathf.Min(t.height, lignes), w = Mathf.RoundToInt(h * (float)t.width / t.height);
            var coul = g.CreateTexture(new TextureDesc(w, h) { name = "_Reflet", format = UnityEngine.Experimental.Rendering.GraphicsFormat.B10G11R11_UFloatPack32, filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, clearBuffer = true, clearColor = Color.black });
            var prof = g.CreateTexture(new TextureDesc(w, h) { name = "_RefletProf", format = UnityEngine.Experimental.Rendering.GraphicsFormat.D32_SFloat, filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, clearBuffer = true });
            Matrix4x4 v0 = c.GetViewMatrix(), v = v0 * Matrix4x4.Scale(new Vector3(1, -1, 1)), p = c.GetProjectionMatrix(); Vector3 o = c.worldSpaceCameraPos;
            RendererListHandle Liste(RenderQueueRange q, SortingCriteria tri) => g.CreateRendererList(new RendererListParams(x.cullResults, RenderingUtils.CreateDrawingSettings(TAGS, x, c, l, tri), new FilteringSettings(q)) { });
            using var b = g.AddRasterRenderPass<Donnees>("Reflet du lac", out var d);
            d.pleins = Liste(new RenderQueueRange(2000, 2009), SortingCriteria.CommonOpaque); d.percees = Liste(new RenderQueueRange(2011, 2500), SortingCriteria.CommonOpaque);      // 2010: the grass
            d.voiles = Liste(RenderQueueRange.transparent, SortingCriteria.CommonTransparent); d.ciel = g.CreateSkyboxRendererList(c.camera, p, v); 
            b.UseRendererList(d.pleins); b.UseRendererList(d.percees); b.UseRendererList(d.voiles); b.UseRendererList(d.ciel);
            d.v = v; d.v0 = v0; d.p = d.p0 = GL.GetGPUProjectionMatrix(p, true); d.oeil = new(o.x, -o.y, o.z, 0); d.oeil0 = o; d.ecran = new(w, h, 1 + 1f / w, 1 + 1f / h); float le = c.camera.pixelWidth, he = c.camera.pixelHeight; d.ecran0 = new(le, he, 1 + 1 / le, 1 + 1 / he); d.noir = g.defaultResources.blackTexture; d.lampes = Shader.IsKeywordEnabled(LAMPES);
            b.UseTexture(d.noir); b.UseAllGlobalTextures(true); b.AllowGlobalStateModification(true); b.AllowPassCulling(false); b.SetRenderAttachment(coul, 0); b.SetRenderAttachmentDepth(prof, AccessFlags.ReadWrite); b.SetGlobalTextureAfterPass(coul, COULEUR); b.SetGlobalTextureAfterPass(prof, PROFONDEUR);
            b.SetRenderFunc(static (Donnees d, RasterGraphContext x) =>
            {
                var m = x.cmd; RenderingUtils.SetViewAndProjectionMatrices(m, d.v, d.p, true); m.SetGlobalVector(OEIL, d.oeil); m.SetGlobalVector(ECRAN, d.ecran); m.SetGlobalTexture(DEVANT, d.noir); m.SetKeyword(LAMPES, false); m.SetInvertCulling(true);      // the lists of nearby lights only hold for the picture itself: here the moon is enough. No depth yet: soft edges stay off
                m.DrawRendererList(d.pleins); m.DrawRendererList(d.percees); m.SetInvertCulling(false); m.DrawRendererList(d.ciel); RenderingUtils.SetViewAndProjectionMatrices(m, d.v, d.p, true); m.SetInvertCulling(true); m.DrawRendererList(d.voiles);
                m.SetInvertCulling(false); m.SetKeyword(LAMPES, d.lampes); RenderingUtils.SetViewAndProjectionMatrices(m, d.v0, d.p0, true); m.SetGlobalVector(OEIL, d.oeil0); m.SetGlobalVector(ECRAN, d.ecran0);      // the size of the screen, not that of a picture drawn smaller: FSR reads it, and showed only a corner
            });
        }
    }
}
