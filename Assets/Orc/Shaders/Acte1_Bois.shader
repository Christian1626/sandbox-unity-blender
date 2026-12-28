// Old wood of act 1: the gorge of roots, the edge of the road, the roots sown around the gorge. Default: bark, along the strands; _P_PIERRE: stones and torn earth.
// Vertex colour, baked by blender/acte1_bois/scripts: wear (.5 none, above: crest or torn wood, below: hollow), sky seen, which strand, share of the fill light that gets there. uv: place on the scanned bark, y along the strand. uv2: x how burnt (bark) or how much earth (stone), y share of the moon, only read where the game draws no more shadows.
// _B_PALE: the roots that close the way out of the lake: bare, almost white, lit by the seal they hold; _B_TRANCHE: the same once he has cut them, see Acte1_Coupe.hlsl.
// _B_COEUR: the hearts that feed those roots, see Coeur.cs and coeur.py. uv2 x: 2 the muscle, whose plates and cracks are in _CoeurPeau (slope, light, hollow); 0 to 1 how much light shows through; -1 the face of a cut. Cold light beats in the cracks (_Sceau: middle of the heart, strength) and runs away in the hollows of the roots.
// Light, mist and fill (_Appoint, set by Porte.cs) as in Porte.shader. _P_FONDU, _Fondu01: a piece between the camera and the orc, or one about to be out of reach of the camera, at 90 m.
Shader "Orc/Acte1_Bois"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Grain ("Grain : pente (RG), clarte (B), rugosite (A)", 2D) = "grey" {}
        [NoScaleOffset] _CoeurPeau ("Coeur : pente (RG), lueur (B), creux (A)", 2D) = "black" {}
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        HLSLINCLUDE
        #pragma target 4.5
        #pragma multi_compile_local_fragment _ _P_PIERRE
        #pragma multi_compile_local_fragment _ _P_FONDU
        #pragma shader_feature_local _ _B_PALE _B_TRANCHE
        #pragma shader_feature_local _ _B_COEUR
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Sillon.hlsl"
        #include "Acte1_Coupe.hlsl"
        float4 _Sceau; float _SceauPlein;                                         // in front of the seal, in the world, and how much it lights; 1 once he is tall enough to cut
        TEXTURE2D(_Grain); SAMPLER(sampler_Grain); TEXTURE2D(_CoeurPeau); SAMPLER(sampler_CoeurPeau); float _Fondu01; float4 _Appoint;
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 t : TANGENT; float4 c : COLOR; float2 uv : TEXCOORD0; float2 w : TEXCOORD1; float2 u3 : TEXCOORD2; float2 u4 : TEXCOORD3; float2 u5 : TEXCOORD4; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float4 t : TEXCOORD3; float4 uv : TEXCOORD4;
        #if defined(_B_TRANCHE)
            float3 obj : TEXCOORD5;
        #endif
        #if defined(_B_COEUR)
            float2 nu : TEXCOORD6;                                               // bark torn off: above 0; since when
        #endif
        };
        V Sommet(A i)
        {
            V o;
        #if defined(_B_COEUR)
            Pendre(i.pos.xyz, i.n, i.u3, i.u4, i.u5); o.nu = float2(-1., 0.); if (i.w.x > 1.5) o.nu = Ecorcher(i.pos.xyz, i.u5);
        #endif
        #if defined(_B_TRANCHE)
            o.obj = i.pos.xyz; Choir(i.pos.xyz, i.n, i.u3, i.u4);
        #endif
            o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.t = float4(TransformObjectToWorldDir(i.t.xyz), i.t.w * GetOddNegativeScale()); o.c = i.c; o.uv = float4(i.uv, i.w); o.cs = TransformWorldToHClip(o.ws); return o;
        }
    #if defined(_B_COEUR)
        float4 _OrcVue;                                                             // his chest, a global
    #endif
        void Fondre(float4 cs, float3 ws)
        {
        #if defined(_P_FONDU) && defined(_B_COEUR)
            // a heart is always there: only what touches the lens goes, and a soft window in front of him when he stands behind it
            float3 r = ws - _WorldSpaceCameraPos, o = _OrcVue.xyz - _WorldSpaceCameraPos; float d = length(r), loin = dot(o, r / d); o -= r / d * loin; o.y *= .62; clip(_Fondu01 * Lis(d, .7, 1.3) * (1. - .94 * (1. - Lis(length(o) / _OrcT, .55, 1.15)) * Lis(loin - d, .25, .6)) - frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))));
        #elif defined(_P_FONDU)
            clip(_Fondu01 * (1. - Lis(distance(ws.xz, _WorldSpaceCameraPos.xz), 86., 88.)) - frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))));
        #endif
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            float4 Roche(float3 p, float3 n)                                      // same as in Nature.shader
            {
                float3 w = pow(abs(n), 4.); w /= w.x + w.y + w.z; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.zy) * 2. - 1., b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xz) * 2. - 1., c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xy) * 2. - 1.;
                return float4(float3(0, a.g, a.r) * w.x + float3(b.r, 0, b.g) * w.y + float3(c.r, c.g, 0) * w.z, a.b * w.x + b.b * w.y + c.b * w.z);
            }
            float4 frag(V i) : SV_Target
            {
                Fondre(i.cs, i.ws); float3 v = _WorldSpaceCameraPos - i.ws; float loin = length(v); v /= loin; float3 n0 = normalize(i.n), n = n0; SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.normalTS = float3(0, 0, 1); float lis, use = i.c.r - .5, id = i.c.b, b = Bruit(i.ws, .62, 3, .6);
            #if defined(_P_PIERRE)
                // stone as in Nature.shader; earth: darker, crumbly, with small stones that show through
                float terre = i.uv.z; float4 r1 = Roche(i.ws * lerp(.55, .8, terre) + id * 7.3, n0), r2 = Roche(i.ws * lerp(2.3, 3.4, terre) + id * 3.1, n0); n = normalize(n0 + r1.xyz * .85 + r2.xyz * .6); float k1 = r1.w * .7 + r2.w * .5, arete = Lis(use + k1 * .25, .08, .40) * (1. - terre), mousse = Lis(n.y + (b - .5) * 1.7 - arete * .35, .62, .98) * lerp(1., .55, terre), pied = Lis(i.ws.y + (b - .5) * .4, -.05, .5);
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(b * .8 + k1 * .55 + (id - .5) * .3 * (1. - terre))) * max(.3, 1. + k1 * .9); s.albedo = lerp(s.albedo, float3(.205, .212, .222), arete * .5); s.albedo = lerp(s.albedo, lerp(float3(.013, .011, .010), float3(.058, .049, .042), saturate(b * .7 + k1 * 1.2 + use * .4)), terre);
                s.albedo = lerp(s.albedo, lerp(float3(.018, .024, .014), float3(.072, .085, .046), saturate(.5 + r2.w)), mousse * .8) * lerp(.62, 1., pied); s.smoothness = lerp(.55, .22, pied) * (1. - .6 * mousse) * lerp(1., .55, terre); s.occlusion = i.c.g; lis = lerp(.40, .16, terre);
            #else
                // bark: the scan runs along the strand and turns with it; a second reading, three times wider, hides that it repeats
            #if defined(_B_COEUR)
                float quoi = i.uv.z, muscle = step(1.5, quoi); float4 co = SAMPLE_TEXTURE2D(_CoeurPeau, sampler_CoeurPeau, i.uv.xy) * muscle; i.uv.z = 0.; i.uv.xy *= lerp(1., float2(4., 2.), muscle);
            #endif
                float4 g = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, i.uv.xy) * 2. - 1., h = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, i.uv.xy * float2(1., .37) + id * 7.1) * 2. - 1.; float2 p = g.rg * 1.15 + h.rg * .55;
            #if defined(_B_COEUR)
                p += (co.rg * 2. - muscle) * 1.35;
            #endif
                float3 T = normalize(i.t.xyz - n0 * dot(i.t.xyz, n0)), B = cross(n0, T) * i.t.w; n = normalize(n0 + T * p.x + B * p.y);
                float k = g.b * .65 + h.b * .5, brule = Lis(i.uv.z + (b - .5) * .5 + g.b * .25, .22, .62), chair = Lis(i.c.r, .84, .95), pied = Lis(i.ws.y + (b - .5) * .7, -.05, .75), mousse = Lis(n0.y * .75 + n.y * .35 + (b - .5) * 1.35 - use * .25, .42, .92) * (1. - brule) * (1. - chair);
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.30 + k * .85 + use * .95 + (id - .5) * .28 + (b - .5) * .45)); float lich = Lis(b + h.b * .35 + use * .3, .66, .92) * (1. - mousse); s.albedo = lerp(s.albedo, float3(.135, .146, .140), lich * .42);
                s.albedo = lerp(s.albedo, float3(.150, .118, .088) * (.62 + .55 * saturate(.5 + g.b)), chair * .8);
                // burnt: black, split in small tiles, silky on the ridges
                float3 q = float3(i.uv.x * 9., i.uv.y * 11., id * 40.); float l = Niveau(q), tuile = Lis(abs(LIRE(q * .55, l).x), .012, .11); s.albedo = lerp(s.albedo, lerp(float3(.0035, .0035, .0042), float3(.019, .0185, .020), saturate(.35 + use + k * .5) * tuile), brule);
                s.albedo = lerp(s.albedo, lerp(float3(.014, .020, .010), float3(.062, .080, .038), saturate(.45 + g.b * .6 + (b - .5))), mousse * .85) * lerp(.55, 1., pied);
                s.occlusion = i.c.g * saturate(1. + min(k, 0.) * .85) * lerp(1., lerp(.45, 1., tuile), brule); s.smoothness = lerp(lerp(.46, .24, pied) - g.a * .10, .40 * tuile + .08, brule) * (1. - .6 * mousse); lis = lerp(.42, .22, brule);
            #endif
            #if defined(_B_COEUR) && !defined(_P_PIERRE)
                // wet bark; the grain breaks the edge of the light, white only at the very bottom
                float lu = lerp(max(quoi, 0.), co.b, muscle), dl = distance(_Sceau.xyz, i.ws), creux = Lis(use + k * .35, .02, -.34) * (1. - muscle); lu = saturate(lu + (k * .34 + (b - .5) * .30) * Lis(lu, .05, .5)); s.albedo *= (1. - .7 * co.a) * lerp(1., 2.1, muscle); s.occlusion *= 1. - .6 * co.a; s.smoothness = lerp(s.smoothness, .50 - g.a * .16 + k * .10, muscle);
                s.emission = _Sceau.w * (float3(.030, .74, .55) * (.34 * lu * lu + 2.3 * Lis(lu, .52, .92)) + float3(.70, 1., .92) * 2.6 * Lis(lu, .80, 1.) + float3(.030, .74, .55) * creux * exp(-dl * .75) * (.05 + 1.3 * pow(.5 + .5 * sin(dl * 3.1 - _Time.y * 3.2), 6.)) + step(quoi, -.5) * lerp(float3(.03, .74, .55), float3(.70, 1., .92), exp(-dl * 5.)) * 1.8 * exp(-dl * 1.3));
                // where the bark is gone: raw wet wood, its fibres full of light; the edges still hot from the blade
                { float nu = Lis(i.nu.x, 0., .012), fibre = saturate(.42 + k * 1.1 + (b - .5) * .7), chaud = nu * exp(-i.nu.y * 1.5); s.albedo = lerp(s.albedo, float3(.36, .21, .12) * (.35 + .8 * fibre), nu); s.smoothness = lerp(s.smoothness, .60, nu); s.emission = lerp(s.emission, _Sceau.w * (float3(.030, .74, .55) * (.10 + 1.5 * fibre * fibre) + float3(.70, 1., .92) * 1.6 * Lis(fibre, .72, 1.)), nu * .85) + Pal(.40 + .35 * co.a) * (chaud * (.25 + 2.6 * co.a)); }
            #elif (defined(_B_PALE) || defined(_B_TRANCHE)) && !defined(_P_PIERRE)
                // bare dead wood: no moss, no lichen, dark only in its hollows. Light runs in them, away from the seal, once it is full
                float creux = Lis(use + k * .35, .02, -.34); s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.50 + k * .55 + use * .95 + (id - .5) * .26 + (b - .5) * .55)) * lerp(.45, 1., pied) * (1. - .75 * creux); s.albedo = lerp(s.albedo, float3(.52, .47, .40) * (.70 + .5 * saturate(.5 + g.b)), chair); s.smoothness = .26 - g.a * .08; lis = .50;
                float3 vs = _Sceau.xyz - i.ws; float ds = length(vs); vs /= ds; s.emission = s.albedo * float3(.80, .87, 1.) * (_Sceau.w * saturate(dot(n, vs) * .75 + .25) / (.35 + ds * ds * .55)) * s.occlusion + float3(.62, .74, 1.) * (_SceauPlein * creux * exp(-ds * .55) * (.35 + 1.5 * pow(.5 + .5 * sin(ds * 2.6 - _Time.y * 3.4), 6.)));
            #endif
            #if defined(_B_TRANCHE) && !defined(_P_PIERRE)
                float reste = Reste(i.obj); clip(reste); float bord = 1. - Lis(reste, 0., .055), noir = 1. - Lis(reste, .05, .30), chaud = exp(-_CoupeT * 3.2), trait = abs(dot(i.obj, COUPE_N) - COUPE_K); s.albedo *= 1. - .80 * noir; 
            #if defined(_B_COEUR)
                static const float3 FEU0 = float3(.03, .74, .55), FEU1 = float3(.75, 1., .93);
            #else
                static const float3 FEU0 = float3(.30, .36, .95), FEU1 = float3(.90, .94, 1.);
            #endif
                s.emission = s.emission * (1. - .8 * noir) + lerp(FEU0, FEU1, bord) * (bord * 3.6) + float3(.26, .30, .42) * (.10 * noir * noir) + Pal(lerp(.40, .78, exp(-trait * 40.))) * (chaud * (exp(-trait * 55.) * 7. + exp(-trait * 11.) * (.5 + .8 * saturate(.5 + k)) * 1.1));      // hot from the blade first, then silver
            #endif
                { float3 nx = ddx(n), ny = ddy(n); float va = dot(nx, nx) + dot(ny, ny), ru = 1. - s.smoothness; ru *= ru; s.smoothness = 1. - sqrt(sqrt(saturate(ru * ru + min(va, .35)))); lis /= 1. + 12. * va; }      // relief smaller than a pixel: duller, or it twinkles
                InputData kd = (InputData)0; kd.positionWS = i.ws; kd.positionCS = i.cs; kd.normalWS = n; kd.viewDirectionWS = v; kd.shadowCoord = TransformWorldToShadowCoord(i.ws); kd.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); kd.bakedGI = SampleSH(n); kd.shadowMask = 1.; kd.preExposureMultiplier = 1.;
                float ombre, cuite = lerp(1., i.uv.w, Lis(loin, 16., 23.)); float3 f = float3(.62, .80, 1.) * (_Appoint.w * i.c.a); s.emission += s.albedo * (LueurLave(i.ws, n) + f * saturate(dot(n, _Appoint.xyz))) + f * s.occlusion * s.smoothness * s.smoothness * .55 * pow(saturate(dot(n, normalize(_Appoint.xyz + v))), exp2(2. + 6. * s.smoothness));
                float3 c = Eclairage(kd, s, false, cuite * Clair(Trouee(i.ws)), ombre); c = Doux(c + Lisere(n, v, ombre * cuite) * lis * s.occlusion);
                float2 a = normalize(-v.xz), m = normalize(_MainLightPosition.xz); c = lerp(BRUME_NUIT * (.70 + .77 * pow(saturate(dot(a, m) * .5 + .5), 5.)), c, exp(-max(loin - 14., 0.) * .014));       // the air between, as in Porte.shader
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
            float4 fs(V i) : SV_Target
            {
            #if defined(_B_TRANCHE)
                clip(Reste(i.obj));
            #endif
                return 0;
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target
            {
            #if defined(_B_TRANCHE)
                clip(Reste(i.obj));
            #endif
                Fondre(i.cs, i.ws); return i.cs.z;
            }
            ENDHLSL
        }
    }
}
