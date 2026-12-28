// Dry grass in the joints of the slabs, and dead leaves that fall (_H_FEUILLE). Nothing is stored: each tuft finds its place from its number, around the orc, and asks the world whether it may grow there. Real blades, no cut-out picture.
Shader "Orc/Herbe"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _BaseMap ("Couleur du sol", 2D) = "white" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry+10" "RenderType" = "Opaque" }
        Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #pragma multi_compile_local _ _H_FEUILLE
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Acte1_Eclat.hlsl"
        #include "Sillon.hlsl"
        #include "Vent.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); float4 _Centre;                  // x, z: what the grass follows; side of the square; height of the box of leaves
        struct A { float3 pos : POSITION; uint id : SV_InstanceID; };                    // side (-1 to 1), place along the blade (0 to 1), number of the blade
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float feu : TEXCOORD3; };      // c: colour, light that gets down to there

        /// Dark in the joints of the slabs: the bake of the floor read as Sol.shader lays it, closest cell only.
        float Pierre(float2 p, float4 lieu)
        {
            [branch] if (lieu.a > .1) { Pave o = Paver(p); if (Pose(o) > .5) return max(o.d - .02, 0.) * 1.2; }                       // act 1: joints of the paving
            float2 M = float2(17., 17. * 1.7320508), q = p + 1.1 * LIRE(float3(p * .55, 3.), 0).xy, a = round(q / M) * M, b = (floor(q / M) + .5) * M, a2 = a + float2(q.x < a.x ? -17. : 17., 0.), b2 = b + float2(q.x < b.x ? -17. : 17., 0.), c = a; float m = distance(q, a), l = distance(q, b); if (l < m) { m = l; c = b; } l = distance(q, a2); if (l < m) { m = l; c = a2; } l = distance(q, b2); if (l < m) c = b2;
            float3 k = frac(round(c).xyx * float3(.1031, .1030, .0973)); k += dot(k, k.yxz + 33.33); float t = dot(c, c) < 1. ? 0. : frac((k.x + k.x) * k.z) * TWO_PI, s, o; sincos(-t, s, o); float2 x = p - c; x = float2(o * x.x - s * x.y, s * x.x + o * x.y);
            return dot(SAMPLE_TEXTURE2D_LOD(_BaseMap, sampler_BaseMap, .5 - x / 32., 1.).rgb, .3333) / max(1. - Lis(length(x), 7.5, 14.2), .25);
        }
        /// Bodies part the grass: push, metres, and how flat it lies.
        float3 Fouler(float2 p)
        {
            float3 f = 0.; float2 d = p - _OrcVue.xz; float r = length(d), w = _OrcVue.w * (1. - Lis(r / _OrcT, .25, 1.0)); f += float3(d / max(r, .05) * w, w);
            [loop] for (int k = 0; k < _HordeN; k++) { d = p - _Horde[k].xy; r = dot(d, d); [branch] if (r > .8) continue; r = sqrt(r); w = 1. - Lis(r, .2, .88); f = max(f.z, w) == w ? float3(d / max(r, .05) * w, w) : f; } return f;
        }
        float4 _Foyer;                                                                    // foot of the slam, seconds since
        /// Fire of the slam in the grass: how much it burns, how charred it is.
        float2 Prendre(float2 p, float h, float g)
        {
            float r = distance(p, _Foyer.xz), zone = 1. - Lis(r, 4.6 + 2.2 * h, 6.4 + 2.6 * h), x = _Foyer.w - max(r - 2., 0.) * .17 - h * .4; [branch] if (_Foyer.w > 14. || zone < .01) return 0.;
            return zone * float2(Lis(x, 0., .15) * exp(-max(x, 0.) * lerp(.30, 1., g)), Lis(x, .05, .9) * (1. - Lis(_Foyer.w, 9.5, 14.)));
        }
        V Sommet(A i)
        {
            V o = (V)0; o.cs = float4(0, 0, -10, 1); uint n = i.id; float3 h = Hash3(n), g = Hash3(n + 50021u); float t = i.pos.y;
        #if defined(_H_FEUILLE)
            // a leaf: falls in a swing, lies on the stone for a while, starts again elsewhere
            float duree = lerp(13., 24., h.z), x = _Time.y / duree + g.x, tour = floor(x), f = x - tour; float3 b = Hash3(n * 131u + (uint)(tour + 4000.)); float y = _Centre.w * (1. - f * 1.35), pose = step(y, 0.), age = max(f - .7407, 0.) * duree; y = max(y, 0.); float2 p = Replier(b.xy * _Centre.z + VENT_DIR * min(f, .7407) * duree * .55, _Centre.xy, _Centre.z);
            float a = f * duree * lerp(1.3, 2.4, g.y) + g.z * 6.; float2 so = Souffle(p); p += float2(sin(a), cos(a * .83)) * .38 * (1. - pose) + so * 1.6; y += dot(so, so) * .7 + .018; float taille = lerp(.034, .068, g.z) * Lis(f, 0., .06) * (1. - Lis(f, .93, 1.)) * Lis(distance(float3(p.x, y, p.y), _WorldSpaceCameraPos), 1.2, 3.) * (1. - Lis(max(abs(p.x - _Centre.x), abs(p.y - _Centre.y)), _Centre.z * .40, _Centre.z * .5)); float4 lieu = ActeSol(p); taille *= (1. - Lis(lieu.r, .15, .45) * (1. - Lis(y, .02, .30))) * (1. - .75 * lieu.g) * (1. - ActeVide(lieu)); if (taille < .001) return o;      // act 1: the lake swallows them, ash has few
            float3 ax = normalize(float3(sin(g.x * 40.), .0, cos(g.x * 40.))), ay = float3(ax.z, 0, -ax.x), up = float3(0, 1, 0); float vole = (1. - pose) + saturate(length(so) * 2.) * pose, r1 = sin(a) * 1.05 * vole, r2 = (a * .7 + g.y * 5.) * vole, s, c; sincos(r2, s, c); float3 u = ax * c + up * s, w = up * c - ax * s; sincos(r1, s, c); float3 e = ay * c + w * s; w = w * c - ay * s;
            float l = pow(max(t, 1e-3), .62) * pow(max(1. - t, 1e-3), 1.05) * 1.25 * (1. + .14 * sin(t * 26.)); float2 q = float2(i.pos.x * l, t * 2. - 1.); o.ws = float3(p.x, y, p.y) + (e * q.x + u * q.y + w * (abs(q.x) * .55 + q.y * q.y * .25)) * taille; o.n = normalize(w - e * sign(q.x) * .5);
            o.c = float4(lerp(float3(.070, .036, .020), float3(.330, .180, .075), g.y * g.y) * lerp(1.2, .7, abs(i.pos.x)), 1.);
        #else
            float2 p = Replier(h.xy * _Centre.z, _Centre.xy, _Centre.z); float r = max(abs(p.x - _Centre.x), abs(p.y - _Centre.y)) / _Centre.z, bord = 1. - Lis(r, .38, .49); [branch] if (bord < .01) return o;
            float touffe = LIRE(float3(p * .21, 9.), 0).x + .5 * LIRE(float3(p * .9, 2.), 0).y, pousse = Lis(touffe + (h.z - .5) * .30, .02, .40); [branch] if (pousse < .05) return o;
            float2 m = p; float noir = 9.; float4 acte = ActeSol(p); [branch] if (ActeVide(acte) > .1) return o; [unroll] for (uint k = 0; k < 4; k++) { float2 q = p + (Hash3(n * 7u + k + 900001u).xy - .5) * .85; float e = Pierre(q, acte); if (e < noir) { noir = e; m = q; } } p = m;      // of four places, the one deepest in a joint
            float sec = 1. - Lis(noir, .018, .060); 
            [branch] if (_ActeCarteV.w > .5)                                              // act 1: bare earth lets it grow anywhere, ash chokes it
                { sec = max(sec, .85 * Lis(acte.b, .1, .7) * (1. - Lis(acte.a, .1, .5))) * (1. - .80 * Lis(acte.g + .3 * touffe, .15, .6)) * step(h.x * .7, 1. - .75 * acte.g); }
            pousse *= sec * bord * Intact(p); float eau = LIRE(float3(p * .15, 5.), 0).x + .45 * LIRE(float3(p * .47, 1.), 0).y + ActeEau(p, acte); pousse *= 1. - Lis(eau, .20, .34); [branch] if (pousse < .06) return o;
            uint nb = (uint)i.pos.z; float3 a = Hash3(n * 16u + nb + 77u), b = Hash3(n * 16u + nb + 300007u); float an = a.x * TWO_PI, s, c; sincos(an, s, c); float2 dir = float2(s, c); float L = lerp(.13, .46, a.y * a.y) * lerp(.75, 1.45, g.x * g.x) * lerp(.45, 1., pousse) * lerp(.25, 1., Lis(distance(float3(p.x, .2, p.y), _WorldSpaceCameraPos), .8, 3.6)), coude = lerp(.15, .75, a.z); float2 pris = Prendre(p, h.z, g.y); L *= 1. - .45 * pris.y;
            float3 pied = float3(p + dir * lerp(.01, .075, b.x), -.01).xzy, f = Fouler(pied.xz); pied.y = 0. - .01; float2 v = Vent(pied) * (1. + b.y * .5) + Souffle(pied.xz) * 1.1; float2 pen = dir * coude + v * 1.25 + f.xy * 1.9; float plie = length(pen); pen *= min(1., 1.35 / max(plie, 1e-3)); plie = min(plie, 1.35);
            float3 q = pied + float3(pen.x, 0, pen.y) * L * t * t * .75; q.y += L * (t - .38 * plie * plie * t * t * .62) * (1. - .55 * f.z); q.y = max(q.y, .012 * t); float3 tg = normalize(float3(pen.x * 1.5 * t, 1. - .47 * plie * plie * t, pen.y * 1.5 * t)), vue = normalize(_WorldSpaceCameraPos - q), cote = normalize(lerp(float3(dir.y, 0, -dir.x), normalize(cross(tg, vue)), .65));
            float px = distance(_WorldSpaceCameraPos, q) * 2. / (abs(UNITY_MATRIX_P._m11) * _ScreenParams.y), large = max(lerp(.0045, .0095, b.z), px * .62) * (1. - t * t * .92) * (1. + 1.6 * pris.x); o.ws = q + cote * i.pos.x * large; o.n = normalize(cross(cote, tg)); if (dot(o.n, vue) < 0.) o.n = -o.n; o.n = normalize(o.n + float3(0, .9, 0) + cote * i.pos.x * .5);
            float3 paille = lerp(float3(.105, .088, .052), float3(.335, .275, .160), b.y * .7 + g.z * .3); paille = lerp(paille, float3(.075, .074, .050), Lis(g.y, .55, .95) * (1. - t) * .6); o.c = float4(paille * lerp(.38, 1.15, t), lerp(.22, 1., t * .8 + .2 * bord));
            float brule = saturate(SillageSalve(p).x * 1.2 + SillageSalve(p).y * .5); o.c.rgb *= 1. - .85 * brule; o.feu = brule * t * (.6 + .6 * LIRE(float3(p * 3., _Time.y * 1.4), 0).x);
            // the slam sets it on fire: the flames run outwards, then it stays charred for a while
            o.feu = max(o.feu, pris.x * (.55 + .75 * t) * (1. + .7 * LIRE(float3(p * 4., _Time.y * 2.2 + b.x), 0).x)); o.c.rgb *= 1. - .92 * pris.y;
        #endif
            o.cs = TransformWorldToHClip(o.ws); return o;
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
            float4 frag(V i) : SV_Target
            {
                float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n), L = _MainLightPosition.xyz; if (dot(n, v) < -.2) n = -n; SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.albedo = i.c.rgb; s.occlusion = i.c.a; s.smoothness = .28; s.normalTS = float3(0, 0, 1);
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.;
                s.emission = s.albedo * (LueurLave(i.ws, n) + LueurEclat(i.ws, n) * 1.8); float ombre, lune = Clair(Trouee(i.ws)); float3 c = Eclairage(k, s, false, lune, ombre) * i.c.a;
                c += i.c.rgb * _MainLightColor.rgb * ombre * lune * i.c.a * (.35 + 2.2 * pow(saturate(dot(-v, L)), 3.)) * .55;                      // the moon shines through the blades
                return float4(Doux(c) + Incandescence(i.feu), 1.);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { return i.cs.z; }
            ENDHLSL
        }
    }
}
