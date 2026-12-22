// Floor of the arena: the baked slabs, then what the night left on them. Everything but the slabs is drawn from the place in the world, so nothing repeats.
Shader "Orc/Sol"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}
        [NoScaleOffset] _BaseMap ("Couleur cuite", 2D) = "white" {}  [NoScaleOffset] _SpecGlossMap ("Lissage (A)", 2D) = "black" {}  [NoScaleOffset][Normal] _BumpMap ("Relief cuit", 2D) = "bump" {}
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        HLSLINCLUDE
        #pragma target 4.5
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; };
        V vert(float4 p : POSITION) { V o; o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); return o; }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            TEXTURE2D(_BaseMap); TEXTURE2D(_SpecGlossMap); TEXTURE2D(_BumpMap); SAMPLER(sampler_BaseMap);
            float4 _OrcVue, _Follets[6], _FolletCoul, _Horde[100], _HordeLueur[100]; int _HordeN;                       // same values as in Brume.shader
            float2 Tourne(float2 x, float a) { float s, c; sincos(a, s, c); return float2(c * x.x - s * x.y, s * x.x + c * x.y); }
            float3 Hash(float2 c) { float3 q = frac(float3(c.xyx) * float3(.1031, .1030, .0973)); q += dot(q, q.yxz + 33.33); return frac((q.xxy + q.yzz) * q.zyx); }

            // ---- slabs. The bake is a disc of light, 32 m wide and black at its rim. Each cell of a honeycomb shows its heart, turned at random: no dark ring, no repeat. The first cell is the arena of the video, as it was.
            #define LARG 17.
            struct Dalle { float3 alb, n; float lisse, m; };
            void Poser(inout Dalle d, float2 p, float2 c, float2 dx, float2 dy, float dist, float pres)
            {
                float w = saturate((pres + .5 - dist) / .5); [branch] if (w <= 0.) return; w *= w;
                float a = dot(c, c) < 1. ? 0. : Hash(round(c)).x * TWO_PI; float2 x = Tourne(p - c, -a), uv = .5 - x / 32., gx = -Tourne(dx, -a) / 32., gy = -Tourne(dy, -a) / 32.;
                float3 r = UnpackNormal(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BaseMap, uv, gx, gy)); float2 h = Tourne(-r.xy, a);
                d.alb += w * SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, uv, gx, gy).rgb / max(1. - Lis(length(x), 7.5, 14.2), .25);   // undoes the fading of the bake
                d.n += w * float3(h.x, r.z, h.y); d.lisse += w * SAMPLE_TEXTURE2D_GRAD(_SpecGlossMap, sampler_BaseMap, uv, gx, gy).a; d.m += w;
            }
            Dalle Dalles(float2 p)
            {
                float2 M = float2(LARG, LARG * 1.7320508), dx = ddx(p), dy = ddy(p), q = p + 1.1 * LIRE(float3(p * .55, 3.), 0).xy;   // uneven borders
                float2 a = round(q / M) * M, b = (floor(q / M) + .5) * M, a2 = a + float2(q.x < a.x ? -LARG : LARG, 0.), b2 = b + float2(q.x < b.x ? -LARG : LARG, 0.); float4 l = float4(distance(q, a), distance(q, b), distance(q, a2), distance(q, b2)); float pres = min(l.x, l.y);
                Dalle d = (Dalle)0; Poser(d, p, a, dx, dy, l.x, pres); Poser(d, p, b, dx, dy, l.y, pres); Poser(d, p, a2, dx, dy, l.z, pres); Poser(d, p, b2, dx, dy, l.w, pres);
                d.alb /= d.m; d.lisse /= d.m; d.n = normalize(d.n); return d;
            }

            // ---- dead leaves, 7 to 13 cm long: one at most per cell, in drifts. x, along the leaf; y, across it
            void Feuille(float2 p, float ech, float graine, inout float3 alb, inout float3 n, inout float lisse, inout float libre)
            {
                float2 q = Tourne(p, graine) * ech, c = floor(q); float px = max(length(ddx(q)), length(ddy(q))); float3 h = Hash(c + graine * 91.), g = Hash(c - graine * 57.);
                [branch] if (h.z > .04 + .80 * Lis(LIRE(float3(Tourne((c + .5) / ech, -graine) * .19, 12.), 0).w, .0, .42)) return;   // read at the heart of the cell: a leaf is whole or absent
                float2 x = Tourne(q - c - .5 - (h.xy - .5) * .34, g.x * TWO_PI) / lerp(.24, .33, g.y); float t = saturate(x.x * .5 + .5), l = 1.02 * pow(t, .55) * pow(1. - t, .75) * (1. + .22 * sin(x.x * 13. + g.z * 6.)), y = x.y + .10 * x.x * x.x * (g.z - .5) * 4.;
                float sd = max(abs(y) - l, abs(x.x) - 1.); sd = min(sd, max(abs(y) - .018, abs(x.x + 1.1) - .25)); px /= .28; float a = saturate(.5 - sd / px) * saturate(1.6 - px * .9);
                alb *= 1. - .55 * (1. - Lis(sd, 0., .30)) * saturate(1.6 - px);                                                                  // the shade it lays on the stone
                float nerf = 1. - Lis(abs(y), 0., .05 + px), cote = 1. - Lis(abs(frac(x.x * 3.2 + abs(y) * 2.6) - .5), 0., .16 + px * 2.); float3 k = lerp(float3(.060, .034, .020), float3(.300, .170, .078), g.y * g.y) * (1. - .35 * nerf - .22 * cote) * lerp(1.3, .7, saturate(abs(y) * 2.));
                float s, o; sincos(g.x * TWO_PI + graine, s, o); float2 pli = float2((g.z - .5) * .5, clamp(y * 1.5, -.7, .7) + (h.x - .5) * .5); pli = float2(o * pli.x + s * pli.y, -s * pli.x + o * pli.y);
                alb = lerp(alb, k, a); n = normalize(lerp(n, float3(pli.x, 1., pli.y), a)); lisse = lerp(lisse, .22, a); libre *= 1. - a;
            }

            // ---- still water. What it mirrors is worked out, not rendered: sky, moon, bank of mist, wisps, eyes, and a dark shape for each body
            float Corps(float3 p, float3 r, float3 pied, float l, float haut)
            {
                float2 x = pied.xz - p.xz, d = r.xz; float t = max(dot(x, d) / max(dot(d, d), 1e-4), 0.), y = p.y + r.y * t; return (1. - Lis(length(x - d * t), l * .55, l)) * (1. - Lis(y, haut * .75, haut)) * step(.01, t);
            }
            float3 Miroir(float3 p, float3 r)
            {
                float3 L = _MainLightPosition.xyz, l = normalize(float3(L.x, length(L.xz) * .36, L.z)); float h = max(r.y, 0.), m = saturate(dot(r, l)), ombre = Corps(p, r, _OrcVue.xyz, .60, 2.2); int k;
                float3 c = lerp(Horizon(r) * 1.3, lerp(BAS_NUIT, HAUT_NUIT, pow(saturate(h * 1.5), .6)), Lis(h, .05, .55)) + float3(.60, .76, 1.) * lerp(.25, 1., Trouee(p)) * (smoothstep(.9970, .9992, m) * .9 + pow(m, 240.) * .30 + pow(m, 24.) * .07);
                for (k = 0; k < _HordeN; k++) ombre = max(ombre, Corps(p, r, _Horde[k].xxy, .50, 2.1)); c *= 1. - .85 * ombre;
                for (k = 0; k < 6; k++) { float3 w = _Follets[k].xyz - p; float t = dot(w, r); c += _FolletCoul.rgb * _Follets[k].w * step(0., t) * .12 / (.015 + dot(w, w) - t * t); }
                for (k = 0; k < _HordeN; k++) { float3 w = _HordeLueur[k].xyz - p; float t = dot(w, r); c += _FolletCoul.rgb * _HordeLueur[k].w * step(0., t) * .10 / (.004 + dot(w, w) - t * t); } return c;
            }
            float4 frag(V i) : SV_Target
            {
                float2 p = i.ws.xz; float3 v = normalize(_WorldSpaceCameraPos - i.ws); Dalle d = Dalles(p); float libre = 1.;
                float f = LIRE(float3(p * .15, 5.), 0).x + .45 * LIRE(float3(p * .47, 1.), 0).y + .12 * LIRE(float3(p * 1.9, 7.), 0).z + .22 * (1. - saturate(dot(d.alb, .3333) / .030));   // water finds the joints first
                float eau = Lis(f, .33, .36), mouille = Lis(f, .0, .34); d.alb *= lerp(1., .50, mouille); d.lisse = lerp(d.lisse, .74, mouille); d.n = normalize(lerp(d.n, float3(0, 1, 0), .45 * mouille));
                Feuille(p, 5.4, .4, d.alb, d.n, d.lisse, libre); Feuille(p, 4.4, 1.7, d.alb, d.n, d.lisse, libre); eau *= libre;
                float3 ride = float3(0, 1, 0); [branch] if (eau > .01) ride = normalize(float3(LIRE(float3(p * 2.6, _Time.y * .5), 0).xy * .022 + LIRE(float3(p * 7.3, _Time.y * .9), 0).zw * .010, 1.).xzy);
                SurfaceData s = (SurfaceData)0; s.occlusion = 1.; s.alpha = 1.; s.albedo = d.alb * (1. - .75 * eau); s.specular = lerp(.04, .02, eau); s.smoothness = lerp(d.lisse, .90, eau);
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = normalize(lerp(d.n, ride, eau)); k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(k.normalWS);
                float pose = .62 * Gauss(distance(p, _OrcVue.xz), .55); for (int j = 0; j < _HordeN; j++) pose = max(pose, .55 * Gauss(distance(p, _Horde[j].xy), .50));   // bodies darken the stone they stand on, even out of the moonlight
                float ombre; float3 c = Eclairage(k, s, true, Clair(Trouee(i.ws)), ombre) * (1. - pose);
                [branch] if (eau > .01) { float F = eau * (.05 + .95 * pow(1. - saturate(dot(ride, v)), 3.5)); c = lerp(c, Miroir(i.ws, reflect(-v, ride)), F); } return float4(Doux(c), 1.);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment fd
            float4 fd(V i) : SV_Target { return i.cs.z; }
            ENDHLSL
        }
    }
}
