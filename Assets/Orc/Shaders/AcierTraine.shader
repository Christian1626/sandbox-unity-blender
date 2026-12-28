// What the eye keeps of the giant blade in the air: hot streaks and torn dust along its path, gone in a quarter of a second. The mesh is written by Acier.cs, in world space: x place along the blade, y time of birth, z strength.
Shader "Orc/AcierTraine"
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
            #include "FxCommun.hlsl"
            #include "Crevasse.hlsl"
            struct V { float4 cs : SV_POSITION; float3 u : TEXCOORD0; float3 ws : TEXCOORD1; };
            V vert(float4 p : POSITION, float4 u : TEXCOORD0) { V o; o.ws = p.xyz; o.u = u.xyz; o.cs = TransformWorldToHClip(p.xyz); return o; }
            float4 frag(V i) : SV_Target
            {
                float a = i.u.x, age = max(_Time.y - i.u.y, 0.), f = i.u.z * Lis(a, .22, .62) * saturate(1. - age / .34); [branch] if (f <= .003) return 0.;
                float n = Bruit(float3(a * 13., i.u.y * 2.6, 3.), 1., 3, .6), m = Bruit(float3(a * 58., i.u.y * 1.7, 7.), 1., 3, .6), dechire = Bruit(i.ws / _SortT, 1.6, 4, .6), mange = age / .34; f *= 1. - Lis(a + (dechire - .5) * .9 + (n - .5) * .3 + .10 * mange, .84, .99);
                float corps = Lis(n * .6 + dechire * .4, .36 + .30 * mange, .60 + .30 * mange), filet = Lis(m, .58, .74) * Lis(n, .38, .60), T = (.24 + .26 * a) * corps + .52 * filet * (1. - mange) + .34 * exp(-age * 16.) * a;
                return float4(Incandescence(T * (1. - .45 * mange)) * f * f * 1.25 + float3(.030, .027, .026) * corps * f * .5, saturate(corps * f * .50));
            }
            ENDHLSL
        }
    }
}
