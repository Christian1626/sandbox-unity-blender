// Unlit combat effects, ported node for node from orc_blademaster_opus_vfx/scripts/shaders.py. One keyword per Blender material.
Shader "Orc/FX"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}
        _T ("Temps (images)", Float) = 0  _Graine ("", Float) = 0  _Longueur ("", Float) = 1  _Vie ("", Float) = 1  _Force ("Force", Float) = 1  _Opacite ("", Float) = 1
        _Trou ("", Float) = 0  _Trait ("", Float) = 0  _T0 ("", Float) = 0  _Rayon ("", Float) = 1  _Chaleur ("", Float) = 1  _Teinte ("", Float) = .5  _Tete ("", Float) = 1
        _Lueur ("", Float) = 0  _Fondu ("", Float) = 1  _Avance ("", Float) = 0  _Imp ("", Vector) = (0,0,0,0)
        _Gravite ("", Float) = 0  _Frein ("", Float) = 1  _Etirement ("", Float) = 0  _Grossit ("", Float) = 0  _SolY ("", Float) = 0  _Turbulence ("", Float) = 0  _Panneau ("", Float) = 0  _Suivre ("", Float) = 0  _Boucle ("", Float) = 0
        _OpFum ("", Float) = .8  _LueurFum ("", Float) = 1  _FumC ("", Vector) = (0,0,0,0)  _FumS ("", Vector) = (0,0,0,0)  _Froid ("Palette : 1 froide, 2 or", Float) = 0  _Coeur ("Filaments du feu", Float) = 0
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha  ZWrite Off  Cull Off      // premultiplied: additive layers return alpha 0
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local _ _V_CARTE _V_GRAIN _V_RUBAN
            #pragma shader_feature_local _G_PLAT _G_PLAT_SOMBRE _G_ARC _G_ARC_SOMBRE _G_FIL _G_FEU _G_FUMEE _G_HALO _G_ETOILE _G_COURONNE _G_COURONNE_SOMBRE _G_ONDE _G_SUIE _G_LAVE _G_FISSURE _G_COLONNE _G_ECLAIR _G_ECLAIR_FROID _G_AURA _G_ETINCELLE _G_TRAINEE _G_VOILE
            #include "FxCommun.hlsl"
            float3 Teinter(float x) { return _Froid > 1.5 ? PalOr(x) : _Froid > .5 ? PalFroid(x) : Pal(x); }
            #define Pal(x) Teinter(x)
            struct A { float4 pos : POSITION; float3 n : NORMAL; float4 u0 : TEXCOORD0; float4 u1 : TEXCOORD1; float4 u2 : TEXCOORD2; float4 u3 : TEXCOORD3; };
            struct V { float4 cs : SV_POSITION; float3 obj : TEXCOORD0; float4 uv : TEXCOORD1; float3 ws : TEXCOORD2; float3 n : TEXCOORD3; };

            float4 _OrcVue;                                                         // chest of the orc, w = 1 when the camera stands behind it
            V vert(A i)
            {
                V o; o.uv = i.u0; o.n = TransformObjectToWorldNormal(i.n); o.obj = EnBlender(i.pos.xyz); o.uv.z = i.u1.x;
            #if defined(_V_GRAIN)
                float3 n; Grain g = Balistique(EnBlender(i.pos.xyz), i.u0.xyz, i.u1, i.u2, i.u3.xyz, n, i.n); o.ws = TransformObjectToWorld(EnUnity(g.pos));
                o.obj = i.u0.xyz; o.uv = float4(i.u0.xy, g.age, i.u2.w);
            #elif defined(_V_CARTE)
                // camera-facing card, moved towards the camera by _Avance so that it never cuts the floor
                float3 c = TransformObjectToWorld(float3(0, 0, 0)), vue = _WorldSpaceCameraPos - c; float d = length(vue), ech = length(mul((float3x3)UNITY_MATRIX_M, float3(1, 0, 0)));
                float3 q = EnBlender(i.pos.xyz) * ech;
                // sized for the video, 13.5 m away: same size in the world at any zoom, and the card never passes the camera
                float av = min(_Avance * _OrcT, d * .37), libre = dot(c - _OrcVue.xyz, -vue / d); if (_OrcVue.w > .5 && libre > .5 * _OrcT) av = min(av, max(libre - .9 * _OrcT, 0.));   // a flash beyond the orc stays behind its back
                q *= 13.5 / (13.5 - _Avance) * (d - av) / d;
                o.ws = c + vue / d * av + UNITY_MATRIX_V[0].xyz * q.x + UNITY_MATRIX_V[1].xyz * q.y;
            #elif defined(_V_RUBAN)
                float3 c = TransformObjectToWorld(i.pos.xyz), t = TransformObjectToWorldDir(i.n, false); o.ws = c + normalize(cross(t, _WorldSpaceCameraPos - c) + 1e-6) * i.u0.x * _OrcT;
            #else
                o.ws = TransformObjectToWorld(i.pos.xyz);
            #if defined(_G_AURA)
                o.obj = float3(i.u0.xy, i.u1.x);
            #endif
            #endif
                o.cs = TransformWorldToHClip(o.ws);
            #if defined(_G_VOILE)
                o.cs = float4(i.u0.xy, UNITY_NEAR_CLIP_VALUE, 1.);                          // the whole screen
            #endif
                return o;
            }
            float Ras(V i) { return _OrcVue.w > .5 ? Lis(i.ws.y, 0., 1.1 * _OrcT) : 1.; }                       // behind the orc the big flashes cross the floor: melt them into it
            float4 Add(float3 c, float f) { return float4(c * f, 0.); }
            float4 Couvre(float3 c, float f, float a) { a = saturate(a); return float4(c * f * a, a); }

            /// Bright layers go to a warm white. Clipped channel by channel, orange turns to lemon yellow.
            float3 Vif(float3 c) { float m = max(c.r, max(c.g, c.b)); return m <= 1. ? c : lerp(c / m, 1., saturate((m - 1.) * .20)) * (1. + (m - 1.) * .22); }

            // ---- filaments stretched along the motion
            struct Fila { float u, v, v2, age, ne, f1, f2; };
            Fila Filaments(V i)
            {
                Fila f; f.u = i.uv.x; f.v = i.uv.y; float a = (_T - i.uv.z) / _Vie; f.ne = step(-.001, a); f.age = saturate(a); float s = f.u * _Longueur;
                float onde = Bruit(float3(s * .8, f.v * 1.6, _Graine), 1., 2, .55) - .5; f.v2 = f.v + onde * (.10 + f.age * .28);
                f.f1 = Bruit(float3(s * .42 - _T * .03, f.v2 * 8., _Graine), 1., 4, .6); f.f2 = Bruit(float3(s * .9 - _T * .08, f.v2 * 30., _Graine + 9.), 1., 3, .6); return f;
            }
            float Bout(Fila f) { return 1. - Lis(f.u, .8, 1.) * Lis(f.age, .03, .22); }              // the front edge is sharp on the blade, then melts once the blade is gone
            // ---- eroded puffs
            struct Bouf { float2 p; float r, ag, n, d, sol, l; float3 q; };
            Bouf Bouffee(V i, float erosion)
            {
                Bouf b = (Bouf)0; b.p = i.uv.xy; b.r = length(b.p); b.ag = saturate(i.uv.z); float g = i.uv.w; [branch] if (b.r * 1.22 + b.ag * erosion - .44 >= 1. || i.ws.y <= 0. || b.ag >= 1.) return b;      // empty whatever the noise says
                float3 q = float3(b.p * float2(1.15, .62), 0.) + float3(g * 13., g * 7. - b.ag * .75, g * 3. + b.ag * .5); q += (BruitCoul(q, 1.7, 2, .55) - .5) * .95; b.q = q;
                q *= 2.1; b.l = Niveau(q); b.sol = Lis(i.ws.y, 0., .22 * _OrcT); b.n = 0.; float vide = b.r * 1.22 + b.ag * erosion - .44;
                // two octaves out of seven tell where the puff is surely empty: 2.539 is the sum of all the weights, .42 what the other five can add
                float s = LIRE(q, b.l).x + .62 * LIRE(q * 2., b.l + 1.).x; b.d = Lin(.5 * (s + .42) / 2.539 + .5, .30, .72) - vide;
                [branch] if (b.d > 0. && b.sol > 0.) { b.n = BruitN(q, 6, .62, b.l); b.d = Lin(b.n, .30, .72) - vide; } return b;
            }
            // ---- radial layers on the floor
            struct Ray { float r, st, ne, k; };
            Ray Rayons(V i, float f1, float f2)
            {
                Ray o; float2 p = i.obj.xy; o.r = length(p); float3 d = float3(p / max(o.r, 1e-5), 0.);
                o.st = Bruit(d * f1 + float3(_Graine, 0., o.r * .55), 1., 4, .62) * .55 + Bruit(d * f2 + float3(0., _Graine, o.r * 1.2), 1., 3, .6) * .45;
                float k = (_T - _T0) / _Vie; o.ne = step(-.001, k); o.k = saturate(k); return o;
            }
            float Rai(float a, float b, float l, float w) { return exp(-a * l) * Gauss(b, .002 + (1. - saturate(a)) * w); }
            float3 Hash3(float3 p) { p = float3(dot(p, float3(127.1, 311.7, 74.7)), dot(p, float3(269.5, 183.3, 246.1)), dot(p, float3(113.5, 271.9, 124.6))); return frac(sin(p) * 43758.5453); }
            float VoroBord(float3 x)
            {
                float3 n = floor(x), f = frac(x), mg = 0, mr = 0; float md = 8.; int a, b, c;
                for (a = -1; a <= 1; a++) for (b = -1; b <= 1; b++) for (c = -1; c <= 1; c++) { float3 g = float3(a, b, c), r = g + Hash3(n + g) - f; float d = dot(r, r); if (d < md) { md = d; mr = r; mg = g; } }
                md = 8.;
                for (a = -1; a <= 1; a++) for (b = -1; b <= 1; b++) for (c = -1; c <= 1; c++) { float3 g = mg + float3(a, b, c), r = g + Hash3(n + g) - f; if (dot(mr - r, mr - r) > 1e-5) md = min(md, dot(.5 * (mr + r), normalize(r - mr))); }
                return md;
            }

            float4 frag(V i) : SV_Target
            {
            #if defined(_G_ARC)
                Fila f = Filaments(i); float fil = max(Lin(f.f1 * f.f2, .17, .40), Lis(f.f1, .36, .60) * .62), bord = Lis(1. - f.v - (f.f1 - .42) * .55, 0., .10), d = fil * Lis(f.v, .02, .62) * bord;
                float seuil = _Trou + pow(f.age, 1.1) * .85; d = Lin(d, seuil, seuil + .38); float trait = Gauss(f.v2 - .84, .035) * Lis(f.f2, .36, .56) * saturate(1. - f.age * 2.2) * _Trait;
                float c = saturate(d * (1. - f.age * .62) + trait), fin = f.ne * Lis(f.u, 0., .10) * Bout(f) * (1. - Lis(f.age, .8, 1.)); return Add(Pal(.16 + c * .80), (c * .55 + c * c * .75) * _Force * fin);
            #elif defined(_G_ARC_SOMBRE)
                Fila f = Filaments(i); float fil = Lin(f.f1 * f.f2, .20, .36), bord = Lis(1. - f.v - (f.f1 - .42) * .7, 0., .12);
                float a = fil * Lis(f.v, .05, .5) * bord * Lis(f.age, .02, .25) * (1. - Lis(f.age, .45, 1.)) * f.ne * _Opacite * Lis(f.u, 0., .08) * Bout(f); return Couvre(Pal(Lis(f.f2, .5, .75) * .28), .55, a);
            #elif defined(_G_FIL)
                float a = (_T - i.uv.z) / _Vie, ne = step(-.001, a); a = saturate(a); float n = Bruit(float3(i.uv.x * 9., _Graine, _T * .05), 1., 3, .55), c = Lis(n, .28 + a * .4, .5 + a * .4) * (1. - a * .7);
                return Add(Pal(.20 + c * .55), c * _Force * ne * (1. - Lis(a, .7, 1.)));
            #elif defined(_G_FEU)
                Bouf b = Bouffee(i, .72); [branch] if (_Coeur > 0.) { float3 q = b.q * float3(7.4, 2.6, 3.); b.d -= _Coeur * .40 * (1. - Lin(BruitN(q, 3, .62, Niveau(q)), .30, .70)); }
                [branch] if (b.d <= 0. || b.sol <= 0.) return 0.; float T = saturate(.10 + b.d * (1.45 - b.ag * 1.55)), a = Lis(b.d, 0., .24) * Lis(T, .16, .44) * (1. - Lis(b.ag, .6, 1.)) * b.sol; return Couvre(Pal(T), .5 + T * T * 1.5, a);
            #elif defined(_G_FUMEE)
                Bouf b = Bouffee(i, .45); [branch] if (b.d <= 0. || b.sol <= 0.) return 0.; float n2 = BruitN((b.q + float3(-.10, .16, 0.)) * 2.1, 6, .62, b.l), pl = dot(b.p, float2(-.35, .55)), sh = saturate(.30 + pl * .55 + (b.n - n2) * 5.5);
                float a = Lis(b.d, 0., .42) * Lis(b.ag, 0., .10) * (1. - Lis(b.ag, .45, 1.)) * b.sol * _OpFum, gl = exp(-1.5 * distance(i.ws, _Imp.xyz) / _OrcT) * _Lueur * (.12 + (1. - sh) * 1.3) * _LueurFum;
                return Couvre(lerp(_FumS.rgb, _FumC.rgb, sh) + Pal(.55) * gl * 1.5, 1., a);
            #elif defined(_G_HALO)
                float3 p = i.obj; float r = length(p); float3 d = p / max(r, 1e-5); float n = Bruit(d * 3.4 + float3(0., 0., _T * .35), 1., 4, .65), c = saturate(Gauss(r / (.55 + n * .9), .42) * _Force * (1. - Lis(r, .7, 1.))); c *= Ras(i); return Add(Pal(.30 + c * .70), c * 1.15);
            #elif defined(_G_ETOILE)
                float x = i.obj.x, y = i.obj.y, xx = (x + y) * .7071, yy = (x - y) * .7071, r = length(i.obj.xy);
                float c = Rai(abs(x), y, 3.2, .011) + Rai(abs(y), x, 5., .010) + Rai(abs(xx), yy, 6., .008) * .7 + Rai(abs(yy), xx, 8., .008) * .6 + Gauss(r, .10) * 1.2; return Add(Pal(.55 + saturate(c) * .45), c * _Force * Ras(i) * (1. - Lis(r, .8, 1.)));
            #elif defined(_G_COURONNE) || defined(_G_COURONNE_SOMBRE)
                Ray a = Rayons(i, 5.5, 15.); float front = _Rayon * (1. - exp(-7. * a.k)), ex = front + (a.st - .5) * _Rayon * 1.15, m = Lis(ex - a.r, 0., .28) * Lis(a.r, a.k * .5, a.k * 1.2 + .35), th = .33 + a.k * .30, d = m * Lis(a.st, th, th + .16);
            #if defined(_G_COURONNE_SOMBRE)
                return Couvre(Pal(Lis(d, .7, 1.) * (.13 - a.k * .5)), .7, d * a.ne * (1. - Lis(a.k, .45, 1.)) * .92);
            #else
                float c = saturate(d * (1.25 - a.k * 1.5)); return Add(Pal(.2 + c * .75), c * c * _Force * a.ne * (1. - Lis(a.k, .6, 1.)));
            #endif
            #elif defined(_G_ONDE)
                { float k = (_T - _T0) / _Vie; [branch] if (k < -.001 || k >= 1. || length(i.obj.xy) > _Rayon * (1. - pow(1. - saturate(k), 2.6)) * 1.275) return 0.; }      // not born, over, or further than the noise can push the front: twenty of these discs lie on top of each other
                Ray a = Rayons(i, 4., 11.); float front = _Rayon * (1. - pow(1. - a.k, 2.6)), e = front + (a.st - .5) * front * .55 - a.r;
                float c = Lis(e, 0., .16) * exp(max(e, 0.) * -2.2 / (.15 + a.st * .7)) * Lis(a.st, .30, .62) * (1. - a.k); return Add(Pal(.3 + c * .6), c * _Force * a.ne);
            #elif defined(_G_SUIE)
                Ray a = Rayons(i, 4.5, 13.); return Couvre(float3(.0022, .0020, .0024), 1., Lis(.75 + a.st * 3. - a.r, 0., .8) * Lis(a.k, 0., .25) * a.ne * .82 * _Fondu);
            #elif defined(_G_LAVE)
                float3 p = i.obj; float r = length(p.xy); if (_Trait > .5) r += (Bruit(p, 1.6, 4, .6) - .42) * 1.7; float3 w = (BruitCoul(p, 2.6, 3, .55) - .5) * .5; float e = VoroBord((p + w) * 2.6), n = Bruit(p, 5., 4, .55), vein = exp(e * -3.2 / (.08 + _Chaleur));
                float fente = Gauss(p.x, .16) * Gauss(p.y, .85) * (.55 + n * .9), h = saturate((vein * 1.15 - r * .42) * (.15 + _Chaleur) + fente * pow(max(_Chaleur, 0.), .55) * .9);
                return Couvre(Pal(h), .05 + h * h * 2.6, (1. - Lis(r, 1.35, 1.62)) * _Fondu);
            #elif defined(_G_FISSURE)
                float n = Bruit(i.obj, 6., 3, .55), h = saturate((_Chaleur + (n - .5) * .9 - i.uv.x * .22) * (.35 + _Chaleur * .8)); return Couvre(Pal(h), .03 + h * h * 3., step(i.uv.x, _Tete) * _Fondu);
            #elif defined(_G_COLONNE)
                float k = saturate((_T - _T0) / _Vie), v = i.uv.y, an = i.uv.x * 6.28318, c = cos(an) * 1.5, s = sin(an) * 1.5;
                float n1 = Bruit(float3(c + _Graine, s, v * 1.5 - _T * .22), 1., 4, .6), n2 = Bruit(float3(c * 3.4, s * 3.4 + _Graine, v * 2.6 - _T * .42), 1., 3, .6), d = n1 * 1.15 + n2 * .75 - v * .80 - (.30 + k * .75);
                float f = 1. - Lis(Facing(normalize(i.n), normalize(_WorldSpaceCameraPos - i.ws), .5), .35, 1.); c = saturate(d * 2.4) * f; return Add(Pal(.18 + c * .8), (c * .4 + c * c * .9) * _Force * (1. - Lis(k, .42, .85)) * Lis(v, 0., .16));
            #elif defined(_G_ECLAIR)
                return Add(Pal(_Teinte), _Force);
            #elif defined(_G_ECLAIR_FROID)
                return Add(FROID, _Force);
            #elif defined(_G_AURA)
                float n = Bruit(i.obj + float3(0., 0., _T * -.12), 7., 4, .6), f = 1. - Facing(normalize(i.n), normalize(_WorldSpaceCameraPos - i.ws), .35), c = saturate((Lis(n, .35, .65) + f * .25) * _Opacite); return Add(Pal(.3 + c * (_Teinte - .3)), c * 1.3);
            #elif defined(_G_ETINCELLE)
                float a = saturate(i.uv.z); return Add(Vif(Pal(lerp(.74, .36, a) - _Coeur * .20 * (1. - a)) * lerp(2.2 - _Coeur * .8, 1.3, a) * (_Froid > 1.5 ? .42 : 1.)), 1. - Lis(a, .55, 1.));      // both faces of a needle add up: full strength, gold turned to lemon
            #elif defined(_G_TRAINEE)
                // body of fire on a ribbon: torn tail, cutting edge at side 1 (or in the middle when _Trait is 1), black rags around it
                float a = (_T - i.uv.z) / _Vie, ne = step(-.001, a); a = saturate(a); float s = i.uv.y * _Longueur, v = i.uv.w; float3 g = BruitCoul(float3(s * .55 - _T * .05, v * .8, _Graine), 1., 2, .55) - .5;
                float n1 = Lin(Bruit(float3(s * .45 - _T * .07, v * 1.7 + g.x * 2.4, _Graine), 1., 4, .62), .25, .75), n2 = Lin(Bruit(float3(s * .8 - _T * .12, v * 6. + g.y * 3., _Graine + 7.), 1., 3, .6), .25, .75);
                float x = lerp(v, 1. - 2. * abs(v), _Trait), corps = Lis(x, -1., .3) * (1. - Lis(x + (n1 - .5) * .35, .75, 1.) * (1. - _Trait)), e = corps * (.55 + .65 * n1 + .40 * n2) - _Trou - (.34 + 1.05 * pow(a, 1.2));
                float coeur = Gauss(x - lerp(.58, 1., _Trait) + (n1 - .5) * .30, .11) * Lis(e, .05, .45) * saturate(1. - a * 2.), c = saturate(e * 1.45) * lerp(.42, 1., Lis(n2, .15, .75)), fin = ne * Lis(i.uv.y, 0., _Rayon) * Lis(a, 0., .03 + .10 * abs(v - .5)), sombre = Lis(e, -.40, -.05) * (1. - Lis(e, .02, .26)) * Lis(corps, .05, .4) * (1. - Lis(a, .5, 1.)) * _Opacite * fin;
                return float4(Vif(Pal(.27 + c * .38 + coeur * .5) * (c * .75 + c * c * .8 + coeur * .9) * _Force) * fin + Pal(.05) * .5 * sombre, saturate(sombre));
            #elif defined(_G_VOILE)
                return Couvre(float3(.0010, .0008, .0016), 1., _Opacite * (.62 + .38 * Lis(length(i.uv.xy), .2, 1.2)));
            #elif defined(_G_PLAT_SOMBRE)
                return Couvre(Pal(_Teinte), _Force, _Opacite);
            #else
                return Add(Pal(_Teinte), _Opacite * _Force);
            #endif
            }
            ENDHLSL
        }
    }
}
