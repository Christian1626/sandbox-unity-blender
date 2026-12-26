using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

/// Volumetric mist at half size, and never more than 540 lines: on a denser screen it looks the same and costs three times less. Laid over the scene before the transparent effects: they stay as crisp as in the video.
public class BrumeVolume : ScriptableRendererFeature
{
    public Material matiere; public int lignes = 540; Passe passe;
    /// The tornado of the orc, while there is one: marched the same way, laid over the mist. A little finer, it has threads.
    public static Material tornade;
    /// Share of its lines, and of those of the tornado, that the player asks for.
    public static float finesse = 1;
    public override void Create() => passe = new Passe { renderPassEvent = RenderPassEvent.BeforeRenderingTransparents };
    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData d)
    {
        if (!matiere || d.cameraData.cameraType != CameraType.Game) return; passe.matiere = matiere; passe.lignes = lignes * finesse; passe.ConfigureInput(ScriptableRenderPassInput.Depth); renderer.EnqueuePass(passe);
    }
    class Passe : ScriptableRenderPass
    {
        class Donnees { public Material m; public TextureHandle src; }
        public Material matiere; public float lignes; static readonly int LOIN = Shader.PropertyToID("_HordeLoin");
        public override void RecordRenderGraph(RenderGraph g, ContextContainer cadre)
        {
            var r = cadre.Get<UniversalResourceData>(); var d = cadre.Get<UniversalCameraData>().cameraTargetDescriptor; float e = Mathf.Min(.5f, lignes / d.height); int L = d.width, H = d.height; d.width = Mathf.CeilToInt(d.width * e); d.height = Mathf.CeilToInt(d.height * e); d.msaaSamples = 1; d.depthStencilFormat = GraphicsFormat.None; d.graphicsFormat = GraphicsFormat.R16G16B16A16_SFloat;
            var t = UniversalRenderer.CreateRenderGraphTexture(g, d, "_BrumeDemi", false, FilterMode.Point);
            var h = g.CreateTexture(new TextureDesc(2048, 128) { name = "_HordeLoin", format = GraphicsFormat.R16G16_SFloat, filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp });      // TL x TE by TL in Brume.shader
            using (var b = g.AddRasterRenderPass<Donnees>("Lueurs de la horde", out var p)) { p.m = matiere; b.UseAllGlobalTextures(false); b.SetRenderAttachment(h, 0); b.SetGlobalTextureAfterPass(h, LOIN); b.SetRenderFunc(static (Donnees p, RasterGraphContext x) => Blitter.BlitTexture(x.cmd, new Vector4(1, 1, 0, 0), p.m, 3)); }
            using (var b = g.AddRasterRenderPass<Donnees>("Brume", out var p)) { p.m = matiere; b.UseTexture(h); b.UseTexture(r.cameraDepthTexture); b.UseAllGlobalTextures(true); b.SetRenderAttachment(t, 0); b.SetRenderFunc(static (Donnees p, RasterGraphContext x) => Blitter.BlitTexture(x.cmd, new Vector4(1, 1, 0, 0), p.m, 0)); }
            var l = UniversalRenderer.CreateRenderGraphTexture(g, d, "_BrumeLisse", false, FilterMode.Point);
            using (var b = g.AddRasterRenderPass<Donnees>("Brume lissage", out var p)) { p.m = matiere; p.src = t; b.UseTexture(t); b.UseTexture(r.cameraDepthTexture); b.SetRenderAttachment(l, 0); b.SetRenderFunc(static (Donnees p, RasterGraphContext x) => Blitter.BlitTexture(x.cmd, p.src, new Vector4(1, 1, 0, 0), p.m, 2)); }
            using (var b = g.AddRasterRenderPass<Donnees>("Brume pose", out var p)) { p.m = matiere; p.src = l; b.UseTexture(l); b.UseTexture(r.cameraDepthTexture); b.SetRenderAttachment(r.activeColorTexture, 0); b.SetRenderFunc(static (Donnees p, RasterGraphContext x) => Blitter.BlitTexture(x.cmd, p.src, new Vector4(1, 1, 0, 0), p.m, 1)); }
            if (!tornade) return; e = Mathf.Min(.5f, 720f * finesse / H); d.width = Mathf.CeilToInt(L * e); d.height = Mathf.CeilToInt(H * e); var u = UniversalRenderer.CreateRenderGraphTexture(g, d, "_TornadeDemi", false, FilterMode.Point);
            using (var b = g.AddRasterRenderPass<Donnees>("Tornade", out var p)) { p.m = tornade; b.UseTexture(r.cameraDepthTexture); b.SetRenderAttachment(u, 0); b.SetRenderFunc(static (Donnees p, RasterGraphContext x) => Blitter.BlitTexture(x.cmd, new Vector4(1, 1, 0, 0), p.m, 0)); }
            using (var b = g.AddRasterRenderPass<Donnees>("Tornade pose", out var p)) { p.m = matiere; p.src = u; b.UseTexture(u); b.UseTexture(r.cameraDepthTexture); b.SetRenderAttachment(r.activeColorTexture, 0); b.SetRenderFunc(static (Donnees p, RasterGraphContext x) => Blitter.BlitTexture(x.cmd, p.src, new Vector4(1, 1, 0, 0), p.m, 1)); }
        }
    }
}
