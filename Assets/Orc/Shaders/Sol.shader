// Floor of the arena: the baked slabs, then what the night left on them. Everything but the slabs is drawn from the place in the world, so nothing repeats.
// In act 1 the painted map of Acte1.hlsl lays bare earth, paving, ash and the black water of the lake over them, each one starting with the low places.
Shader "Orc/Sol"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}
        [NoScaleOffset] _BaseMap ("Couleur cuite", 2D) = "white" {}  [NoScaleOffset] _SpecGlossMap ("Lissage (A)", 2D) = "black" {}  [NoScaleOffset][Normal] _BumpMap ("Relief cuit", 2D) = "bump" {}  [NoScaleOffset] _Grain ("Grain de la pierre : pente (RG), clarte (B), rugosite (A)", 2D) = "grey" {}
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
        #include "Crevasse.hlsl"
        #include "Acte1_Eclat.hlsl"
        #include "Sillon.hlsl"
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
            TEXTURE2D(_BaseMap); TEXTURE2D(_SpecGlossMap); TEXTURE2D(_BumpMap); TEXTURE2D(_Grain); SAMPLER(sampler_BaseMap); TEXTURE2D(_Reflet); TEXTURE2D_FLOAT(_RefletProf); float _RefletVif; TEXTURE2D(_Traces); float4 _TracesV;
            float _OrcBraise; float4 _OrcOnde, _OrcFoyer, _OrcVue, _Follets[6], _FolletCoul, _Horde[100], _HordeLueur[100], _HordeCases[961], _HordeCoin; int _HordeN;                       // same values as in Brume.shader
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
            Dalle Dalles(float2 p, float2 dx, float2 dy)
            {
                float2 M = float2(LARG, LARG * 1.7320508), q = p + 1.1 * LIRE(float3(p * .55, 3.), 0).xy;   // uneven borders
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
            float4 _Sillage[5];                                                          // x, z, speed of the orc, newest first: see Sillage.cs
            /// Rings in the water: from every foot that moves, and from drops that fall off the branches. Slope of the surface.
            float2 Ronds(float2 p)
            {
                float2 s = 0., d = p - _OrcVue.xz; float r = max(length(d), .02), t = _Time.y; s += d / r * sin(r * 23. - t * 12.) * exp(-r * 1.7) * Lis(r, .1, .4) * (.05 + .95 * saturate(_Sillage[0].z)) * .16;
                [loop] for (int k = 0; k < _HordeN; k++) { d = p - _Horde[k].xy; r = dot(d, d); [branch] if (r > 5.) continue; r = max(sqrt(r), .02); s += d / r * sin(r * 26. - t * 11. + k) * exp(-r * 2.) * Lis(r, .1, .4) * (1. - Lis(r, 1.6, 2.2)) * saturate(length(_Horde[k].zw) * .6 + .06) * .13; }
                [unroll] for (int j = 0; j < 2; j++) { float2 q = p * .9 + j * 7.3, c = floor(q); float3 h = Hash(c + floor(t * .31 + Hash(c).z) * 3.); float u = frac(t * .31 + Hash(c).z); d = (q - c - .3 - .4 * h.xy) / .9; r = max(length(d), .01); s += d / r * sin((r - u * .75) * 60.) * Gauss(r - u * .75, .07) * (1. - u) * (1. - u) * Lis(u, 0., .04) * .20; }
                return s;
            }
            float3 Miroir(float3 p, float3 r)
            {
                float3 L = _MainLightPosition.xyz, l = normalize(float3(L.x, length(L.xz) * .36, L.z)); float h = max(r.y, 0.), m = saturate(dot(r, l)), ombre = Corps(p, r, _OrcVue.xyz, .60, 2.2); int k;
                float3 c = lerp(Horizon(r) * 1.3, lerp(BAS_NUIT, HAUT_NUIT, pow(saturate(h * 1.5), .6)), Lis(h, .05, .55)) + float3(.60, .76, 1.) * lerp(.25, 1., Trouee(p)) * ((1. - smoothstep(.85, 1.15, 2. * (1. - m) / (RAYON_LUNE * RAYON_LUNE))) * .16 + pow(m, 240.) * .30 + pow(m, 24.) * .07);
                for (k = 0; k < _HordeN; k++) ombre = max(ombre, Corps(p, r, _Horde[k].xxy, .50, 2.1)); c *= 1. - .85 * ombre; c += RefletTornade(p, r) + RefletSalve(p, r);
                for (k = 0; k < 6; k++) { float3 w = _Follets[k].xyz - p; float t = dot(w, r); c += _FolletCoul.rgb * _Follets[k].w * step(0., t) * .12 / (.015 + dot(w, w) - t * t); }
                for (k = 0; k < _HordeN; k++) { float3 w = _HordeLueur[k].xyz - p; float t = dot(w, r); c += (_HordeLueur[k].w < 0. ? float3(1., .10, .03) * _FolletCoul.g : _FolletCoul.rgb) * abs(_HordeLueur[k].w) * step(0., t) * .10 / (.004 + dot(w, w) - t * t); } [branch] if (_OrcBraise > 0.) { float3 w = _OrcVue.xyz - p; float t = dot(w, r); c += float3(1., .20, .03) * _OrcBraise * step(0., t) * .16 / (.10 + dot(w, w) - t * t); } return c + RefletRayon(p, r);
            }
            // ---- act 1: the black lake, two fingers deep. What it mirrors is drawn by Reflet.cs
            float Net(float px, float e) { return max(log2(px * e * 8.) - .5, 0.); }                     // level of the noise read at the scale e, for a pixel px metres wide
            /// Rings of the lake: they run further than in a puddle. Slope of the surface.
            float2 RondsLac(float2 p, float px)
            {
                float t = _Time.y; float2 d = p - _OrcVue.xz; float r = max(length(d), .02), n = saturate(1.6 - px * 11.); float2 s = d / r * sin(r * 19. - t * 7.) * exp(-r * .50) * Lis(r, .12, .6) * (.50 + .50 * saturate(_Sillage[0].z)) * .15 * n;
                int2 ca = floor((p - _HordeCoin.xy) * _HordeCoin.z); [branch] if (all(ca >= 0) && all(ca < 31)) { float4 qui = _HordeCases[ca.y * 31 + ca.x]; [loop] for (int m = 0; m < 4; m++) for (uint u = (uint)qui[m]; u; u >>= 7) { int k = (u & 127) - 1; d = p - _Horde[k].xy; r = max(length(d), .02); s += d / r * sin(r * 26. - t * 11. + k) * exp(-r * 1.3) * Lis(r, .1, .4) * (1. - Lis(r, 1.7, 2.5)) * saturate(length(_Horde[k].zw) * .6 + .12) * .11 * n; } }
                [unroll] for (int j = 0; j < 2; j++) { float2 q = p * .30 + j * 7.3, c = floor(q); float3 h = Hash(c + floor(t * .21 + Hash(c).z) * 3.); if (h.z > .42) continue; float u = frac(t * .21 + Hash(c).z); d = (q - c - .3 - .4 * h.xy) / .30; r = max(length(d), .01); s += d / r * sin((r - u * 1.7) * 38.) * Gauss(r - u * 1.7, .16) * (1. - u) * (1. - u) * Lis(u, 0., .04) * .075 * n; }
                return s;
            }
            /// The mirror seen by a ripple of this slope: where the bent ray would land, as far as the undisturbed one goes, so that a foot stays joined to its reflection.
            float3 Plan(float3 ws, float3 v, float2 pente, float flou)
            {
                float2 u = ComputeNormalizedDeviceCoordinates(ws, UNITY_MATRIX_VP); float D = distance(ws, _WorldSpaceCameraPos), brut = SAMPLE_TEXTURE2D_LOD(_RefletProf, sampler_PointClamp, u, 0).r, t = clamp(LinearEyeDepth(brut, _ZBufferParams) / max(dot(v, UNITY_MATRIX_V[2].xyz), .05) - D, 0., 70.);
                float3 n = normalize(float3(-pente.x, 1., -pente.y)), r = reflect(-v, n), x = ws + float3(r.x, -abs(r.y), r.z) * t; u = ComputeNormalizedDeviceCoordinates(x, UNITY_MATRIX_VP); float e = flou * abs(UNITY_MATRIX_P._m11) * t / (t + D); float3 c = 0.;
                float2 g; _Reflet.GetDimensions(g.x, g.y); g = 1. / g; float som = 0.;
                [unroll] for (int k = -2; k <= 2; k++) { float3 q = SAMPLE_TEXTURE2D_LOD(_Reflet, sampler_LinearClamp, clamp(u + float2(g.x * .8 * (k == 0 ? 0. : k == -2 || k == 1 ? 1. : -1.), max(e * .5, g.y * .8) * k), .002, .998), 0).rgb; float w = (k == 0 ? .28 : abs(k) == 1 ? .22 : .14) / (1. + 3. * dot(q, float3(.21, .72, .07))); c += q * w; som += w; }
                c /= som;      // the mirror is not antialiased: taps aside of one another, and a lone bright dot weighs less
                float loin = brut == UNITY_RAW_FAR_CLIP_VALUE ? 0. : 1. - exp(-max(t - 6., 0.) * .0075); return lerp(c, Horizon(float3(r.x, 0., r.z)), loin);                                  // the way back goes through mist too; the sky has its own
            }
            /// Colour of the lake at ws. bord: 1 over deep water, 0 where the stone comes out.
            float3 Lac(float3 ws, float3 v, float px)
            {
                float2 p = ws.xz; float t = _Time.y, risee = .30 + 1.5 * Lis(LIRE(float3(p * .055 + t * .010, t * .012), 0).x, .02, .42), l1 = Net(px, .9), l2 = Net(px, 3.4);
                float2 s = (LIRE(float3(p * .9, t * .20), l1).xy * .012 + LIRE(float3(p * 3.4 + 9., t * .45), l2).xy * .008) * risee; float flou = risee * (.0022 + .0050 * Lis(l1, .3, 2.5) + .0040 * Lis(l2, .3, 2.5)); float2 onde = RondsLac(p, px); s += onde;
                float3 n = normalize(float3(-s.x, 1., -s.y)); float F = .34 + .66 * pow(1. - saturate(dot(n, v)), 2.4); float2 lune = normalize(_MainLightPosition.xz); return lerp(float3(.0014, .0023, .0046), Plan(ws, v, s, flou) * float3(.90, .96, 1.), F) + float3(.115, .145, .200) * Lis(dot(onde, lune), .012, .085) * (.35 + .65 * saturate(dot(-v.xz, lune)));      // the side of a ring turned to the moon catches it
            }
            // ---- act 1: what covers the slabs. Each layer fills the low places first, then spreads by patches, so that one ground creeps into the next
            /// How much of a layer lies here. w: what the map wants; h: height of what is under, 0 in the joints; n: slow noise.
            float Couvrir(float w, float h, float n) { return w <= .004 ? 0. : 1.10 * w - .36 - .34 * h + .52 * n; }
            /// Small things strewn about, one at most per cell: xy slope of its round top, z how much of the pixel it takes, w its number. taille: half length over the cell; long_: how much longer than wide.
            float4 Semer(float2 p, float ech, float graine, float densite, float taille, float long_, float px)
            {
                float2 q = p * ech + graine * 7.7, c = floor(q); float3 h = Hash(c + graine * 31.), g = Hash(c - graine * 17.); if (h.z > densite) return 0.; float k = taille * lerp(.45, 1., g.z); float2 x = Tourne(q - c - .5 - (h.xy - .5) * (1. - 2. * taille), -g.x * TWO_PI) / k; x.y *= long_; x += .34 * LIRE(float3(q * 1.9, graine), 0).xy;
                float2 ax = abs(x); float r = lerp(length(x), max(ax.x + .42 * ax.y, ax.y), .7), e = px * ech / k, a = saturate((1. - r) / max(e, .05) + .3) * saturate(1.5 - e * .8); float2 n = Tourne(x * float2(1., long_), g.x * TWO_PI) * min(1., 1.2 / max(r, .5)); return float4(n * a, a, g.y);
            }
            /// Lays earth, paving and ash over the slabs. joint: 1 in what is still a hole afterwards; os, cendre: bone dust and ash on this pixel.
            void Terrain(float2 p, float2 dx, float2 dy, float px, float4 a, inout Dalle d, inout float joint, inout float libre)
            {
                float h = 1. - joint; float4 g0 = LIRE(float3(p * .31, 21.), 0), g1 = LIRE(float3(p * 1.15, 14.), Net(px, 1.15)), g2 = LIRE(float3(p * 4.6, 5.), Net(px, 4.6)), g3 = LIRE(float3(p * 17., 8.), Net(px, 17.)); float lent = g0.x + .55 * g1.x + .22 * g2.x;
                // bare earth, trodden and grey: crumbs, pebbles, moss where it is thin, bone dust and splinters where it is thick
                Pave o = (Pave)0; float pose = 0.; [branch] if (a.a > .004) { o = Paver(p); pose = Pose(o); }
                float ep = max(Couvrir(a.b * .74, h, lent), Couvrir(min(a.a * 1.25, 1.), h, lent) * step(.004, a.a)), t = Lis(ep, 0., .10);
                [branch] if (t > .001)
                {
                    float4 r = SAMPLE_TEXTURE2D_GRAD(_Grain, sampler_BaseMap, p * .47, dx * .47, dy * .47) * 2. - 1.; float mince = 1. - Lis(ep, .10, .42), v = saturate(.42 + .55 * g1.y + .30 * g2.y + .16 * g3.x + r.b * .55);
                    float3 k = lerp(float3(.0125, .0112, .0105), float3(.078, .069, .061), v), n = float3(g1.z * .16 + g2.z * .20 + g3.z * .11 + r.r * .8, 1., g1.w * .16 + g2.w * .20 + g3.w * .11 + r.g * .8);
                    float os = Lis(g0.y + .45 * g1.w + .30 * g2.w + .14 * g3.y + .2 * r.b, .08, .42) * (1. - mince) * Lis(a.b, .25, .95); k = lerp(k, float3(.245, .230, .200) * (.55 + .6 * v), os * .62);
                    float mousse = Lis(g0.w + .5 * g1.x + .35 * g2.y + .16 * g3.y + mince * .42, .10, .40) * (1. - os) * (1. - .5 * a.a); k = lerp(k, lerp(float3(.012, .018, .008), float3(.058, .074, .031), saturate(.45 + .5 * g2.x + .7 * g3.y)), mousse * .85); n.xz *= 1. + .4 * mousse;
                    float4 c = Semer(p, 3.4, 1., .26 * (1. - a.a * .5), .24, 1.35, px); k = lerp(k * (1. - .5 * saturate(c.z * 2.)), lerp(DAL_1, DAL_2, .25 + .6 * c.w), c.z); n = lerp(n, float3(c.x * .8, 1., c.y * .8), c.z);
                    c = Semer(p, 1.9, 2., .17 * Lis(a.b, .2, .9), .26, 4., px); k = lerp(k, float3(.330, .305, .250) * (.55 + .5 * c.w), c.z); n = lerp(n, float3(c.x * .7, 1., c.y * .7), c.z);
                    d.alb = lerp(d.alb, k, t); d.n = normalize(lerp(d.n, n, t)); d.lisse = lerp(d.lisse, .20 + .10 * (1. - v), t); joint *= 1. - t; h = lerp(h, .55 + .3 * g1.x, t); libre *= 1. - .8 * t;
                }
                // paving of the guards: worn hollow along its middle, each stone set a little askew, some cracked
                [branch] if (pose > .5)
                {
                    float bord = o.d + .012 * g3.x + .010 * g2.y, casse = o.h.y > .84 ? abs(dot(o.x, Tourne(float2(1., 0.), o.h.x * 9.)) - (o.h.z - .5) * .4 + .16 * g1.y + .07 * g2.x) : 1.; bord = min(bord, casse - .004); float2 u = Tourne(p, floor(o.h.x * 4.) * 1.5708 + (o.h.y - .5) * .5) * .42 + o.h.xy * 7.; float s, co; sincos(floor(o.h.x * 4.) * 1.5708 + (o.h.y - .5) * .5, s, co);
                    float4 r = SAMPLE_TEXTURE2D_GRAD(_Grain, sampler_BaseMap, u, Tourne(dx, 0.) * .42, dy * .42) * 2. - 1.; float2 rn = float2(co * r.r + s * r.g, -s * r.r + co * r.g); float pav = Lin(bord, .010 - px, .032 + px), arete = (1. - Lis(bord, .02, .085)) * saturate(1.4 - px * 14.), use = Gauss(o.axe + .6 * g0.x, 2.6);
                    float2 e = abs(o.x.x) * .7 > abs(o.x.y) ? float2(sign(o.x.x), 0.) : float2(0., sign(o.x.y)), w = e.x * float2(_ActeAxe.y, -_ActeAxe.x) + e.y * _ActeAxe.xy;
                    float3 k = lerp(DAL_1 * .9, DAL_2 * 1.12, saturate(.40 + (o.h.x - .5) * .62 + r.b * .55 + .16 * g1.x + .16 * use)) * (1. + .30 * arete * (1. - Lis(bord, .0, .03))), n = float3((o.h.y - .5) * .10 + w.x * arete * .42 + rn.x * .8 + g2.z * .06, 1., (o.h.z - .5) * .10 + w.y * arete * .42 + rn.y * .8 + g2.w * .06);
                    float mousse = Lis(g0.z + .4 * g1.y + .3 * arete, .30, .62) * (1. - use); k = lerp(k, float3(.034, .044, .020) * (.6 + .8 * saturate(.5 + g2.x)), mousse * .7);
                    d.alb = lerp(d.alb * .55, k, pav); d.n = normalize(lerp(d.n, n, pav)); d.lisse = lerp(d.lisse, lerp(.40, .62, use) - r.a * .12 - .2 * mousse, pav); joint = 1. - pav; h = pav; libre = lerp(libre, 1., pav * .6);
                }
                // ash: powder fine as snow, blown into the joints and behind the edges first; black stone where the wind has swept it
                float ec = Couvrir(a.g * .82, h, lent) + .16 * dot(d.n.xz, float2(.86, .51)) + .05 * g2.y + .03 * g3.w; float2 marque = 0.; { float2 q = abs(p - _TracesV.xy) * _TracesV.z; [branch] if (_TracesV.w > .5 && max(q.x, q.y) < .49) { float2 u = p * _TracesV.z; float m = SAMPLE_TEXTURE2D_LOD(_Traces, sampler_LinearRepeat, u, 0).r, e = .035 * _TracesV.z; marque = float2(SAMPLE_TEXTURE2D_LOD(_Traces, sampler_LinearRepeat, u + float2(e, 0.), 0).r, SAMPLE_TEXTURE2D_LOD(_Traces, sampler_LinearRepeat, u + float2(0., e), 0).r) - m; ec -= m * (.62 + .35 * g2.x + .30 * g3.y); } } t = Lis(ec, 0., max(.045, px * .8)); float rive = Lis(a.g, .1, .5) * Lis(ec, -.34, -.06) * (1. - Lis(ec, .02, .10));      // feet and blade push it aside, down to the stone
                [branch] if (t > .001)
                {
                    float2 pe = float2(LIRE(float3((p + float2(.12, 0.)) * 1.15, 14.), Net(px, 1.15)).x - g1.x, LIRE(float3((p + float2(0., .12)) * 1.15, 14.), Net(px, 1.15)).x - g1.x) * .38 + marque * .9; float4 r = SAMPLE_TEXTURE2D_GRAD(_Grain, sampler_BaseMap, p * .83, dx * .83, dy * .83) * 2. - 1.; float fond = 1. - Lis(ec, .02, .15), v = saturate(.60 + .16 * g1.y + .14 * g2.x + .20 * g3.z + .34 * r.b);
                    float3 k = lerp(float3(.215, .226, .250), float3(.430, .446, .478), v) * lerp(1., .72, fond), n = float3(-pe.x + g2.z * .05 + g3.z * .11 + r.r * .28, 1., -pe.y + g2.w * .05 + g3.w * .11 + r.g * .28); float4 c = Semer(p, 2.7, 3., .12, .13, 2.2, px); k = lerp(k, float3(.020, .019, .020), c.z * .9); n = lerp(n, float3(c.x * .6, 1., c.y * .6), c.z);
                    c = Semer(p, 9., 4., .13, .17, 1.4, px); k = lerp(k, float3(.030, .029, .031), c.z * .75); d.alb = lerp(d.alb * lerp(1., .42, Lis(a.g, .1, .7)), k, t); d.n = normalize(lerp(d.n, n, t)); d.lisse = lerp(d.lisse * .7, .10, t); joint *= 1. - t; libre *= 1. - .92 * t;
                }
                else d.alb *= lerp(1., .42, Lis(a.g, .1, .7));                                              // soot on what is left bare
                [branch] if (rive > .01) { float4 c = Semer(p, 5.6, 5., .62 * rive, .27, 1.3, px); d.alb = lerp(d.alb, lerp(float3(.022, .022, .024), float3(.085, .088, .096), c.w), c.z); d.n = normalize(lerp(d.n, float3(c.x * .9, 1., c.y * .9), c.z)); d.lisse = lerp(d.lisse, .3, c.z); }      // small stones along the edge of the powder
            }
            /// Heat left between the slabs by the shout (x, z, radius, strength) and by the orc on fire (same).
            float3 Rougir(float2 p, float joint, float salve)
            {
                float n = LIRE(float3(p * 1.3, _Time.y * .45), 0).x, m = LIRE(float3(p * 7., 2.), 0).y, x = _OrcOnde.z - distance(p, _OrcOnde.xy) + n * .45, h = _OrcOnde.w * step(0., x) * exp(-x * .24) * (.8 + .5 * n);
                h = max(h, _OrcFoyer.w * (1. - Lis(distance(p, _OrcFoyer.xy) + n * .5, _OrcFoyer.z * .2, _OrcFoyer.z)) * (.75 + .45 * LIRE(float3(p * .9, _Time.y * .9), 0).z)); h = max(h, salve * (.75 + .6 * n)); h = saturate(h) ; float k = joint + m * .20; h *= .42 * Lis(k, .18, .60) + .78 * Lis(k, .62, 1.02) * (.7 + .6 * LIRE(float3(p * 2.7, _Time.y * .6), 0).w); return Incandescence(h * 1.15);
            }
            // ---- the rift: the eye goes down into the height map until it meets stone or lava
            struct Trou { float3 p, n; float y, s, h, o, lave, vu, ombre, niv, lune; float2 q; };                      // lune: how much moonlight the beam left in the stone, plus one
            /// Noise with a level given by the footprint of the pixel on the flat floor: derivatives of a dug position jump at every edge and draw dots there.
            float BruitT(Trou t, float3 p, float ech, int det, float rug) { return BruitN(p * ech, det, rug, t.niv + log2(ech)); }
            float VoroBord2(float2 x, out float id)
            {
                float2 c = floor(x), f = x - c, mr = 0.; float m = 8.; id = 0.; int i, j;
                for (j = -1; j <= 1; j++) for (i = -1; i <= 1; i++) { float2 g = float2(i, j); float3 a = Hash(c + g); float2 r = g + a.xy - f; float d = dot(r, r); if (d < m) { m = d; mr = r; id = a.z; } }
                m = 8.; for (j = -2; j <= 2; j++) for (i = -2; i <= 2; i++) { float2 g = float2(i, j), r = g + Hash(c + g).xy - f, e = r - mr; if (dot(e, e) > 1e-5) m = min(m, dot((mr + r) * .5, normalize(e))); } return m;
            }
            /// Height of the broken floor above q, lava included. Where two rifts cross, the deeper one wins. k: which one.
            struct Failles { float2 q[2], b[2]; float o[2], L[2], vif[2]; };
            float Relief(Failles f, float y, float2 d0, float2 d1, float lod, out int k)
            {
                float a = 0., b = 0.; [branch] if (f.vif[0] > .5) a = max(Carte(f.q[0] + f.b[0] * y + d0, lod, _FailleV[0].w) * f.o[0], f.L[0]); [branch] if (f.vif[1] > .5) b = max(Carte(f.q[1] + f.b[1] * y + d1, lod, _FailleV[1].w) * f.o[1], f.L[1]);
                k = f.vif[0] < .5 || (f.vif[1] > .5 && abs(b) > abs(a)) ? 1 : 0; return min(a, b) < -.04 ? min(a, b) : a + b;
            }
            Trou Creuser(float3 ws, float3 v)
            {
                Trou t = (Trou)0; t.p = ws; t.n = float3(0, 1, 0); t.s = 2.; t.ombre = 1.; [branch] if (_FailleV[0].w + _FailleV[1].w < .5) return t;
                float px = length(max(abs(ddx(ws.xz)), abs(ddy(ws.xz)))), lod = clamp(log2(px / FAILLE_TEXEL) - .5, 0., 5.), bas = 0.; t.niv = log2(px * 8. + 1e-6); float2 biais = v.xz / max(v.y, .14); Failles f = (Failles)0; int i;
                [unroll] for (int n = 0; n < 2; n++)
                {
                    float4 G = _FailleV[n]; float2 q0 = mul(_FailleM[n], float4(ws, 1.)).xz, c0 = Champs(q0, 1., G.w); float o0 = Ouvert(G, c0.x), vif = G.w > .5 && Dedans(q0) && c0.y < 1.05 + length(biais) * .45 && o0 > .002 ? 1. : 0.;
                    f.q[n] = q0; f.b[n] = mul((float3x3)_FailleM[n], float3(biais.x, 0., biais.y)).xz; f.o[n] = o0; f.vif[n] = vif; f.L[n] = Niveau0(G); bas = min(bas, f.L[n] * vif);
                }
                [branch] if (f.vif[0] + f.vif[1] < .5) return t;
                // walk down, never more than one texel at a time: a longer step jumps over the corners of the stone and leaves teeth on its edge. Then refine
                int qui = 0; float long_ = (HAUT_MAX - bas), y = HAUT_MAX, ya = y, N = clamp(ceil(long_ * length(biais) / (FAILLE_TEXEL * max(exp2(lod), 1.))), 14., 128.), pas = long_ / N;
                [loop] for (i = 0; i < 129; i++) { if (y <= bas || Relief(f, y, 0., 0., lod, qui) >= y) break; ya = y; y -= pas; }
                float yb = max(y, bas); [loop] for (i = 0; i < 6; i++) { y = (ya + yb) * .5; if (Relief(f, y, 0., 0., lod, qui) >= y) yb = y; else ya = y; } y = yb; Relief(f, y, 0., 0., lod, qui);
                float4 E = qui ? _FailleV[1] : _FailleV[0]; float3x3 M = qui ? (float3x3)_FailleM[1] : (float3x3)_FailleM[0]; float o = qui ? f.o[1] : f.o[0], L = qui ? f.L[1] : f.L[0]; float2 q = (qui ? f.q[1] : f.q[0]) + (qui ? f.b[1] : f.b[0]) * y, c = Champs(q, 0., E.w);
                t.vu = 1.; t.lave = Carte(q, lod, E.w) * o < L ? 1. : 0.; t.o = o; t.y = y; t.q = q; t.s = c.y; t.h = Chaud(E, c.x); t.p = ws + float3(biais.x, 0., biais.y) * y; t.p.y = ws.y + y;
                float r = FAILLE_TEXEL * max(exp2(lod), 1.) * (y < -.09 ? 3. : 1.); float2 g = float2(Carte(q + float2(r, 0), lod, E.w) - Carte(q - float2(r, 0), lod, E.w), Carte(q + float2(0, r), lod, E.w) - Carte(q - float2(0, r), lod, E.w)) / (2. * r) * o; if (t.lave < .5) t.n = normalize(mul(float3(-g.x, 1., -g.y), M));
                // does the moon get there
                float3 l = _MainLightPosition.xyz; l /= max(length(l.xz), .01); float2 l0 = mul((float3x3)_FailleM[0], float3(l.x, 0., l.z)).xz, l1 = mul((float3x3)_FailleM[1], float3(l.x, 0., l.z)).xz; int z; [loop] for (i = 1; i <= 10; i++) { float d = i * i * .009; t.ombre = min(t.ombre, saturate(1. - (Relief(f, y, l0 * d, l1 * d, lod + 1., z) - y - l.y * d - .006) * 40.)); }
                return t;
            }
            /// The furrow of the moon beam: same walk down as above, in one map laid on the world.
            Trou Labourer(float3 ws, float3 v)
            {
                Trou t = (Trou)0; t.p = ws; t.n = float3(0, 1, 0); t.s = 2.; t.ombre = 1.; float2 u = SillonUV(ws.xz), biais = v.xz / max(v.y, .14); float px = length(max(abs(ddx(ws.xz)), abs(ddy(ws.xz)))), lod = clamp(log2(px / SILLON_TEXEL) - .5, 0., 5.); t.niv = log2(px * 8. + 1e-6); int i;
                [branch] if (any(u < .01) || any(u > .99) || SillonS(ws.xz).x > 1.10 + length(biais) * .62) return t;
                float haut = SILLON_HAUT - SILLON_FOND, N = clamp(ceil(haut * length(biais) / (SILLON_TEXEL * max(exp2(lod), 1.))), 14., 128.), pas = haut / N, y = SILLON_HAUT, ya = y;
                [loop] for (i = 0; i < 129; i++) { if (y <= SILLON_FOND || SillonY(ws.xz + biais * y, lod) >= y) break; ya = y; y -= pas; }
                float yb = max(y, SILLON_FOND); [loop] for (i = 0; i < 6; i++) { y = (ya + yb) * .5; if (SillonY(ws.xz + biais * y, lod) >= y) yb = y; else ya = y; } y = yb;
                float2 q = ws.xz + biais * y, c = SillonS(q); t.vu = 1.; t.o = _SillonV.w; t.y = y; t.q = q; t.s = c.x; t.p = float3(q.x, ws.y + y, q.y); t.lune = 1. + exp(-max(_SillonT.x - c.y, 0.) * 1.35) * step(.01, c.y);
                float r = SILLON_TEXEL * max(exp2(lod), 1.) * (y < -.09 ? 1.6 : 1.); t.n = normalize(float3(SillonY(q - float2(r, 0), lod) - SillonY(q + float2(r, 0), lod), 2. * r, SillonY(q - float2(0, r), lod) - SillonY(q + float2(0, r), lod)));
                [branch] if (t.n.y < .55) { r *= 2.4; float m = lod + 1.3; t.n = normalize(float3(SillonY(q - float2(r, 0), m) - SillonY(q + float2(r, 0), m), 2. * r, SillonY(q - float2(0, r), m) - SillonY(q + float2(0, r), m))); }      // a steep side is a staircase of texels: read it wider
                float3 l = _MainLightPosition.xyz; l /= max(length(l.xz), .01); [loop] for (i = 1; i <= 10; i++) { float d = i * i * .009; t.ombre = min(t.ombre, saturate(1. - (SillonY(q + l.xz * d, lod + 1.) - y - l.y * d - .006) * 40.)); }
                return t;
            }
            /// Molten rock under a crust that thickens as it cools. Returns the glow; the crust itself is lit like stone.
            float3 Lave(Trou t, inout float3 alb, inout float3 n, inout float lisse)
            {
                // slow convection bends everything; no vein keeps the same width for long
                float2 q = t.q; float tps = _Time.y; float3 w = LIRE(float3(q * .8, tps * .03), 0).xyz * .34 + LIRE(float3(q * 2.7, tps * .04), 0).xyz * .13 + LIRE(float3(q * 8., 4.), 0).xyz * .045; float2 a = q + w.xy; float id, id2, h = saturate(t.h);
                float n1 = BruitT(t, float3(a, tps * .015), 1.7, 4, .55), n2 = BruitT(t, float3(a, 3.), 9., 4, .65), n3 = BruitT(t, float3(a, 6.), 34., 3, .6), large = Lis(n1, .36, .66), e = VoroBord2(a * 2.3, id) / 2.3 + (n2 - .5) * .050, e2 = VoroBord2(a * 6.7 + 7., id2) / 6.7 + (n3 - .5) * .020;
                float gros = lerp(.013, .175, large * large) * lerp(.62, 1.9, h * h), fin = lerp(.002, .020, large) * lerp(.25, 1.6, h); float veine = exp(-max(e, 0.) / gros), ride = exp(-max(e2, 0.) / fin) * (.25 + .60 * large);
                float bain = Lis(n1 + (n2 - .5) * .28, lerp(.72, .40, h), lerp(.88, .58, h)), bord = Lis(-t.s, -.02, .16), croute = 1. - saturate(max(max(veine, ride * .8), bain));
                float T = pow(h, .62) * 1.06 * max(max(veine * (.72 + .45 * large), ride * .74), bain * (.80 + .42 * (n2 - .5) * 2.)); T = max(T, h * h * (.16 + .20 * id) * (.6 + n3 * .8)) * lerp(.60, 1.08, bord); T *= 1. - .30 * (n3 - .5) * 2. * bain;
                float3 r = LIRE(float3(a * 4.5, 9.), 0).xyz * .8 + LIRE(float3(a * 15., 2.), 0).xyz * .6 + LIRE(float3(a * 47., 5.), 0).xyz * .35; n = normalize(float3(r.x, 1., r.y)); alb = lerp(.014, .060, n2 * n3 * 2.) * float3(1., .94, .90) * (.3 + .7 * croute); lisse = .32; return Incandescence(T);
            }
            float4 frag(V i) : SV_Target
            {
                float3 v = normalize(_WorldSpaceCameraPos - i.ws); float2 dx = ddx(i.ws.xz), dy = ddy(i.ws.xz); Trou t = Creuser(i.ws, v); [branch] if (t.vu < .5 && _SillonV.w > .001) t = Labourer(i.ws, v); float2 p = t.p.xz; float loin = t.vu > .5 ? lerp(1., Lis(t.s, .15, .95), saturate(t.o * 1.5)) : 1.;
                float px = max(length(dx), length(dy)), fe = LIRE(float3(p * .15, 5.), 0).x + .45 * LIRE(float3(p * .47, 1.), 0).y + .12 * LIRE(float3(p * 1.9, 7.), 0).z, lac = 0.; float4 acte = 0.;
                [branch] if (_ActeCarteV.w > .5) { acte = ActeSol(p); fe += ActeEau(p, acte); lac = _RefletVif * smoothstep(.02, .30, acte.r); [branch] if (lac > .999 && fe > .37 && t.vu < .5) return float4(Doux(Lac(i.ws, v, px)), 1.); }      // deep water: nothing of the stone shows, nothing else to work out
                Dalle d = Dalles(p, dx, dy); float libre = 1.;
                float joint = 1. - saturate(dot(d.alb, .3333) / .030); [branch] if (acte.g + acte.b + acte.a > .004) Terrain(p, dx, dy, px, acte, d, joint, libre); float f = fe + .22 * joint;   // water finds the joints first
                float eau = Lis(f, .33, .36) * loin, mouille = Lis(f, .0, .34) * loin; d.alb *= lerp(1., .50, mouille); d.lisse = lerp(d.lisse, .50 + .24 * libre, mouille); d.n = normalize(lerp(d.n, float3(0, 1, 0), (.85 - .40 * libre) * mouille));
                Dalle nu = d; float place = libre; libre = 1.; Feuille(i.ws.xz, 5.4, .4, d.alb, d.n, d.lisse, libre); Feuille(i.ws.xz, 4.4, 1.7, d.alb, d.n, d.lisse, libre); { float g = step(.75, loin); d.alb = lerp(nu.alb, d.alb, g); d.n = lerp(nu.n, d.n, g); d.lisse = lerp(nu.lisse, d.lisse, g); libre = lerp(1., libre, g); } { d.alb = lerp(nu.alb, d.alb, place); d.n = normalize(lerp(nu.n, d.n, place)); d.lisse = lerp(nu.lisse, d.lisse, place); libre = lerp(1., libre, place); } eau *= libre;
                float3 feu = 0.; float creux = 1.;
                [branch] if (t.vu > .5)
                {
                    if (t.lave > .5) { feu = Lave(t, d.alb, d.n, d.lisse); creux = .8; }
                    else
                    {
                        // broken stone: layered, paler than the walked face; scorched on the lip
                        float3 b = float3(t.q.x, t.y, t.q.y); float mur = saturate(max(1. - Lis(t.n.y, .45, .85), Lis(-t.y, .05, .09))), g1 = BruitT(t, b * float3(1, 3.4, 1), 6., 4, .6), g2 = BruitT(t, b, 26., 3, .6); float fente = Lis(abs(LIRE(b * float3(2.6, 7., 2.6) + 3., 0).x), .0, .055) * Lis(abs(LIRE(b * float3(6., 2.2, 6.) + 8., 0).y), .0, .04); float3 casse = lerp(float3(.020, .021, .025), float3(.135, .130, .132), Lis(g1 * .45 + g2 * .55, .36, .64)) * lerp(.30, 1., fente);
                        float suie = (1. - Lis(t.s + (g1 - .5) * .35, .0, .34)) * saturate(t.o) * (t.lune > .5 ? .18 : .62); d.alb = lerp(d.alb, casse, mur) * (1. - suie); d.lisse = lerp(d.lisse, .16, max(mur, suie)); float3 r = (LIRE(b * 7., 0).xyz * .5 + LIRE(b * 23., 0).xyz * .35) * mur; d.n = normalize(t.n + float3(d.n.x, 0., d.n.z) * (1. - mur) + r); creux = saturate(exp(min(t.y, 0.) * (t.lune > .5 ? 2.6 : 4.5)));
                        [branch] if (t.lune > 1.01) { float k = t.lune - 1.; feu = float3(.40, .38, 1.) * k * (exp(-abs(LIRE(b * 2.7 + 5., 0).x + LIRE(b * 9., 0).y * .22) / .030) * Lis(-t.y, .03, .16) * .85 + (Lis(-t.y, .22, .55) * .16 + Gauss(t.s, .07) * .25) * lerp(1., .15, 1. - Lis(t.n.y, .15, .65)) * Lis(g1 * .5 + g2 * .5, .30, .62)); }      // moonlight left in the cracks
                    }
                }
                [branch] if (_OrcOnde.w + _OrcFoyer.w + _SalCap[0].w + _SalCap[1].w + _SalCap[2].w > .01)
                {
                    // under the salvo the stone is burnt black, with embers still alive in it
                    float3 z = SillageSalve(p); feu += Rougir(p, joint, z.x) * libre * (1. - .8 * eau) * loin;
                    [branch] if (z.y > .01) {
                    float br = Lis(LIRE(float3(p * 1.7, _Time.y * .22), 0).x * .55 + LIRE(float3(p * 6.3, _Time.y * .35), 0).y * .45 + LIRE(float3(p * 23., _Time.y * .5), 0).z * .60 + .30 * joint, .22, .85); z.y = saturate(z.y);
                    feu += (Incandescence(.92 * br * z.y) + d.alb * float3(1., .24, .045) * z.z * 5. * (.7 + .5 * br)) * (1. - .7 * eau) * loin; d.alb *= 1. - .72 * z.y * (1. - eau); }
                }
                float3 ride = float3(0, 1, 0); [branch] if (eau > .01) ride = normalize(float3(LIRE(float3(p * 2.6, _Time.y * .5), 0).xy * .022 + LIRE(float3(p * 7.3, _Time.y * .9), 0).zw * .010 + Ronds(p), 1.).xzy);
                SurfaceData s = (SurfaceData)0; s.occlusion = creux; s.alpha = 1.; s.albedo = d.alb * (1. - .75 * eau); s.specular = lerp(.04, .02, eau); s.smoothness = lerp(d.lisse, .90, eau);
                InputData k = (InputData)0; k.positionWS = t.p; k.positionCS = i.cs; k.normalWS = normalize(lerp(d.n, ride, eau)); s.emission = d.alb * (LueurLave(t.p, k.normalWS) * (t.lave > .5 ? .05 : 1.) + LueurEclat(t.p, k.normalWS) * 1.8); k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(k.normalWS);
                float pose = .62 * Gauss(distance(p, _OrcVue.xz), .55); int2 ca = floor((p - _HordeCoin.xy) * _HordeCoin.z); [branch] if (all(ca >= 0) && all(ca < 31)) { float4 qui = _HordeCases[ca.y * 31 + ca.x]; [loop] for (int m = 0; m < 4; m++) for (uint u = (uint)qui[m]; u; u >>= 7) pose = max(pose, .55 * Gauss(distance(p, _Horde[(u & 127) - 1].xy), .50)); }   // bodies darken the stone they stand on, even out of the moonlight: only those named by this cell of the grid, see Ecorce.Brumer
                float ombre; float3 c = Eclairage(k, s, true, Clair(Trouee(i.ws)) * t.ombre, ombre) * (1. - pose);
                [branch] if (eau > .01) { float F = eau * (.05 + .95 * pow(1. - saturate(dot(ride, v)), 3.5)); float3 e = c; [branch] if (lac < .999) e = lerp(c, Miroir(i.ws, reflect(-v, ride)), F); [branch] if (lac > .001) e = lerp(e, lerp(c, Lac(i.ws, v, px), eau), lac); c = e; } return float4(Doux(c) + feu, 1.);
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
