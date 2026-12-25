using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.RendererUtils;
using UnityEngine.Rendering.Universal;

/// Draws the depth of the orc, the husks and their pieces before anything else: in a crowd, a pixel then lights what is in front only, not all that it hides. A hundred husks: 9.4 to 6.5 ms.
/// The pieces of the dead depend on it: their colour is only drawn where this pass has left their depth (_DEVANT in Solide.shader).
public class ProfondeurHorde : ScriptableRendererFeature
{
    /// Rendering layer of what goes through this pass.
    public const uint COUCHE = 1u << 7; Passe passe;
    /// The same, for what is never cut out: Apple cards already leave out what is hidden, there the pass would only cost. Not measured on a Mac.
    public static uint Plein => SystemInfo.graphicsDeviceType == GraphicsDeviceType.Metal ? 0 : COUCHE;
    public override void Create() => passe = new Passe { renderPassEvent = RenderPassEvent.BeforeRenderingOpaques };
    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData d) { if (d.cameraData.cameraType is CameraType.Game or CameraType.SceneView) renderer.EnqueuePass(passe); }
    class Passe : ScriptableRenderPass
    {
        class Donnees { public RendererListHandle l; }
        static readonly ShaderTagId TAG = new("DepthOnly");
        public override void RecordRenderGraph(RenderGraph g, ContextContainer cadre)
        {
            var r = cadre.Get<UniversalResourceData>(); var c = cadre.Get<UniversalCameraData>(); var x = cadre.Get<UniversalRenderingData>();
            var l = g.CreateRendererList(new RendererListParams(x.cullResults, new DrawingSettings(TAG, new SortingSettings(c.camera) { criteria = SortingCriteria.CommonOpaque }), new FilteringSettings(RenderQueueRange.opaque, -1, COUCHE)));
            using var b = g.AddRasterRenderPass<Donnees>("Profondeur de la horde", out var p); p.l = l; b.UseRendererList(l); b.SetRenderAttachmentDepth(r.activeDepthTexture, AccessFlags.ReadWrite); b.SetRenderFunc(static (Donnees p, RasterGraphContext x) => x.cmd.DrawRendererList(p.l));
        }
    }
}
