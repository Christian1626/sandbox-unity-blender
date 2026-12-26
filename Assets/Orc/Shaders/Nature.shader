// Dead trees (_N_ARBRE) and rocks of the arena. Nothing is cut out: a pixel that may be dropped hides nothing on this graphics card, and every layer behind it gets lit. Far trees thin out to nothing instead.
// _N_FONDU: the one tree standing between the camera and the orc, for as long as it does.
Shader "Orc/Nature"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Grain ("Grain de roche : pente (RG), clarte (B), rugosite (A)", 2D) = "grey" {}
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        HLSLINCLUDE
        #pragma target 4.5
        #pragma multi_compile_local _ _N_ARBRE _N_OISEAU _N_GRAVIER
        #pragma multi_compile_local_fragment _ _N_FONDU
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Sillon.hlsl"
        #include "Vent.hlsl"
        TEXTURE2D(_Grain); SAMPLER(sampler_Grain); float _Fondu01; float4 _Vol, _Centre;                                          // _Vol, crows: beat of the wings, how wide, 1 when folded
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 u0 : TEXCOORD0; float4 u1 : TEXCOORD1;
        #if defined(_N_GRAVIER)
            uint id : SV_InstanceID;
        #endif
        };      // tree: turn, metres along, radius, suppleness; from the heart of the branch, which branch. rock: wear of the edges
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 m : TEXCOORD2; float3 obj : TEXCOORD3; float haut : TEXCOORD4; };
        V Sommet(A i)
        {
        #if defined(_N_OISEAU)
            // a wing has two bones, the hand comes late; folded, it lies along the body
            [branch] if (i.u0.x != 0.)
            {
                float c = sign(i.u0.x), u = abs(i.u0.x), a = _Vol.y * sin(_Vol.x) + .10, b = a * .6 + _Vol.y * .85 * sin(_Vol.x - 1.2 - u * .6), l = abs(i.pos.x) - .035, l1 = min(l, .20), sa, ca, sb, cb; sincos(a, sa, ca); sincos(b, sb, cb); float bout = step(.20, l);
                i.pos.xyz = lerp(float3(c * (.035 + ca * l1 + cb * (l - l1)), i.pos.y + sa * l1 + sb * (l - l1), i.pos.z), float3(c * (.066 - .050 * u), .030 + i.pos.z * .42 * (1. - .6 * u), .075 - u * .36), _Vol.z); i.n = normalize(lerp(float3(-c * lerp(sa, sb, bout), lerp(ca, cb, bout), 0.) * i.n.y, float3(c, .35, 0.) * i.n.y, _Vol.z));
            }
        #endif
        #if defined(_N_GRAVIER)
            // gravel: by handfuls round a bigger stone, sunk in the floor, thrown up by the blast; none in the lake of act 1
            V z = (V)0; z.cs = float4(0, 0, -10, 1); float3 h = Hash3(i.id + 300u), g = Hash3(i.id + 70001u), tas = Hash3(i.id / 9u + 12000u); bool gros = i.id % 9u == 0u; float2 e = h.xy * 2. - 1., p = Replier(tas.xy * _Centre.z + e * abs(e) * lerp(.35, 1.9, tas.z), _Centre.xy, _Centre.z); float bord = max(abs(p.x - _Centre.x), abs(p.y - _Centre.y)) / _Centre.z, t = (gros ? lerp(.045, .105, g.x * g.x) : lerp(.010, .038, g.x * g.x)) * (1. - Lis(bord, .40, .49)); float4 lieu = ActeSol(p); [branch] if (t < .002 || lieu.r > .35 || ActeVide(lieu) > .1) return z; t *= Intact(p); [branch] if (t < .002) return z;
            float so = length(Souffle(p)) * lerp(.25, 1.1, g.y), s, c; float3 q = i.pos.xyz * (1. + .55 * LIRE(i.pos.xyz * 1.7 + g * 13., 0).x) * float3(1., lerp(.50, .85, g.z), lerp(.65, 1., h.z)), m = normalize(i.n / float3(1., .65, .8)); sincos(h.z * 40. + so * 9., s, c); q.xz = float2(c * q.x - s * q.z, s * q.x + c * q.z); m.xz = float2(c * m.x - s * m.z, s * m.x + c * m.z); sincos(so * 7. * (g.x - .5), s, c); q.xy = float2(c * q.x - s * q.y, s * q.x + c * q.y); m.xy = float2(c * m.x - s * m.y, s * m.x + c * m.y);
            z.ws = float3(p.x, t * .22 + so * so * .9, p.y) + q * t; z.n = m; z.m = float4(g, q.y); z.obj = q * t + h; z.haut = z.ws.y; z.cs = TransformWorldToHClip(z.ws); return z;
        #else
            V o; o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.m = i.u0; o.obj = i.pos.xyz; o.haut = o.ws.y;
        #if defined(_N_ARBRE)
            float3 r = mul((float3x3)UNITY_MATRIX_M, i.u1.xyz), c = o.ws - r; float d = distance(_WorldSpaceCameraPos, c), px = d * 2. / (UNITY_MATRIX_P._m11 * _ScreenParams.y) * (UNITY_MATRIX_P._m11 < 0. ? -1. : 1.), loin = 1. - Lis(distance(c.xz, _WorldSpaceCameraPos.xz), 36., 45.);
            o.ws = c + r * loin * clamp(px * .55 / max(length(r), 1e-4), 1., 2.6);                                  // a twig thinner than a pixel would twinkle
            float s = i.u0.w; float2 v = Vent(c + i.u1.w * 3.) * s * s * .55 + Souffle(c.xz) * s * .75; v += .035 * s * s * s * float2(sin(_Time.y * 5.3 + i.u1.w * 40. + c.y * 3.), cos(_Time.y * 4.7 + i.u1.w * 31. + c.x * 3.)); o.ws.xz += v; o.ws.y -= dot(v, v) * .3; o.obj = float3(i.u1.w, 0, 0);
        #endif
            o.cs = TransformWorldToHClip(o.ws); return o;
        #endif
        }
        void Fondre(float4 cs)
        {
        #if defined(_N_FONDU)
            clip(_Fondu01 - frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))));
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
            float3 Relief(float3 n, float3 ws, float h) { float3 dx = ddx(ws), dy = ddy(ws), rx = cross(dy, n), ry = cross(n, dx); float det = dot(dx, rx); return normalize(abs(det) * n - sign(det) * (ddx(h) * rx + ddy(h) * ry)); }      // same as in Solide.shader
            float4 Roche(float3 p, float3 n)
            {
                float3 w = pow(abs(n), 4.); w /= w.x + w.y + w.z; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.zy) * 2. - 1., b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xz) * 2. - 1., c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xy) * 2. - 1.;
                return float4(float3(0, a.g, a.r) * w.x + float3(b.r, 0, b.g) * w.y + float3(c.r, c.g, 0) * w.z, a.b * w.x + b.b * w.y + c.b * w.z);
            }
            float4 frag(V i) : SV_Target
            {
                Fondre(i.cs); float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n); SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.normalTS = float3(0, 0, 1); s.occlusion = 1.; float lis;
            #if defined(_N_ARBRE)
                // bark: long plates that part along the wood, twisted round the trunk; pale lichen on the side of the weather
                float g = i.obj.x * 37.; float3 q = float3(i.m.x * 16. + i.m.y * .35, i.m.y * 1.15, g); float l = Niveau(q); q.x += LIRE(float3(i.m.x * 16., i.m.y * 1.7, g + 5.), l).y * .9;
                float cote = abs(LIRE(q, l).x) + .5 * abs(LIRE(q * float3(2, 2.2, 1), l + 1.).y), fente = Lis(cote, .03, .34), fin = LIRE(q * float3(4, 3, 1), l + 2.).z, gros = saturate(i.m.z / .10);
                float lich = Lis(LIRE(i.ws * 1.9, Niveau(i.ws * 1.9)).w + dot(n.xz, -VENT_DIR) * .30 + .14 * fin, .10, .42) * fente;
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(fente * .72 + fin * .30 + .08)); s.albedo = lerp(s.albedo, float3(.160, .172, .165), lich * .55) * lerp(.35, 1., Lis(i.haut, -.05, .9)); s.occlusion = lerp(1., lerp(.35, 1., fente), gros); s.smoothness = .16;
                n = Relief(n, i.ws, (fente * .030 + fin * .006) * gros * (1. - Lis(l, -.9, 1.3))); lis = .50;
            #elif defined(_N_GRAVIER)
                float3 taille = normalize(cross(ddy(i.ws), ddx(i.ws))); n = normalize(lerp(n, dot(taille, v) < 0. ? -taille : taille, .75));                 // broken, not rolled by a river
                float b = LIRE(i.obj * 22., Niveau(i.obj * 22.)).x; s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(i.m.x * .55 + .30 + b * .55)) * lerp(float3(1., .96, .90), float3(.90, .97, 1.06), i.m.y); s.occlusion = lerp(.25, 1., Lis(i.m.w, -.35, .35)); s.smoothness = .22; lis = .07;
            #elif defined(_N_OISEAU)
                s.albedo = float3(.007, .0075, .010); s.smoothness = .20; s.occlusion = .5; lis = .03;          // black even in the full moon, or it turns into a dove
            #else
                // rock: broad planes from the mesh, scanned grain at two scales, worn pale edges, moss where the rain stays, wet foot. The rocks are flattened: each axis has its own scale, or the grain would stretch into hair
                float3 ax = UNITY_MATRIX_M._m00_m10_m20, ay = UNITY_MATRIX_M._m01_m11_m21, az = UNITY_MATRIX_M._m02_m12_m22, ech = float3(length(ax), length(ay), length(az)); float3x3 tour = float3x3(ax / ech.x, ay / ech.y, az / ech.z); float3 p = i.obj * ech, no = mul(tour, n); float4 r1 = Roche(p * .55, no), r2 = Roche(p * 2.3 + .37, no); no = normalize(no + r1.xyz * .85 + r2.xyz * .55); n = mul(no, tour);
                float k1 = r1.w * .7 + r2.w * .5, b = Bruit(p, 1.6, 4, .6), use = Lis(i.m.x + k1 * .30, .16, .62), creux = Lis(-i.m.x - k1 * .18, .05, .55), mousse = Lis(n.y + (b - .5) * 1.7 - use * .35 + creux * .3, .62, .98), pied = Lis(i.haut + (b - .5) * .3, -.05, .42);
                s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(b * .8 + k1 * .55)) * max(.3, 1. + k1 * .9); s.albedo = lerp(s.albedo, float3(.215, .222, .232), use * .55); s.albedo = lerp(s.albedo, lerp(float3(.018, .024, .014), float3(.075, .088, .046), saturate(.5 + r2.w)), mousse * .80) * lerp(.62, 1., pied);
                s.occlusion = (1. - .55 * creux) * saturate(1. + min(k1, 0.) * .6) * lerp(.65, 1., pied); s.smoothness = lerp(.62, .24, pied) * (1. - .6 * mousse); lis = .40;
            #endif
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.; float ombre;
                s.emission = s.albedo * LueurLave(i.ws, n); float3 c = Eclairage(k, s, false, Clair(Trouee(i.ws)), ombre); return float4(Doux(c + Lisere(n, v, ombre) * lis * s.occlusion), 1.);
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
            float4 fd(V i) : SV_Target { Fondre(i.cs); return i.cs.z; }
            ENDHLSL
        }
    }
}
