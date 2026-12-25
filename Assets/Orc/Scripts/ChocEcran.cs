using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

/// Last touch over the whole picture, see Choc.shader: blur of the ground slam, richer colours while the killing goes on. When there is neither, the pass is not drawn at all.
/// The full-screen feature of Unity ran at every frame and copied the picture first; here the pass writes into a new picture, which takes the place of the old one.
public class ChocEcran : ScriptableRendererFeature
{
    public Material matiere; Passe passe; static readonly int ECRAN = Shader.PropertyToID("_ChocEcran"), RYTHME = Shader.PropertyToID("_Rythme");
    const float CALME = .002f;                                                        // the music never falls quite back to zero: below this, no pixel changes by more than one level out of 255
    public override void Create() => passe = new Passe { renderPassEvent = RenderPassEvent.AfterRenderingPostProcessing, requiresIntermediateTexture = true };
    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData d)
    {
        if (!matiere || d.cameraData.cameraType is CameraType.Preview or CameraType.Reflection) return; var e = Shader.GetGlobalVector(ECRAN); if (e.z + e.w < 1e-4f && Shader.GetGlobalFloat(RYTHME) < CALME) return;
        passe.matiere = matiere; renderer.EnqueuePass(passe);
    }
    class Passe : ScriptableRenderPass
    {
        class Donnees { public Material m; public TextureHandle src; }
        public Material matiere;
        public override void RecordRenderGraph(RenderGraph g, ContextContainer cadre)
        {
            var r = cadre.Get<UniversalResourceData>(); if (r.isActiveTargetBackBuffer) return; var src = r.activeColorTexture; var d = g.GetTextureDesc(src); d.name = "_ChocImage"; d.clearBuffer = false; var dst = g.CreateTexture(d);
            using (var b = g.AddRasterRenderPass<Donnees>("Choc", out var p)) { p.m = matiere; p.src = src; b.UseTexture(src); b.SetRenderAttachment(dst, 0); b.SetRenderFunc(static (Donnees p, RasterGraphContext x) => Blitter.BlitTexture(x.cmd, p.src, new Vector4(1, 1, 0, 0), p.m, 0)); }
            r.cameraColor = dst;
        }
    }
}
