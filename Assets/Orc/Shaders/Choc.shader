// Radial blur and colour split of the ground slam, for a few frames only. Values set by Ambiance.cs.
Shader "Orc/Choc"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off  ZTest Always  Cull Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            float4 _ChocEcran;                       // xy centre, z zoom of the blur, w colour split
            float3 Lire(float2 uv) { return SAMPLE_TEXTURE2D_X_LOD(_BlitTexture, sampler_LinearClamp, uv, 0).rgb; }
            float4 frag(Varyings i) : SV_Target
            {
                float2 uv = i.texcoord, d = uv - _ChocEcran.xy, c = uv - .5; if (_ChocEcran.z + _ChocEcran.w < 1e-4) return float4(Lire(uv), 1.);
                float3 s = 0.; const int N = 16;
                for (int k = 0; k < N; k++) { float2 q = _ChocEcran.xy + d * (1. - _ChocEcran.z * k / (N - 1.)); float2 e = c * _ChocEcran.w * .5; s += float3(Lire(q - e).r, Lire(q).g, Lire(q + e).b); }
                return float4(s / N, 1.);
            }
            ENDHLSL
        }
    }
}
