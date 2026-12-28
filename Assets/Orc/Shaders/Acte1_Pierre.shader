// Stone, iron and wood of act 1: the avenue of guards and the field of the vanquished. Same light and same vertex colours as Porte.shader, so that the last statues match the pillars of the forecourt.
// Default: old stone with lichen. _R_FER: iron that has slept in the rain. _R_BOIS: grey timber; its grain runs along uv1 (Lambert azimuthal, object space).
// _R_TAILLE: a texture baked by blender/acte1_pierre/scripts/jeu.py keeps the relief that the light mesh has lost: RG normal in the space of the object, B sky seen by the small forms, A wear. Pieces without a place in it have uv.x < 0.
// Share of the moon: uv.x without that texture, uv1.x with it. uv.y 1: earth.
// _P_FONDU: melts when it stands between the camera and the orc, and at 90 m, like the gate.
Shader "Orc/Acte1_Pierre"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Grain ("Grain : pente (RG), clarte (B), rugosite (A)", 2D) = "grey" {}
        [NoScaleOffset] _Relief ("Relief cuit", 2D) = "grey" {}
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        HLSLINCLUDE
        #pragma target 4.5
        #pragma multi_compile_local_fragment _ _R_FER _R_BOIS
        #pragma multi_compile_local_fragment _ _R_TAILLE
        #pragma multi_compile_local_fragment _ _P_FONDU
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Sillon.hlsl"
        #include "Acte1_Gouffre.hlsl"
        TEXTURE2D(_Grain); SAMPLER(sampler_Grain); TEXTURE2D(_Relief); SAMPLER(sampler_Relief); float _Fondu01; float4 _Appoint;
        #define _Lichen _C1.w
        #define _Grossier _C2.w
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 c : COLOR; float2 uv : TEXCOORD0; float2 g : TEXCOORD1; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float3 obj : TEXCOORD3; float3 no : TEXCOORD4; float2 uv : TEXCOORD5; float2 g : TEXCOORD6; };
        V Sommet(A i) { V o; o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.obj = i.pos.xyz; o.no = i.n; o.uv = i.uv; o.g = i.g; o.cs = TransformWorldToHClip(o.ws); return o; }
        void Fondre(float4 cs, float3 ws)
        {
        #if defined(_P_FONDU)
            clip(_Fondu01 * (1. - Lis(distance(ws.xz, _WorldSpaceCameraPos.xz), 86., 88.)) - frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))));
        #endif
            [branch] if (abs(ws.y) < .02 && ActeVide(ActeSol(ws.xz)) < .1) clip(ws.y - .009 * saturate((SAMPLE_TEXTURE2D_LOD(_Grain, sampler_Grain, ws.xz * .9, log2(max(distance(ws, _WorldSpaceCameraPos), 5.) * .2)).b - .5) * 2.5 + .5));      // the last two centimetres above the ground crumble into it: scraped stone and earth have no clean edge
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
            // FORCE: the fill light on what faces the player; .62 is the stone of the gate. LOIN: iron and wood are lit when he is near them and dark shapes against the mist beyond 25 m. AIR: how much of that mist they take
            #if defined(_R_FER) || defined(_R_BOIS)
            #define FORCE 1.1
            #define LOIN .30
            #define AIR .006
            #else
            #if defined(_R_TAILLE)
            #define FORCE 1.15                                                      // the guards look at him with the moon behind them: their faces have to be read
            #else
            #define FORCE .62
            #endif
            #define LOIN 1.
            #define AIR .014
            #endif
            float3 Azimut(float2 e) { e = e * 4. - 2.; float f = min(dot(e, e), 3.999); return float3(e.x * sqrt(1. - f * .25), 1. - f * .5, e.y * sqrt(1. - f * .25)); }
            float4 Roche(float3 p, float3 n)                                      // same as in Nature.shader
            {
                float3 w = pow(abs(n), 4.); w /= w.x + w.y + w.z; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.zy) * 2. - 1., b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xz) * 2. - 1., c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xy) * 2. - 1.;
                return float4(float3(0, a.g, a.r) * w.x + float3(b.r, 0, b.g) * w.y + float3(c.r, c.g, 0) * w.z, a.b * w.x + b.b * w.y + c.b * w.z);
            }
            float4 frag(V i) : SV_Target
            {
                Fondre(i.cs, i.ws); float3 v = _WorldSpaceCameraPos - i.ws; float loin = length(v); v /= loin; float3 no = normalize(i.no), p = i.obj + frac(UNITY_MATRIX_M._m03_m13_m23 * .137) * 9.; SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.normalTS = float3(0, 0, 1); float lis, lune = 0., use = i.c.r - .5, id = i.c.b;
                float3 plat = no; float fin = 1.;
            #if defined(_R_TAILLE)
                [branch] if (i.uv.x > -.5) { float4 r = SAMPLE_TEXTURE2D(_Relief, sampler_Relief, i.uv); no = Azimut(r.xy); fin = r.z; use = (r.w - .5) * 1.1; }
            #endif
            #if defined(_R_FER)
                // steel that was bright once: brown crust in the wide places and in the hollows, blue grey where the edge still shows; pitted. Brown, never orange
                float4 r1 = Roche(p * .55 + id * 3., plat), r2 = Roche(p * 2.3, plat); float k1 = r1.w * .6 + r2.w * .6, b = Bruit(p, .8, 3, .6), coule = Lis(LIRE(float3(p.x * 2.6, p.y * .16, p.z * 2.6), 0).x, .0, .32); no = normalize(no + r1.xyz * .55 + r2.xyz * .55);
                float croute = saturate(Lis(b + k1 * .45 - use * 1.6 + (1. - fin) * .5 + coule * .22, .40, .72)); s.albedo = lerp(lerp(_C1.rgb, _C2.rgb, saturate(.35 + use * 1.8 + k1 * .5)), lerp(float3(.034, .023, .018), float3(.150, .096, .068), saturate(.45 + r2.w * .8 + r1.w * .5)), croute) * lerp(.45, 1., fin); s.smoothness = lerp(saturate(.52 + use * .4 + k1 * .25), .20, croute); lis = .85; lune = 1.;
            #elif defined(_R_BOIS)
                // timber left outside for a hundred winters: silver on the worn edges, black in the cracks and at the foot
                float4 g = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, i.uv) * 2. - 1.; float3 fil = Azimut(i.g), tr = normalize(cross(plat, fil)); float b = Bruit(p, .7, 3, .6), pied = Lis(i.ws.y + (b - .5) * .9, -.05, .9);
                no = normalize(no + (tr * g.r + fil * g.g) * lerp(1.1, .25, saturate((loin - 6.) / 20.))); s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.34 + g.b * .80 + (id - .5) * .50 + (b - .5) * .6 + use * 1.2)) * lerp(.55, 1., pied);
                float vert = Lis(plat.y + (b - .5) * 1.4, .75, 1.1); s.albedo = lerp(s.albedo, float3(.030, .036, .020), vert * .55); s.smoothness = lerp(.48, .24, pied) - g.b * .10; lis = .34; lune = 1.;
            #else
                // stone of the gate, older: long dark runs of water, pale rounds of lichen, moss on what looks up and in the folds, a few cracks
                float4 r1 = Roche(p * .40 + id * 7.3, plat), r2 = Roche(p * 1.7 + id * 3.1, plat); float k1 = r1.w * .7 + r2.w * .5, b = Bruit(p, .55, 2, .6); float3 q = p * 1.1 + id * 5.; float l = Niveau(q); float4 z = LIRE(q, l);
                float fente = (1. - Lis(abs(z.x + .35 * LIRE(q * 3.1, l + 1.6).y), .004, .045)) * Lis(z.z, .02, .20) * (1. - Lis(l, 1.5, 3.)), coule = Lis(LIRE(float3(p.x * 1.9, p.y * .13, p.z * 1.9), 0).x + .4 * LIRE(float3(p.x * 6., p.y * .3, p.z * 6.), 0).y, .02, .34);
                float t = LIRE(p * .62 + 3.7, 0).x + .55 * LIRE(p * 2.3, 0).y, lichen = Lis(t + k1 * .35, .20, .36) * Lis(fin, .35, .8) * _Lichen;
                lune = saturate(i.uv.x < -.5 ? 1. : i.uv.x);
            #if defined(_R_TAILLE)
                lune = i.g.x; float terre = 0.;
            #else
                float terre = saturate(i.uv.y);
            #endif
                float arete = Lis(use + k1 * .22, .14, .42), mousse = Lis(no.y + (b - .5) * 1.5 - arete * .3 + (1. - fin) * .45, .62, 1.); no = normalize(no + r1.xyz * _Grossier + r2.xyz * .65); float pied = Lis(i.ws.y + (b - .5) * .8, -.05, 1.1);
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(b * .60 + (id - .5) * .75 + .06 + k1 * .60)) * max(.3, 1. + k1 * .9); s.albedo = lerp(s.albedo, float3(.205, .212, .222), arete * .38); s.albedo *= (1. - .55 * coule) * (1. - .75 * fente) * lerp(.60, 1., pied) * lerp(.40, 1., fin); s.albedo = lerp(s.albedo, float3(.215, .222, .215) * (.75 + r2.w), lichen * .62);
                s.albedo = lerp(s.albedo, lerp(float3(.018, .024, .014), float3(.070, .082, .044), saturate(.5 + r2.w)), mousse * .7); s.albedo = lerp(s.albedo, lerp(float3(.012, .008, .006), float3(.072, .043, .028), saturate(.35 + r2.w * .9 + use)), terre);      // terre: earth turned over not long ago
                s.smoothness = lerp(lerp(.55, .22 + .26 * coule, pied) * (1. - .6 * max(mousse, lichen)), .10, terre); lis = lerp(.40, .05, terre);
            #endif
                s.occlusion = i.c.g * lerp(.35, 1., fin); float3 n = normalize(TransformObjectToWorldNormal(no));
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.; float ombre, clair = 0.; [branch] if (lune > 0.) clair = lune * Clair(Trouee(i.ws));
                float3 f = float3(.62, .80, 1.) * (_Appoint.w * i.c.a * FORCE * lerp(1., LOIN, saturate((loin - 11.) / 14.))); s.emission = s.albedo * (LueurLave(i.ws, n) + f * saturate(dot(n, _Appoint.xyz))) + f * s.occlusion * s.smoothness * s.smoothness * .55 * pow(saturate(dot(n, normalize(_Appoint.xyz + v))), exp2(2. + 6. * s.smoothness));
                float3 c = Eclairage(k, s, false, clair, ombre); c = Doux(c + Lisere(n, v, ombre) * lerp(.22, 1., lune) * lis * lerp(1., LOIN, saturate((loin - 14.) / 20.)) * s.occlusion);        // far away the rim of a pole is thinner than a pixel: it would only dot its edges
                float2 a = normalize(-v.xz), m = normalize(_MainLightPosition.xz); c = lerp(BRUME_NUIT * (.70 + .77 * pow(saturate(dot(a, m) * .5 + .5), 5.)), c, exp(-max(loin - 14., 0.) * AIR));       // the air between: the mist stops at 9 m, the gate does not. Horizon of Ciel.hlsl without its noise
            #if defined(_P_FONDU)
                [branch] if (i.ws.y >= -.5) c = Partir(c, i.ws);
            #endif
                [branch] if (i.ws.y < -.5) c = PartirBas(Sombrer(c, i.ws), i.ws);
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
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { Fondre(i.cs, i.ws); return i.cs.z; }
            ENDHLSL
        }
    }
}
