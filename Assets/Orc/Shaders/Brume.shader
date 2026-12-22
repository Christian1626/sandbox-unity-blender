// Mist around the arena. Layer 0 lies on the floor and hides its edge, the others drift above it. Lit by the ground slam.
Shader "Orc/Brume"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha  ZWrite Off  Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Ciel.hlsl"
            float4 _BrumeFeu;                                                       // place and strength of the explosion light
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float c : TEXCOORD1; };
            V vert(float4 p : POSITION, float2 u : TEXCOORD0) { V o; o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); o.c = u.x; return o; }
            float4 frag(V i) : SV_Target
            {
                float3 v = i.ws - _WorldSpaceCameraPos; float dist = length(v), r = length(i.ws.xz), t = _Time.y;
                [branch] if (r < (i.c < .01 ? 3.5 : 2.)) return 0.;                 // the fight stays clear
                float n = Bruit(float3(i.ws.x * .17 + t * .05, i.ws.z * .17 - t * .035, i.c * 3.7 + t * .025), 1., 3, .55), a;
                float3 h = Horizon(v / dist), c = h * lerp(.25 + Lis(n, .25, .75) * 1.9, 1., Lis(r, 18., 48.));   // billows near the arena, plain horizon far away
                if (i.c < .01) a = Lis(r + (n - .5) * 9., 8., 14.5);
                else a = Lis(r + (n - .5) * 9., 6.5, 17.) * Lis(n, .36, .66) * .5 * (1. - i.c * .55) * Lis(dist, 1.5, 8.);
                c += Pal(.50) * _BrumeFeu.w * exp(-distance(i.ws, _BrumeFeu.xyz) * .24) * Lis(n, .2, .8); return float4(c * a, a);
            }
            ENDHLSL
        }
    }
}
