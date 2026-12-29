// The gate of antlers, its rampart and the pillars of the forecourt. Default: cut stone; _P_CHENE: blackened oak; _P_FER: forged iron; _P_OS: skulls and antlers.
// Vertex colour, baked by blender/porte_ramures/scripts/porte.py: wear (.5 none, above: worn edge, below: hollow), sky seen, which piece, share of the fill light that gets there. uv: place on the scanned plank; for stone, x is the share of the moon, because the walls throw no shadow.
// The moon is behind: the face that looks at the player only has the night sky and a soft cool fill, _Appoint, set by Porte.cs.
// _Tranche: only what stands between these two heights is drawn, for the pillars that the guardian breaks; the inside is closed by painting the back faces as the break. Needs _P_FONDU.
// _P_FONDU: a pillar between the camera and the orc, or what stands so far that the mist takes it before the camera stops drawing, at 90 m.
Shader "Orc/Porte"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Grain ("Grain : pente (RG), clarte (B), rugosite (A)", 2D) = "grey" {}
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)  [Enum(UnityEngine.Rendering.CullMode)] _Face ("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        HLSLINCLUDE
        #pragma target 4.5
        #pragma multi_compile_local_fragment _ _P_CHENE _P_FER _P_OS
        #pragma multi_compile_local_fragment _ _P_FONDU
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Sillon.hlsl"
        TEXTURE2D(_Grain); SAMPLER(sampler_Grain); float _Fondu01; float4 _Appoint, _Tranche;
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 c : COLOR; float2 uv : TEXCOORD0; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float3 obj : TEXCOORD3; float3 no : TEXCOORD4; float2 uv : TEXCOORD5; };
        V Sommet(A i) { V o; o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.obj = i.pos.xyz; o.no = i.n; o.uv = i.uv; o.cs = TransformWorldToHClip(o.ws); return o; }
        void Fondre(float4 cs, float3 ws)
        {
        #if defined(_P_FONDU)
            clip(_Fondu01 * (1. - Lis(distance(ws.xz, _WorldSpaceCameraPos.xz), 86., 88.)) - frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))));
        #endif
        }
        /// Height of the break, uneven.
        float Cassure(float2 p) { return .16 * LIRE(float3(p * 1.3, 2.), 0).x + .05 * LIRE(float3(p * 5., 7.), 0).y; }
        void Trancher(float3 p)
        {
        #if defined(_P_FONDU)
            if (_Tranche.y > 0.) { float y = p.y - Cassure(p.xz); clip(min(y - _Tranche.x, _Tranche.y - y)); }
        #endif
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }  Cull [_Face]
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
        #if defined(_P_CHENE) || defined(_P_FER) || defined(_P_OS)
            #define FORCE 1.
        #else
            #define FORCE .62                                                      // the wall stays behind its gate
        #endif
            float4 Roche(float3 p, float3 n)                                      // same as in Nature.shader
            {
                float3 w = pow(abs(n), 4.); w /= w.x + w.y + w.z; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.zy) * 2. - 1., b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xz) * 2. - 1., c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xy) * 2. - 1.;
                return float4(float3(0, a.g, a.r) * w.x + float3(b.r, 0, b.g) * w.y + float3(c.r, c.g, 0) * w.z, a.b * w.x + b.b * w.y + c.b * w.z);
            }
            float4 frag(V i, bool devant : SV_IsFrontFace) : SV_Target
            {
                Fondre(i.cs, i.ws); Trancher(i.obj);
            #if defined(_P_FONDU)
                if (!devant) { float3 o = TransformWorldToObject(_WorldSpaceCameraPos), d = i.obj - o; float haut = d.y < 0. ? 1. : -1., y = haut > 0. ? _Tranche.y : _Tranche.x; i.obj = o + d * ((y - o.y) / d.y); float2 e = float2(.05, 0.); i.no = normalize(float3(Cassure(i.obj.xz - e.xy) - Cassure(i.obj.xz + e.xy), .10 * haut, Cassure(i.obj.xz - e.yx) - Cassure(i.obj.xz + e.yx)) * float3(haut, 1., haut)); i.ws = TransformObjectToWorld(i.obj); i.n = TransformObjectToWorldNormal(i.no); i.c = float4(.62, .9, i.c.b, 1.); }
            #endif
                float3 v = _WorldSpaceCameraPos - i.ws; float loin = length(v); v /= loin; float3 no = normalize(i.no), p = i.obj + frac(UNITY_MATRIX_M._m03_m13_m23 * .137) * 9.; SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.normalTS = float3(0, 0, 1); float lis, lune = 0., use = i.c.r - .5, id = i.c.b;
            #if defined(_P_CHENE)
                // oak black with age and smoke: the scan gives the fibre, the edges of the planks are a little paler, the foot is wet
                float4 g = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, i.uv) * 2. - 1.; float b = Bruit(p, .7, 3, .6), pied = Lis(i.ws.y + (b - .5) * 1.2, .1, 1.9);
                no = normalize(no + float3(-g.r, g.g, 0) * 1.25); s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.30 + g.b * .75 + (id - .5) * .55 + (b - .5) * .7 + use * 1.1)) * lerp(.55, 1., pied);
                s.smoothness = lerp(.50, .26, pied) - g.b * .10; lis = .30;
            #elif defined(_P_FER)
                float4 r1 = Roche(p * .9 + id * 3., no), r2 = Roche(p * 3.1, no); float k1 = r1.w * .6 + r2.w * .6; no = normalize(no + r1.xyz * .45 + r2.xyz * .40);        // pitted by the rain: the scanned grain again, tighter; dull brown bloom in the hollows, never orange
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.22 + use * 2.1 + k1 * .5)); s.albedo = lerp(s.albedo, float3(.030, .021, .017), Lis(-k1, -.02, .30) * .75); s.smoothness = saturate(.40 + use * .35 + k1 * .25); lis = .45;
            #elif defined(_P_OS)
                float3 q = p * float3(17., 9., 17.); float l = Niveau(q); float4 h = LIRE(q, l), t = LIRE(p * 1.9 + id * 9., 0); no = normalize(no + h.xyz * .22);
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.60 + use * .8 + h.w * .22 + t.x * .22 + (id - .5) * .30)) * lerp(.35, 1., i.c.g); s.smoothness = .30; lis = .45;
            #else
                // cut stone: each block takes its own piece of the scanned grain and its own tone; pale chipped edges, long dark runs of water, moss on what looks up, a few cracks
                float4 r1 = Roche(p * .40 + id * 7.3, no), r2 = Roche(p * 1.7 + id * 3.1, no); float k1 = r1.w * .7 + r2.w * .5, b = Bruit(p, .55, 2, .6); float3 q = p * 1.1 + id * 5.; float l = Niveau(q); float4 z = LIRE(q, l);
                float fente = (1. - Lis(abs(z.x + .35 * LIRE(q * 3.1, l + 1.6).y), .004, .045)) * Lis(z.z, .02, .20) * (1. - Lis(l, 1.5, 3.)), coule = Lis(LIRE(float3(p.x * 1.9, p.y * .13, p.z * 1.9), 0).x + .4 * LIRE(float3(p.x * 6., p.y * .3, p.z * 6.), 0).y, .02, .34);
                lune = i.uv.x; no = normalize(no + r1.xyz * 1.05 + r2.xyz * .65); float arete = Lis(use + k1 * .22, .14, .42), mousse = Lis(no.y + (b - .5) * 1.5 - arete * .3, .60, .98), pied = Lis(i.ws.y + (b - .5) * .8, -.05, 1.1);
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(b * .60 + (id - .5) * .75 + .06 + k1 * .60)) * max(.3, 1. + k1 * .9); s.albedo = lerp(s.albedo, float3(.205, .212, .222), arete * .38); s.albedo *= (1. - .50 * coule) * (1. - .75 * fente) * lerp(.60, 1., pied); s.albedo = lerp(s.albedo, lerp(float3(.018, .024, .014), float3(.070, .082, .044), saturate(.5 + r2.w)), mousse * .7);
                s.smoothness = lerp(.55, .22 + .26 * coule, pied) * (1. - .6 * mousse); lis = .40;
            #endif
                s.occlusion = i.c.g; float3 n = normalize(TransformObjectToWorldNormal(no));
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.; float ombre, clair = 0.; [branch] if (lune > 0.) clair = lune * Clair(Trouee(i.ws));
                float3 f = float3(.62, .80, 1.) * (_Appoint.w * i.c.a * FORCE); s.emission = s.albedo * (LueurLave(i.ws, n) + f * saturate(dot(n, _Appoint.xyz))) + f * s.occlusion * s.smoothness * s.smoothness * .55 * pow(saturate(dot(n, normalize(_Appoint.xyz + v))), exp2(2. + 6. * s.smoothness));
                float3 c = Eclairage(k, s, false, clair, ombre); c = Doux(c + Lisere(n, v, ombre) * lerp(.22, 1., lune) * lis * s.occlusion);
                float2 a = normalize(-v.xz), m = normalize(_MainLightPosition.xz); c = lerp(BRUME_NUIT * (.70 + .77 * pow(saturate(dot(a, m) * .5 + .5), 5.)), c, exp(-max(loin - 14., 0.) * .014));       // the air between: the mist stops at 9 m, the gate does not. Horizon of Ciel.hlsl without its noise
            #if defined(_P_FONDU)
                c = Partir(c, i.ws, 74.);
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
            float4 fs(V i) : SV_Target { Trancher(i.obj); return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R  Cull [_Face]
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { Fondre(i.cs, i.ws); Trancher(i.obj); return i.cs.z; }
            ENDHLSL
        }
    }
}
