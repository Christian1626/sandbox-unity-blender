// The mist lit by the mask of the guardian: the rays are followed from the camera and gathered around the light, where they matter. See Phare.hlsl.
Shader "Orc/Phare"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+20" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One One  ZWrite Off  ZTest Always  Cull Front
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #include "FxCommun.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Phare.hlsl"
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; };
            V vert(float4 p : POSITION) { V o; o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); return o; }
            float4 frag(V i) : SV_Target
            {
                float3 o = _WorldSpaceCameraPos, v = normalize(i.ws - o), w = _PhareOu.xyz - o; float fin = LinearEyeDepth(LoadSceneDepth(uint2(i.cs.xy)), _ZBufferParams) / max(dot(v, -UNITY_MATRIX_V[2].xyz), .01), tc = dot(w, v), h2 = max(dot(w, w) - tc * tc, .02), h = sqrt(h2), c = 0.;
                if (h > 30.) return 0.; float dem = sqrt(900. - h2), a = max(tc - dem, .1), b = min(tc + dem, fin); if (b <= a) return 0.;
                // equal steps of angle around the light: many close to it, few far away
                float ta = atan((a - tc) / h), tb = atan((b - tc) / h); const int N = 26; float grain = frac(52.9829189 * frac(dot(floor(i.cs.xy), float2(.06711056, .00583715))));
                [loop] for (int k = 0; k < N; k++)
                {
                    float x = h * tan(lerp(ta, tb, (k + grain) / N)); float3 p = o + v * (tc + x); float vu = PhareVu(p); [branch] if (vu < .004) continue; float d2 = h2 + x * x;
                    float3 q = p * .35 + float3(0, -_Time.y * .10, _Time.y * .16); float brume = saturate(.55 + 1.1 * LIRE(q, 0).x + .5 * LIRE(q * 3.1, 0).y); c += vu * brume * exp(-max(p.y, 0.) * .05) * d2 / ((1. + d2 * .06) * h);
                }
                c *= (tb - ta) / N; float face = saturate(dot(v, normalize(mul(transpose((float3x3)_PhareTete), float3(-.02, -.906, -.305)))) * -1.);        // looking into it: less mist, or it drowns the picture
                float vue = PhareVu(o + v * max(tc - .9, .1)) * step(tc, fin + 1.4) * step(0., tc); float halo = exp(-h * 2.2) * vue * 1.6 + exp(-h * .55) * .22 * step(tc, fin + 1.4) * step(0., tc);
                return float4(PHARE * _PhareOu.w * (1. - .72 * _PhareTout) * (c * .11 * (1. - .55 * face) + halo * (.35 + .65 * face)), 0.);
            }
            ENDHLSL
        }
    }
}
