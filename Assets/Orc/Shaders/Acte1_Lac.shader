// The drowned forest and the ash forest of act 1. Default: dead wood that stands in black water; _L_BRULE: charred wood under ash; _L_PIERRE: stone under ash, or wet stone when _Opacite is 0; _L_ECLAT: the shard of the Moon and its stones in the air; _L_HERBE: dry grass.
// Vertex colour, baked by blender/acte1_lac/scripts/lac.py: wear (.5 none, above: ridge, below: hollow; crystal: its number), sky seen, which piece (shard: share of the moon), share of the fill light. uv.x: bark, or height on the blade.
// The shard: uv is the place in its two textures, written by eclat.py. _Relief: RG normal in the space of the object, B sky seen by the small forms, A wear; _Braise: R light out of the cracks, traced, G old crust, B pale clasts. uv.x below zero: a crystal, uv.y how high on it. The other two uv, stones in the air: their centre and their number.
// The moon is ahead: what the player sees has the night sky, a soft cool fill, _Appoint, set by Porte.cs, and the light of the shard. _P_FONDU: between the camera and the orc, as in Porte.shader.
Shader "Orc/Acte1_Lac"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Grain ("Grain : pente (RG), clarte (B), rugosite ou hauteur (A)", 2D) = "grey" {}
        [NoScaleOffset] _Relief ("Eclat : relief cuit", 2D) = "grey" {}  [NoScaleOffset] _Braise ("Eclat : lumiere, croute, clastes", 2D) = "black" {}
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)  _Opacite ("Cendre posee (sinon mousse et eau)", Range(0, 1)) = 1  [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Faces cachees", Float) = 2
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        Cull [_Cull]
        HLSLINCLUDE
        #pragma target 4.5
        #pragma multi_compile_local _ _L_BRULE _L_PIERRE _L_ECLAT _L_HERBE
        #pragma multi_compile_local_fragment _ _P_FONDU
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Sillon.hlsl"
        #include "Vent.hlsl"
        #include "Acte1_Eclat.hlsl"
        TEXTURE2D(_Grain); SAMPLER(sampler_Grain); TEXTURE2D(_Relief); SAMPLER(sampler_Relief); TEXTURE2D(_Braise); float _Fondu01; float4 _Appoint;
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 c : COLOR; float2 uv : TEXCOORD0; float2 u1 : TEXCOORD1; float2 u2 : TEXCOORD2; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float3 obj : TEXCOORD3; float3 no : TEXCOORD4; float2 uv : TEXCOORD5; nointerpolation float4 tour : TEXCOORD6; };
        float3 Autour(float3 p, float3 k, float a) { float s, c; sincos(a, s, c); return p * c + cross(k, p) * s + k * dot(k, p) * (1. - c); }
        V Sommet(A i)
        {
            V o; o.c = i.c; o.uv = i.uv; o.obj = i.pos.xyz; o.no = i.n; o.tour = 0.;
        #if defined(_L_ECLAT)
            if (i.u2.y < 0.) o.tour.y = 1.;                                       // a stone that lies there
            else if (i.u2.y > 1.)                                                 // a chip: it leaves the ash, winds up round the shard and goes out
            {
                float h = frac(i.u2.y), v = frac(_Time.y * (.035 + .035 * frac(h * 53.1)) + h * 71.3), a = v * (1.6 + 2.2 * frac(h * 17.9)); float3 k = float3(i.u1.x, i.u2.x, i.u1.y); o.tour = float4(normalize(frac(h * float3(51., 97., 133.)) - .48), v * 24. + h * 40. + .01);
                i.pos.xyz = Autour(k, float3(0, 1, 0), a) * (1. - .28 * v) + Autour(i.pos.xyz - k, o.tour.xyz, o.tour.w) * Lis(v, 0., .10) * (1. - Lis(v, .72, 1.)) * 1.2 + float3(0., v * sqrt(v) * (3. + 5.5 * frac(h * 37.7)), 0.); i.n = Autour(i.n, o.tour.xyz, o.tour.w);
            }
            else if (i.u2.y > 0.)                                                 // each stone on itself, then all of them round the shard, some against the stream, a slow swell up and down
            {
                float3 k = float3(i.u1.x, i.u2.x, i.u1.y); float h = i.u2.y, t = _Time.y, a = t * .10 * (.55 + frac(h * 7.3)) * (frac(h * 3.1) < .3 ? -1. : 1.); o.tour = float4(normalize(frac(h * float3(5.1, 9.7, 13.3)) - .48), t * (.12 + .30 * frac(h * 11.7)) + h * 40.);
                i.pos.xyz = Autour(k, float3(0, 1, 0), a) + Autour(i.pos.xyz - k, o.tour.xyz, o.tour.w) + float3(0., .22 * sin(t * .5 + h * 40.), 0.); i.n = Autour(i.n, o.tour.xyz, o.tour.w);
            }
        #endif
            o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n);
        #if defined(_L_HERBE)
            o.ws.xz += (Vent(o.ws) * .34 + (distance(o.ws.xz, _BrumeSouffle.xy) < 60. ? Souffle(o.ws.xz) * .3 : 0.)) * i.uv.x * i.uv.x;
        #endif
            o.cs = TransformWorldToHClip(o.ws); return o;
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
            float3 Azimut(float2 e) { e = e * 4. - 2.; float f = min(dot(e, e), 3.999); return float3(e.x * sqrt(1. - f * .25), 1. - f * .5, e.y * sqrt(1. - f * .25)); }      // same as in Acte1_Pierre.shader
            float4 Ecorce(float3 p, float3 n, float2 e)                           // scanned bark on two faces, its slanted fibre set upright, longer than it is wide. e: metres per tile
            {
                float2 w = pow(abs(n.xz) + 1e-3, 4.); w /= w.x + w.y; float y = p.y / e.y; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, float2(p.z / e.x - .55 * y, y)) * 2. - 1., c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, float2(p.x / e.x + .37 - .55 * y, y)) * 2. - 1.;
                return float4(float3(0, (a.g - .55 * a.r) * .5, a.r) * w.x + float3(c.r, (c.g - .55 * c.r) * .5, 0) * w.y, a.b * w.x + c.b * w.y);
            }
            float4 frag(V i) : SV_Target
            {
                Fondre(i.cs, i.ws); float3 v = _WorldSpaceCameraPos - i.ws; float loin = length(v); v /= loin; float3 no = normalize(i.no), nw = normalize(i.n), p = i.obj + frac(UNITY_MATRIX_M._m03_m13_m23 * .137) * 9.; SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.normalTS = float3(0, 0, 1); float lis, propre = 0., use = i.c.r - .5, id = i.c.b, traverse = 0., cuite = -1., autour = 1.; s.occlusion = i.c.g;
            #if defined(_L_BRULE)
                // charcoal: black blocks parted by cracks that run along the wood, then across; a dull sheen on what stands out; ash on all that looks up, and blown against the foot
                float4 g = Ecorce(p, no, float2(.9, 1.9)); float3 q = float3(p.x * 6., p.y * 1.5, p.z * 6.); float l = Niveau(q); q.x += LIRE(q * .4, l).y * 1.5; float e1 = abs(LIRE(q, l).x), e2 = abs(LIRE(q * float3(.55, 3.1, .55) + 7., l + 1.).y), fente = (1. - Lis(min(e1, e2 + .02), .01, .10)) * (1. - Lis(l, .5, 2.6)), b = Bruit(p, .9, 2, .6);
                no = normalize(no + g.xyz * 1.5 + float3(e1, 0, e2) * .5 * fente); float haut = normalize(TransformObjectToWorldNormal(no)).y; s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.22 + g.w * .5 + use * 1.3 + (b - .5) * .5)) * (1. - .8 * fente);
                float ash = max(Lis(haut * .7 + nw.y * .5 + (b - .5) * 1.7 + g.w * .45, .80, 1.25) * .8, Lis(.30 - i.ws.y + (b - .5) * .9 + g.w * .25, .1, .6) * .7); s.albedo = lerp(s.albedo, float3(.118, .123, .132) * (.7 + .6 * b), ash); s.smoothness = lerp(.42 + .10 * g.w - .3 * fente, .10, ash); s.occlusion *= 1. - .5 * fente * (1. - ash); lis = lerp(.42, .55, ash);
            #elif defined(_L_PIERRE)
                float4 r1 = Roche(p * .45 + id * 7.3, no), r2 = Roche(p * 1.9 + id * 3.1, no); float k1 = r1.w * .7 + r2.w * .5, b = Bruit(p, .8, 2, .6); no = normalize(no + r1.xyz * 1.0 + r2.xyz * .6); float haut = normalize(TransformObjectToWorldNormal(no)).y;
                float3 q = p * 1.3 + id * 5.; float l = Niveau(q), fente = (1. - Lis(abs(LIRE(q, l).x + .35 * LIRE(q * 3.1, l + 1.6).y), .004, .045)) * (1. - Lis(l, 1.5, 3.)); s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(b * .6 + (id - .5) * .5 + .1 + k1 * .6)); s.albedo = lerp(s.albedo, float3(.20, .207, .218), Lis(use + k1 * .22, .14, .42) * .5) * (1. - .7 * fente);
                float ash = Lis(haut + (b - .5) * .9 + k1 * .35 - .25 * Lis(use, .1, .4), .50, .92) * _Opacite; s.albedo = lerp(s.albedo, float3(.150, .156, .168) * (.7 + .6 * b), ash * .9); s.smoothness = lerp(.28, .10, ash); lis = .45;
                [branch] if (_Opacite < .5) { float eau = 1. - Lis(i.ws.y + k1 * .03 + (b - .5) * .07, .0, .055), mousse = Lis(haut + (b - .5) * 1.8 - Lis(use, .1, .4) * .3, .72, 1.0) * (1. - eau); s.albedo = lerp(s.albedo, lerp(float3(.018, .022, .015), float3(.066, .074, .044), saturate(.5 + r2.w)), mousse * .65) * lerp(1., .34, eau); s.smoothness = lerp(s.smoothness, .74, eau) * (1. - .5 * mousse); s.occlusion *= saturate(1. + k1 * .5); }
            #elif defined(_L_ECLAT)
                // old crust: grey dust, darker in its craters; breaks: paler, crystalline. In the breaks and in the crystals the eye goes on below the skin: the same noise, read three times further and further along the bent ray, draws veins that slide behind the surface
                bool verre = i.uv.x < -.5; float3 vo = normalize(TransformWorldToObjectDir(v)), plat; float fin = 1., croute = 0., pale = 0., feu;
                if (verre) { plat = no; use = .25 * i.uv.y; feu = lerp(2.2, .5, i.uv.y) * (i.tour.w == 0. ? 1. : .38); id = 0.; } else { float4 r = SAMPLE_TEXTURE2D(_Relief, sampler_Relief, i.uv), l = SAMPLE_TEXTURE2D(_Braise, sampler_Relief, i.uv); no = plat = Azimut(r.xy); fin = r.z; use = r.w - .5; croute = l.g; pale = l.b; feu = l.r * l.r; feu = feu / (1.08 - .48 * feu); }
                float4 r1 = Roche(p * .42, no), r2 = Roche(p * 1.9, no); float k1 = r1.w * .6 + r2.w * .5, b = Bruit(p, 1.1, 3, .6), net = 1. - Lis(loin, 6., 18.), trou = 0., mica = 0.;
                float4 r3 = Roche(p * 5.7 + .4, no) * net; r2.xyz += r3.xyz * 1.2; k1 += r3.w * .6; float3 creux = 0.;
                [branch] if (net > 0.)      // near: pinholes, hollow for good (the slope of their depth), grains of glass in the breaks
                {
                    float3 q = p * 8.7; float l = Niveau(q), l2 = Niveau(p * 15.); float4 q2 = LIRE(p * 15., l2); trou = Lis(LIRE(q, l).x, .20, .46); creux = (float3(Lis(LIRE(q + float3(.09, 0, 0), l).x, .20, .46), Lis(LIRE(q + float3(0, .09, 0), l).x, .20, .46), Lis(LIRE(q + float3(0, 0, .09), l).x, .20, .46)) - trou) * (1. - verre) * net;
                    trou = max(trou, .6 * Lis(q2.y, .24, .46)) * net * (1. - verre); mica = Lis(q2.z * .6 + r3.w * .8, .34, .46) * net * (1. - croute);
                }
                no = normalize(no + creux * 1.35 + (r1.xyz * .45 + r2.xyz * .75) * (verre ? .08 : lerp(.85, 1., croute))); s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(lerp(.72 + pale * .26 + min(use, .10) * 1.1, .42 + min(use, .16) * 1.4, croute) + k1 * .55 + (b - .5) * .55)) * lerp(float3(.94, .99, 1.06), float3(1., .985, .955), croute) * lerp(.35, 1., fin) * (1. - .35 * trou);
                s.smoothness = verre ? .86 : lerp(.40 + pale * .2 + .35 * mica, .08, croute) * (1. - trou); s.occlusion *= lerp(.4, 1., fin); lis = .55; cuite = id; if (any(i.tour)) s.albedo *= .42; float souffle = .82 + .36 * LIRE(float3(p.xz * .22, _Time.y * .10 - p.y * .10), 0).x + .18 * _EclatLune.w;
                float dedans = 0.; [branch] if (croute < .9 && loin < 40.) { float3 d = -normalize(vo + plat * .8); [unroll] for (int j = 0; j < 3; j++) { float f = .10 + .26 * j; float3 z = (p + d * f) * (1.15 + .35 * j) + j * 3.7; float lz = Niveau(z); dedans += (1. - Lis(abs(LIRE(z, lz).y + .32 * LIRE(z * 3.1, lz + 1.6).x), .004, .05 + .02 * j)) * exp(-f * 2.2) * Lis(LIRE(z * .5 + 3., 0).z, -.25, .30); } dedans *= (1. - croute) * (verre ? .8 : .10 + .9 * saturate(feu * 1.5)); }
                no = i.tour.w == 0. ? no : Autour(no, i.tour.xyz, i.tour.w); float3 d = normalize(TransformObjectToWorldNormal(no)); autour = .32;
                propre = feu * souffle * (verre ? .16 + .30 * saturate(d.y * .6 + dot(d, v) * .5) + .5 * pow(1. - saturate(dot(d, v)), 3.) : dot(s.albedo, .33) * 1.5) + dedans * souffle * .55
                    + dot(s.albedo, .33) * s.occlusion * (.08 + .85 * pow(saturate(dot(d, normalize(_Appoint.xyz)) * .6 + .4), 2.));      // it is a piece of the Moon: the whole rock shines a little, from the side of the player
            #elif defined(_L_HERBE)
                if (dot(nw, v) < 0.) nw = -nw; s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(i.uv.x * .75 + (id - .5) * .5)); s.smoothness = .25; lis = 0.; traverse = i.uv.x; no = nw;
            #else
                // drowned trunk: plates of bark, grey bare wood where it fell, a dark wet foot under the pale line the water left
                float4 g = Ecorce(p, no, float2(1.25, 2.9)), g2 = Ecorce(p.zyx * 1.9 + 3., no.zyx, float2(1.25, 2.9)); g2.xyz = g2.zyx; float ec = Lis(i.uv.x + g.w * .25, .35, .65); float3 q = float3(p.x * 13., p.y * .55, p.z * 13.); float l = Niveau(q); float4 f = LIRE(q, l), f2 = LIRE(q * float3(2.7, 1.7, 2.7), l + 1.43); float b = Bruit(p, .7, 2, .6), fil = f.x * .7 + f2.y * .5, k1 = lerp(fil * .8, g.w * .8 + g2.w * .35, ec);
                no = normalize(no + lerp(float3(f.y + f2.x, 0, f.z + f2.z) * .55, g.xyz * 1.5 + g2.xyz * .6, ec)); s.albedo = lerp(_C1.rgb, _C2.rgb, saturate(.30 + k1 * .9 + use * 1.1 + (b - .5) * .6)); s.albedo = lerp(lerp(s.albedo, dot(s.albedo, .33) * float3(.98, 1.02, 1.08), .6) * 1.35, s.albedo, ec);
                float eau = i.ws.y + (b - .5) * .55 + k1 * .06, pied = Lis(eau, .30, .62), ligne = Gauss(eau - .80, .16) * (1. - .6 * abs(k1)); s.albedo = lerp(s.albedo * lerp(.30, 1., pied), float3(.150, .158, .160), ligne * .35); s.smoothness = lerp(.55, .24, pied) - .1 * ligne; s.occlusion *= lerp(1., saturate(.75 + k1), .6); lis = .42;
            #endif
                float3 n = normalize(TransformObjectToWorldNormal(no));
            #if defined(_L_HERBE)
                n = nw;
            #endif
                { float3 nx = ddx(n), ny = ddy(n); float va = dot(nx, nx) + dot(ny, ny), ru = 1. - s.smoothness; ru *= ru; s.smoothness = 1. - sqrt(sqrt(saturate(ru * ru + min(va, .35)))); lis /= 1. + 12. * va; }      // relief smaller than a pixel: duller, or it twinkles
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.; float ombre, clair = Clair(Trouee(i.ws)); if (cuite >= 0.) clair *= cuite;
                float3 f0 = float3(.62, .80, 1.) * (_Appoint.w * i.c.a); s.emission = s.albedo * (LueurLave(i.ws, n) + LueurEclat(i.ws, n) * autour + f0 * saturate(dot(n, _Appoint.xyz))) + f0 * s.occlusion * s.smoothness * s.smoothness * .55 * pow(saturate(dot(n, normalize(_Appoint.xyz + v))), exp2(2. + 6. * s.smoothness));
                float3 c = Eclairage(k, s, false, clair, ombre); if (cuite >= 0.) c = dot(c, float3(.30, .42, .28)) * float3(.88, .98, 1.18);      // whatever lights it, a soul or a blade, the Moon gives back white
                c += s.albedo * traverse * _MainLightColor.rgb * ombre * clair * (.25 + 1.6 * pow(saturate(dot(-v, _MainLightPosition.xyz)), 3.)) * .5;
                c = Doux(c + Lisere(n, v, ombre) * (cuite >= 0. ? cuite : 1.) * lis * s.occlusion + float3(.74, .86, 1.) * propre);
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
