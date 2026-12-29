// Bones of the ossuary and shed antlers of the river of wood, act 1. Default: bone with its place on the texture; _O_RAMURE: the same, thousands of times, see Acte1_Ramures.cs; _O_BLOC: carved bone, wrapped from three sides; _O_TERRE: the earth and the rocks that hold them; _O_PEAU: dry torn skin.
// Vertex colour, baked by blender/acte1_os/scripts/outils.py: wear (.5 none, above: worn edge, below: hollow), sky seen, which piece, share of the fill light that gets there. uv2: share of the moon, used where the real shadows stop; age: 0 clean, 1 earth and moss (ground: 1 on rock).
// Same light as Orc/Porte: moon behind, soft cool fill _Appoint from Porte.cs. _P_FONDU, _Fondu01: a rib between the camera and the orc.
Shader "Orc/Acte1 Os"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Grain ("Grain : pente (RG), clarte (B), creux ou rugosite (A)", 2D) = "grey" {}
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)  _Mousse ("Mousse", Range(0, 1)) = 1  _Fin ("Grain fin", Range(0, 1)) = 1  [HideInInspector] _Cull ("Faces", Float) = 2
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        HLSLINCLUDE
        #pragma target 4.5
        #pragma multi_compile_local_fragment _ _O_BLOC _O_TERRE _O_PEAU
        #pragma multi_compile_local_fragment _ _P_FONDU
        #pragma shader_feature_local _O_RAMURE
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Sillon.hlsl"
        #include "Vent.hlsl"
        TEXTURE2D(_Grain); SAMPLER(sampler_Grain); float _Fondu01, _Mousse, _Fin; float4 _Appoint;
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 c : COLOR; float2 uv : TEXCOORD0; float2 u2 : TEXCOORD1; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float3 obj : TEXCOORD3; float3 no : TEXCOORD4; float4 uv : TEXCOORD5; };
    #if defined(_O_RAMURE)
        struct Brin { float4 p, q; float ton, haut, forme, vide; }; StructuredBuffer<Brin> _Brins; StructuredBuffer<uint> _Vus; int _Debut;      // place, size; turn; tone, top of the heap above the floor there
        float3 Tourner(float4 q, float3 v) { return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
        V Sommet(A i, uint id : SV_InstanceID)
        {
            Brin b = _Brins[_Vus[_Debut + id]]; float3 l = Tourner(b.q, float3(0, 0, b.p.w)), p = b.p.xyz + Tourner(b.q, i.pos.xyz) * b.p.w * (1. - Lis(distance(b.p.xyz, _WorldSpaceCameraPos), 50., 61.)); V o; o.obj = i.pos.xyz; o.no = i.n; o.n = Tourner(b.q, i.n);
            // under the others it is dark: neither sky, nor fill, nor moon
            float jour = 1. - Lis(b.haut - p.y, -.04, .30); o.c = float4(i.c.r, lerp(.10, 1., jour), saturate(b.ton + (i.c.b - .5) * .2), lerp(.05, 1., jour)); o.uv = float4(i.uv, lerp(.08, 1., jour), i.u2.y * .5);
            // whole antlers go down under his feet, are pushed by the blast, sink where the floor is open
            float2 e = _OrcVue.xz - b.p.xz, m = b.p.xz + l.xz * .5; float foule = _OrcVue.w * (1. - Lis(length(e - l.xz * saturate(dot(e, l.xz) / max(dot(l.xz, l.xz), 1e-3))) / _OrcT, .45, 1.35)); p.y *= 1. - .78 * foule; float2 so = Souffle(m); p.xz += so * .30; p.y += min(length(so), 1.) * .22 - 1.2 * (1. - Intact(m));
            o.ws = p; o.cs = TransformWorldToHClip(p); return o;
        }
    #else
        V Sommet(A i) { V o; o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.obj = i.pos.xyz; o.no = i.n; o.uv = float4(i.uv, i.u2); o.cs = TransformWorldToHClip(o.ws); return o; }
    #endif
        void Fondre(float4 cs, float3 ws)
        {
        #if defined(_P_FONDU)
            float vu = _Fondu01 * (1. - Lis(distance(ws.xz, _WorldSpaceCameraPos.xz), 86., 88.));
            // a root that holds the mouth, _Fondu01 at 2, is always there, like a heart in Acte1_Bois.shader: only what touches the lens goes, and a soft window in front of him when he stands behind it
            if (_Fondu01 > 1.5) { float3 r = ws - _WorldSpaceCameraPos, o = _OrcVue.xyz - _WorldSpaceCameraPos; float d = length(r), loin = dot(o, r / d); o -= r / d * loin; o.y *= .62; vu = Lis(d, .7, 1.3) * (1. - .94 * (1. - Lis(length(o) / _OrcT, .7, 1.4)) * Lis(loin - d, .25, .6)); }
            clip(vu - frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))));
        #endif
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }  Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            /// The grain wrapped from three sides, along z for bones (their length): xyz slope, a how light, hollow apart.
            float4 Enrobe(float3 p, float3 n, out float creux)
            {
                float3 w = pow(abs(n), 4.); w /= w.x + w.y + w.z; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.yz), b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xz), c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xy); creux = a.a * w.x + b.a * w.y + c.a * w.z; float2 q = a.rg * 2. - 1., r = b.rg * 2. - 1., s = c.rg * 2. - 1.;
                return float4(float3(0, q.x, q.y) * w.x + float3(r.x, 0, r.y) * w.y + float3(s.x, s.y, 0) * w.z, (a.b * w.x + b.b * w.y + c.b * w.z) * 2. - 1.);
            }
            float4 frag(V i, bool face : SV_IsFrontFace) : SV_Target
            {
                Fondre(i.cs, i.ws); float3 v = _WorldSpaceCameraPos - i.ws; float loin = length(v); v /= loin; float3 no = normalize(i.no + float3(0, 1e-3, 0)), p = i.obj, n; SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.normalTS = float3(0, 0, 1); float lis, use = i.c.r - .5, id = i.c.b, age = i.uv.w, creux, b, gros;
            #if defined(_O_RAMURE)
                b = frac(id * 13.7); gros = frac(id * 5.3);                               // one antler, one stain: the noise is dear, and nobody sees it on something this thin
            #else
                b = Bruit(i.ws, .85, 3, .6);
            #endif
            #if defined(_O_TERRE)
                // earth that has crept up the bones; where age is 1, dark rock with worn edges; where it is .25, blades of dead grass
                float roc = Lis(age, .4, .6), r_; float3 plat = normalize(cross(ddy(i.ws), ddx(i.ws))); plat *= sign(dot(plat, v)); no = normalize(lerp(no, TransformWorldToObjectNormal(plat), roc * .75)); float4 r1 = Enrobe(p * lerp(.55, .38, roc) + id * 3., no, r_), r2 = Enrobe(p * 2.1 + id * 5., no, r_); float k1 = r1.w * .65 + r2.w * .55; no = normalize(no + r1.xyz * lerp(.75, 1.0, roc) + r2.xyz * .6); n = normalize(TransformObjectToWorldNormal(no));
                float mousse = Lis(n.y + (b - .5) * 1.5 - .1, .55, .98) * _Mousse, pied = Lis(i.ws.y + (b - .5) * .3, -.05, .5); float3 terre = lerp(float3(.0105, .0100, .0098), float3(.046, .041, .034), saturate(b * .7 + k1 * .8 + .1)), pierre = lerp(_C1.rgb, _C2.rgb, saturate(b * .55 + (id - .5) * .5 + k1 * .6 + .1)); pierre = lerp(pierre, float3(.165, .172, .182), Lis(use + k1 * .25, .12, .5) * .45);
                s.albedo = lerp(terre, pierre, roc) * max(.35, 1. + k1 * .8); s.albedo = lerp(s.albedo, lerp(float3(.016, .021, .012), float3(.066, .072, .036), saturate(.5 + r2.w)), mousse * .65) * lerp(.65, 1., pied); s.smoothness = lerp(.50, .22, pied) * (1. - .6 * mousse); lis = lerp(.12, .36, roc);
                float paille = Lis(age, .12, .2) * (1. - Lis(age, .3, .38)); [branch] if (paille > .5) { n = normalize(TransformObjectToWorldNormal(i.no) * .4 + float3(0, 1, 0)); s.albedo = lerp(float3(.012, .011, .008), lerp(float3(.105, .088, .055), float3(.150, .140, .105), id), saturate(i.c.r * 1.1 - .1)); s.smoothness = .15; lis = .22; }
            #elif defined(_O_PEAU)
                float4 g = LIRE(float3(i.uv.xy * float2(3.1, 5.3), id * 9.), 0), g2 = LIRE(float3(i.uv.xy * float2(11., 3.), id * 5.), 0); if (!face) no = -no; n = normalize(TransformObjectToWorldNormal(normalize(no + (g.xyz * .5 + g2.xyz * .35)))); s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.42 + g.w * .55 + g2.x * .4 + use * .5)); s.smoothness = .34; lis = .35;
            #else
                // old bone: the scan of its cracks at two scales, stained in the hollows, bleached on the edges; earth at the foot, moss where the rain stays
                float4 g1, g2; float c1, c2;
              #if defined(_O_BLOC)
                g1 = Enrobe(p * .27 + id * 3., no, c1); g2 = Enrobe(p * .93 + id * 7., no, c2); no = normalize(no + g1.xyz * .95 + g2.xyz * .55); n = normalize(TransformObjectToWorldNormal(no));
              #else
                float2 u = i.uv.xy + id * float2(3.7, 9.1); g1 = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, u); g2 = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, u * float2(3., 2.7) + .37); c1 = g1.a; c2 = g2.a; float2 q = (g1.rg * 2. - 1.) + (g2.rg * 2. - 1.) * .5 * _Fin; float fin = 1. - Lis(loin, 14., 40.); q *= lerp(.45, 1., fin) * lerp(.35, 1., _Fin);       // _Fin 0: the painted bed under the antlers, felt as depth only
                // the way the texture runs, from how it moves across the screen
                float3 dx = ddx(i.ws), dy = ddy(i.ws), m = normalize(i.n); float2 tx = ddx(u), ty = ddy(u); float3 ry = cross(dy, m), rx = cross(m, dx), T = ry * tx.x + rx * ty.x, B = ry * tx.y + rx * ty.y; float e = rsqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); n = normalize(m - (T * q.x + B * q.y) * e * .85); g1.w = g1.b * 2. - 1.; g2.w = g2.b * 2. - 1.;
              #endif
                creux = lerp(1., c1, .85) * lerp(1., c2, .5 * _Fin); float ton;
              #if defined(_O_RAMURE)
                ton = saturate(.34 + use * (.5 + 1.5 * id) + g1.w * .60 + (id - .5) * .55);       // brown at the root, ivory at the points
              #else
                gros = Bruit(i.ws, .24, 3, .55); ton = saturate(.52 + use * 1.0 + g1.w * .55 + g2.w * .20 * _Fin + (id - .5) * .50 + (gros - .5) * .40);
              #endif
                s.albedo = lerp(_C1.rgb, _C2.rgb, ton) * lerp(.22, 1., creux); s.albedo *= lerp(float3(1.07, 1., .90), float3(.94, 1., 1.05), saturate(id * 1.2 - .1)) * lerp(.45, 1., i.c.g);
                float sale = Lis(age * .55 + (b - .5) * 1.3 + (.5 - creux) * .3 - use * .5, .30, .75), pied = 1. - Lis(i.ws.y + (b - .5) * 1.1, .0, .55 + .9 * age);
              #if defined(_O_RAMURE)
                pied = .35 * (1. - Lis(i.ws.y, .0, .09)); age *= .5; s.albedo *= lerp(.38, 1.06, Lis(id, .1, .62));      // those that fill the bed stay in the dark, points and all
              #endif
                s.albedo = lerp(s.albedo, s.albedo * float3(.52, .42, .31), sale * .75); s.albedo = lerp(s.albedo, float3(.020, .018, .015), pied * .70);
                float mousse = Lis(n.y * .50 + age * .40 + (gros - .5) * 2.6 + (b - .5) * .9 + g2.w * .25 - use * .3, .52, .80) * _Mousse; s.albedo = lerp(s.albedo, lerp(float3(.014, .020, .009), float3(.082, .098, .040), saturate(.5 + g2.w * 1.2 + (b - .5))), mousse * .88);
                s.smoothness = lerp(.18, .42, creux * saturate(.5 + use)) * (1. - .75 * mousse) * (1. - .5 * pied) * lerp(.4, 1., _Fin); lis = .46 * (1. - .6 * mousse) * lerp(.2, 1., _Fin);
            #endif
                s.occlusion = i.c.g; float cuite = lerp(1., i.uv.z, Lis(loin, 15., 22.)), ombre, clair = Clair(Trouee(i.ws)) * cuite;                                      // the real shadows stop at 24 m
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.;
                float3 f = float3(.62, .80, 1.) * (_Appoint.w * i.c.a); s.emission = s.albedo * (LueurLave(i.ws, n) + f * saturate(dot(n, _Appoint.xyz))) + f * s.occlusion * s.smoothness * s.smoothness * .55 * pow(saturate(dot(n, normalize(_Appoint.xyz + v))), exp2(2. + 6. * s.smoothness));
                float3 c = Eclairage(k, s, false, clair, ombre); ombre *= cuite; c = Doux(c + Lisere(n, v, ombre) * lis * s.occlusion);
                float2 a = normalize(-v.xz), mm = normalize(_MainLightPosition.xz); c = lerp(BRUME_NUIT * (.70 + .77 * pow(saturate(dot(a, mm) * .5 + .5), 5.)), c, exp(-max(loin - 14., 0.) * .014));       // the air between, same as Orc/Porte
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
            
          #if defined(_O_RAMURE)
            V vs(A i, uint id : SV_InstanceID) { V o = Sommet(i, id);
          #else
            V vs(A i) { V o = Sommet(i);
          #endif
            o.cs = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.ws, o.n, _LightDirection))); return o; }
            float4 fs(V i) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R  Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { Fondre(i.cs, i.ws); return i.cs.z; }
            ENDHLSL
        }
    }
}
