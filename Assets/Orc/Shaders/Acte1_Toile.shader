// Rags of the banners of act 1. The wind of Vent.hlsl moves them in the vertex stage: nothing at the crossbar, more and more towards the hem. uv: x across, y from the bar (0) to the hem (1).
// The moon stands behind them and shines through the thin places.
Shader "Orc/Acte1_Toile"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Grain ("Grain : pente (RG), clarte (B), rugosite (A)", 2D) = "grey" {}
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        HLSLINCLUDE
        #pragma target 4.5
        #pragma multi_compile_local_fragment _ _P_FONDU
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Sillon.hlsl"
        #include "Vent.hlsl"
        TEXTURE2D(_Grain); SAMPLER(sampler_Grain); float _Fondu01; float4 _Appoint;
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 c : COLOR; float2 uv : TEXCOORD0; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float3 obj : TEXCOORD3; float3 no : TEXCOORD4; float2 uv : TEXCOORD5; };
        V Sommet(A i)
        {
            V o; float3 p = TransformObjectToWorld(i.pos.xyz), n = TransformObjectToWorldNormal(i.n); float v = i.uv.y, L = 3.4 * v; float2 w = Vent(p) + float2(.06, .035); float c = i.c.b * 6.28 + dot(p.xz, float2(.7, .9)), k = _Time.y * 2.1;
            // the whole rag leans, then waves run down it; the hem lags behind the bar
            float onde = sin(k - v * 4.2 + i.uv.x * 2.4 + c) + .45 * sin(k * 1.73 - v * 8.5 - i.uv.x * 3.6 + c * 2.), force = v * v * (.35 + 1.1 * saturate(length(w) * 1.6)); p.xz += w * L * (.35 + .65 * v) * .75; p += n * onde * force * .11; p.y += dot(w, w) * L * .35;
            float d = force * .11 * (4.2 * cos(k - v * 4.2 + i.uv.x * 2.4 + c) + 3.8 * cos(k * 1.73 - v * 8.5 - i.uv.x * 3.6 + c * 2.)) / 3.4; n = normalize(n - float3(0, d, 0));
            o.ws = p; o.n = n; o.c = i.c; o.obj = i.pos.xyz; o.no = i.n; o.uv = i.uv; o.cs = TransformWorldToHClip(p); return o;
        }
        void Fondre(float4 cs, float3 ws)
        {
        #if defined(_P_FONDU)
            clip(_Fondu01 * (1. - Lis(distance(ws.xz, _WorldSpaceCameraPos.xz), 86., 88.)) - frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))));
        #endif
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }  Cull Off
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            #define FORCE .62                                                      // as the stone of the gate
            float3 Azimut(float2 e) { e = e * 4. - 2.; float f = min(dot(e, e), 3.999); return float3(e.x * sqrt(1. - f * .25), 1. - f * .5, e.y * sqrt(1. - f * .25)); }
            float4 Roche(float3 p, float3 n)                                      // same as in Nature.shader
            {
                float3 w = pow(abs(n), 4.); w /= w.x + w.y + w.z; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.zy) * 2. - 1., b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xz) * 2. - 1., c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xy) * 2. - 1.;
                return float4(float3(0, a.g, a.r) * w.x + float3(b.r, 0, b.g) * w.y + float3(c.r, c.g, 0) * w.z, a.b * w.x + b.b * w.y + c.b * w.z);
            }
            float4 frag(V i, bool face : SV_IsFrontFace) : SV_Target
            {
                Fondre(i.cs, i.ws); float3 v = _WorldSpaceCameraPos - i.ws; float loin = length(v); v /= loin; float3 no = normalize(i.no), p = i.obj + frac(UNITY_MATRIX_M._m03_m13_m23 * .137) * 9.; SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.normalTS = float3(0, 0, 1); float lis, lune = 0., use = i.c.r - .5, id = i.c.b;
                // ash grey wool: its weave, long folds stained by the rain, black at the hem and round the holes, a trace of the sign it bore: a broken moon
                float3 n = normalize(i.n) * (face ? 1. : -1.); float2 m2 = i.uv * float2(1.6, 3.6); float4 g = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, m2 * 1.1) * 2. - 1.; float b = Bruit(p, .9, 3, .6), coule = Lis(LIRE(float3(i.uv.x * 9. + id * 5., i.uv.y * .8, id * 7.), 0).x + g.b * .3, -.05, .40), pres = 1. - saturate(loin / 22.);
                float2 fils = sin(m2 * 520.); float trame = fils.x * fils.y * .16 * pres * pres; n = normalize(n + (g.r * float3(1, 0, 0) + g.g * float3(0, 1, 0)) * .30);
                float2 e = (i.uv - float2(.5, .30)) * float2(1.6, 3.6); float r = length(e), signe = (1. - Lis(abs(r - .44), .035, .06)) + (1. - Lis(abs(e.x - .10 * sin(e.y * 9.)), .02, .045)) * step(r, .44); signe *= Lis(b + g.b * .5, .30, .62);
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.42 + (b - .5) * .8 + g.b * .35 + trame)) * (1. - .55 * coule) * lerp(1., .40, Lis(i.uv.y + (b - .5) * .5, .62, 1.05)); s.albedo = lerp(s.albedo, s.albedo * .35, saturate(signe) * .8); s.smoothness = .12; lis = .16; lune = 1.; s.occlusion = i.c.g;
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.; float ombre, clair = 0.; [branch] if (lune > 0.) clair = lune * Clair(Trouee(i.ws));
                float mince = saturate(dot(-n, _MainLightPosition.xyz)) * (1. - .6 * coule) * .55;
                float3 f = float3(.62, .80, 1.) * (_Appoint.w * i.c.a * FORCE * lerp(1., .35, saturate((loin - 11.) / 14.))); s.emission = s.albedo * (LueurLave(i.ws, n) + f * saturate(dot(n, _Appoint.xyz))) + f * s.occlusion * s.smoothness * s.smoothness * .55 * pow(saturate(dot(n, normalize(_Appoint.xyz + v))), exp2(2. + 6. * s.smoothness));
                float3 c = Eclairage(k, s, false, clair, ombre); c += s.albedo * _MainLightColor.rgb * clair * mince * ombre; c = Doux(c + Lisere(n, v, ombre) * lerp(.22, 1., lune) * lis * s.occlusion);
                float2 a = normalize(-v.xz), m = normalize(_MainLightPosition.xz); c = lerp(BRUME_NUIT * (.70 + .77 * pow(saturate(dot(a, m) * .5 + .5), 5.)), c, exp(-max(loin - 14., 0.) * .006));       // the air between: the mist stops at 9 m, the gate does not. Horizon of Ciel.hlsl without its noise
            #if defined(_P_FONDU)
                c = Partir(c, i.ws);
            #endif
                return float4(c, 1.);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "ShadowCaster" }  ColorMask 0  Cull Off
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            V vs(A i) { V o = Sommet(i); o.cs = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.ws, o.n, _LightDirection))); return o; }
            float4 fs(V i) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R  Cull Off
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { Fondre(i.cs, i.ws); return i.cs.z; }
            ENDHLSL
        }
    }
}
