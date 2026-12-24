// Hair of the orc: strips of strands. Two highlights slide along the strand (Kajiya-Kay, after Scheuermann 2004): a pale one near the tip side, a wide one tinted by the hair. Alpha to coverage keeps single hairs thin without sorting.
Shader "Orc/Cheveux"
{
    Properties
    {
        [NoScaleOffset] _Meches ("Brin (R), profondeur (G), cote du brin (B), couverture (A)", 2D) = "white" {}
        _Racine ("Racine", Color) = (.045, .034, .050, 1)  _Pointe ("Pointe", Color) = (.150, .108, .150, 1)  _Reflet ("Reflet", Color) = (.62, .55, .66, 1)
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" }
        Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        float Lis(float x, float a, float b) { x = saturate((x - a) / (b - a)); return x * x * (3. - 2. * x); }
        #include "Lune.hlsl"
        TEXTURE2D(_Meches); SAMPLER(sampler_Meches);
        CBUFFER_START(UnityPerMaterial) float4 _Racine, _Pointe, _Reflet; CBUFFER_END
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 t : TANGENT; float2 u0 : TEXCOORD0; float2 u1 : TEXCOORD1; float2 u2 : TEXCOORD2; };
        struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; float3 ws : TEXCOORD1; float3 n : TEXCOORD2; float3 t : TEXCOORD3; float3 m : TEXCOORD4; };      // m: root to tip, shade, random
        V Sommet(A i) { V o; o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.t = TransformObjectToWorldDir(i.t.xyz); o.uv = i.u0; o.m = float3(i.u1, i.u2.x); o.cs = TransformWorldToHClip(o.ws); return o; }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            AlphaToMask On
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            float Brin(float3 t, float3 h, float e) { float c = dot(t, h); return smoothstep(-1., 0., c) * pow(sqrt(saturate(1. - c * c)), e); }
            float3 Eclairer(Light l, float3 n, float3 t, float3 v, float3 alb, float dec, float occ)
            {
                float nl = dot(n, l.direction), a = l.distanceAttenuation * lerp(1., l.shadowAttenuation, .85); float3 h = normalize(l.direction + v);
                float3 refl = _Reflet.rgb * Brin(normalize(t + n * (dec - .10)), h, 110.) * .42 + alb * Brin(normalize(t + n * (dec + .16)), h, 18.) * 1.5;
                return l.color * a * (alb * saturate(nl * .75 + .25) + refl * saturate(nl * 1.5 + .2) * occ);
            }
            float4 _OrcFeu; float _OrcBraise;                                                       // the orc on fire: see Embrase.hlsl
            float4 frag(V i) : SV_Target
            {
                float4 m = SAMPLE_TEXTURE2D(_Meches, sampler_Meches, i.uv); float a = (m.a - .45) / max(fwidth(m.a), 1e-4) + .5; clip(a - .1);
                float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n), t = normalize(i.t); n = normalize(n + cross(n, t) * (m.b * 2. - 1.) * .55);
                float occ = i.m.y * lerp(.35, 1., m.g); float3 alb = lerp(_Racine.rgb, _Pointe.rgb, smoothstep(0., .9, i.m.x)) * lerp(.65, 1.45, m.r) * lerp(.85, 1.15, i.m.z) * lerp(.35, 1., occ);
                float dec = (m.r - .5) * .30; float3 c = Ambiance(n) * alb * occ * 1.6 + Decor(reflect(-v, n), .65) * .05 * occ;
                InputData k = (InputData)0; k.positionWS = i.ws; k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.shadowCoord = TransformWorldToShadowCoord(i.ws);
                Light lune = GetMainLight(k.shadowCoord, i.ws, 1.); c += Eclairer(lune, n, t, v, alb, dec, occ) + Lisere(n, v, lune.shadowAttenuation) * occ * .45;
            #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = k; uint nb = GetAdditionalLightsCount();
                #if USE_CLUSTER_LIGHT_LOOP
                [loop] for (uint j = 0; j < min(URP_FP_DIRECTIONAL_LIGHTS_COUNT, MAX_VISIBLE_LIGHTS); j++) c += Eclairer(GetAdditionalLight(j, i.ws, 1.), n, t, v, alb, dec, occ);
                #endif
                LIGHT_LOOP_BEGIN(nb)
                    c += Eclairer(GetAdditionalLight(lightIndex, i.ws, 1.), n, t, v, alb, dec, occ);
                LIGHT_LOOP_END
            #endif
                float feu = _OrcBraise * (1. - Lis(distance(i.ws, _OrcFeu.xyz), _OrcFeu.w - .4, _OrcFeu.w)); float bout = i.m.x * i.m.x; c = lerp(c, c * .30 + (float3(.75, .055, .006) + float3(.55, .32, .04) * bout * m.r) * (bout * (.15 + 1.6 * m.r * m.r) + .35 * pow(1. - saturate(dot(n, v)), 3.)), feu);   // the tips burn
                return float4(Doux(c), saturate(a));
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "ShadowCaster" }  ColorMask 0
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;
            V vs(A i)
            {
                V o = Sommet(i);
            #if defined(_CASTING_PUNCTUAL_LIGHT_SHADOW)
                float3 l = normalize(_LightPosition - o.ws);
            #else
                float3 l = _LightDirection;
            #endif
                o.cs = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.ws, o.n, l))); return o;
            }
            float4 fs(V i) : SV_Target { clip(SAMPLE_TEXTURE2D(_Meches, sampler_Meches, i.uv).a - .45); return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { clip(SAMPLE_TEXTURE2D(_Meches, sampler_Meches, i.uv).a - .45); return i.cs.z; }
            ENDHLSL
        }
    }
}
