// The shadow of a block about to land: it darkens the floor and keeps its joints. A square with round corners, the outline of the block, with an uneven edge.
// _Cercle above 0: the ground he is about to sweep instead, a round place with a cold lit edge; the light runs from the middle to the edge, and he lets go when it gets there.
Shader "Orc/Ombre"
{
    Properties { _Force ("Force", Float) = 1 _Cercle ("Cercle", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-100" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha  ZWrite Off  Cull Off  Offset -1, -1
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Force, _Cercle; CBUFFER_END
            struct V { float4 cs : SV_POSITION; float2 u : TEXCOORD0; };
            V vert(float4 p : POSITION, float2 u : TEXCOORD0) { V o; o.cs = TransformObjectToHClip(p.xyz); o.u = u * 2. - 1.; return o; }
            float4 frag(V i) : SV_Target
            {
                float a = atan2(i.u.y, i.u.x);
                if (_Cercle > 0.)
                {
                    float r = length(i.u) * (1. + .006 * sin(a * 9. + 1.) + .004 * sin(a * 23.)), bord = smoothstep(.915, .945, r) * (1. - smoothstep(.95, .985, r)) * (.35 + .65 * smoothstep(-.9, .3, sin(a * 41. + 4. * sin(a * 13.)) + .6 * sin(a * 97.))), front = .95 * _Cercle, onde = smoothstep(front - .09, front, r) * (1. - smoothstep(front, front + .015, r));
                    return float4(float3(.02, .50, .50) * (bord + .34 * onde * onde), .45 * (1. - smoothstep(.93, .96, r))) * _Force;
                }
                float2 q = abs(i.u); float d = pow(pow(q.x, 3.2) + pow(q.y, 3.2), 1. / 3.2) * (1. + .035 * sin(a * 5. + 1.) + .02 * sin(a * 11.));
                return float4(0., 0., 0., .87 * _Force * (1. - smoothstep(.55, .98, d)));
            }
            ENDHLSL
        }
    }
}
