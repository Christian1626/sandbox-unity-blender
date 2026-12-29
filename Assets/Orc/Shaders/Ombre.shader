// The shadow of a block about to land: it darkens the floor and keeps its joints. A square with round corners, the outline of the block, with an uneven edge.
Shader "Orc/Ombre"
{
    Properties { _Force ("Force", Float) = 1 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-100" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend DstColor Zero  ZWrite Off  Cull Off  Offset -1, -1
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Force; CBUFFER_END
            struct V { float4 cs : SV_POSITION; float2 u : TEXCOORD0; };
            V vert(float4 p : POSITION, float2 u : TEXCOORD0) { V o; o.cs = TransformObjectToHClip(p.xyz); o.u = u * 2. - 1.; return o; }
            float4 frag(V i) : SV_Target
            {
                float a = atan2(i.u.y, i.u.x); float2 q = abs(i.u); float d = pow(pow(q.x, 3.2) + pow(q.y, 3.2), 1. / 3.2) * (1. + .035 * sin(a * 5. + 1.) + .02 * sin(a * 11.));
                return float4(lerp(float3(1., 1., 1.), float3(.10, .12, .17), _Force * (1. - smoothstep(.55, .98, d))), 1.);
            }
            ENDHLSL
        }
    }
}
