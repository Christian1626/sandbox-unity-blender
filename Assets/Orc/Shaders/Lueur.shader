// Soft additive point of light for the particles of the wisps and the dust in the moonlight.
Shader "Orc/Lueur"
{
    Properties { _Force ("Force", Float) = 1  _Teinte ("Teinte", Vector) = (1, 1, 1, 1) }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One One  ZWrite Off  Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Force; float4 _Teinte; CBUFFER_END
            struct V { float4 cs : SV_POSITION; float4 c : COLOR; float2 u : TEXCOORD0; };
            V vert(float4 p : POSITION, float4 c : COLOR, float2 u : TEXCOORD0) { V o; o.cs = TransformObjectToHClip(p.xyz); o.c = c; o.u = u * 2. - 1.; return o; }
            float4 frag(V i) : SV_Target { float r = dot(i.u, i.u); return float4(i.c.rgb * _Teinte.rgb * i.c.a * _Force * (exp(-r * 5.) - .0067) * step(r, 1.), 0.); }
            ENDHLSL
        }
    }
}
