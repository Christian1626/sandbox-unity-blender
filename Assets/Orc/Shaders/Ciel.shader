// Night sky (in act 1: the Moon is cracked, and the castle stands on the horizon, see blender/acte1_ciel/scripts): gradient, twinkling stars, slow clouds edged with silver, mountains in the mist, and a moon where the shadow light comes from, far behind the air: a photograph veiled by drifting clouds. _Photo: the real Moon (NASA, CGI Moon Kit), see blender/acte1_ciel/scripts/lune.py.
Shader "Orc/Ciel"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Photo ("Lune vue de loin : entiere (R), fendue (G)", 2D) = "black" {}  [NoScaleOffset] _Chateau ("Chateau : couverture, lumiere, distance", 2D) = "black" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Background" "RenderType" = "Background" "PreviewType" = "Skybox" }
        Cull Off  ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Ciel.hlsl"
            #include "Tornade.hlsl"
            #include "Acte1_Gouffre.hlsl"
            TEXTURE2D(_Chateau); SAMPLER(sampler_Chateau); TEXTURE2D(_Photo); SAMPLER(sampler_Photo);
            struct V { float4 cs : SV_POSITION; float3 d : TEXCOORD0; };
            V vert(float4 p : POSITION) { V o; o.cs = TransformObjectToHClip(p.xyz); o.d = p.xyz; return o; }
            float3 Hash(float3 p) { p = float3(dot(p, float3(127.1, 311.7, 74.7)), dot(p, float3(269.5, 183.3, 246.1)), dot(p, float3(113.5, 271.9, 124.6))); return frac(sin(p) * 43758.5453); }
            /// One star at most per cell. Never thinner than a pixel, with the same total light: no flicker when the camera turns.
            float3 Etoiles(float3 d, float ech, float seuil, float force, float pxd)
            {
                float3 p = d * ech, c = floor(p), h = Hash(c), h2 = Hash(c + 17.); float px = pxd * ech * .6, r = max(.05, px), e = length(p - c - .5 - (h - .5) * .7);
                float s = step(seuil, h2.x) * exp(-e * e / (r * r)) * (.05 * .05) / (r * r) * (.35 + h2.y * h2.y * 2.5) * (.75 + .25 * sin(_Time.y * (1.5 + h2.z * 4.) + h.x * 50.)); return s * force * lerp(float3(.62, .78, 1.), float3(1., .86, .68), h2.z * h2.z);
            }
            /// The moon as a photograph taken through the air: only light to add to the sky. Its cracks (act 1) have the colour of the air in front, never darker. a: inside the disc, no star shines through.
            /// u: place in the disc, of radius 1. The thicker air low down takes a fifth away at its foot. Its highlands stay well below white once graded: a photograph keeps the detail of the disc.
            #define AIR_LUNE float3(.020, .026, .036)               // light spread by the damp air right in front of the disc and around it
            float4 Lune(float2 u, float devant, float px)
            {
                float4 o = 0.; [branch] if (max(abs(u.x), abs(u.y)) < 1.25 && devant > 0.)
                {
                    float2 s = SAMPLE_TEXTURE2D_LOD(_Photo, sampler_Photo, u / 2.5 + .5, max(log2(px * 1024. / 2.5), 0.)).rg; float k = _ActeCarteV.w > .5 ? s.g : s.r;
                    o = float4(lerp(float3(.66, .80, 1.), float3(.89, .94, 1.), saturate(k * 1.5)) * k * lerp(.80, 1., saturate(u.y * .5 + .5)), saturate((1. - length(u)) / px + .5));
                }
                return o;
            }
            /// Thin clouds drawn out by the wind, that cross the disc and its glow in one piece. u: as above; the picture of the sky barely turns there.
            float Voile(float2 u, float l)
            {
                float2 p = float2(u.x * .62 + u.y * .24 - _Time.y * .042, u.y * 1.35 - u.x * .30); float3 w = LIRE(float3(p * .55, _Time.y * .007 + 3.), l).xyz; p += w.xy * float2(.9, .8); float n = LIRE(float3(p, _Time.y * .010), l).x + .55 * LIRE(float3(p * 2.1 + 5., _Time.y * .016), l + 1.).y;
                p += n * float2(.10, .16); return Lis(n + .30 * LIRE(float3(p * 4.6 + 2., 7.), l + 2.).z + .15 * LIRE(float3(p * 10.3, 4.), l + 3.).x + .30 * w.z, -.34, .46);
            }
            /// Ridges on the horizon, the furthest first: slope of the skyline seen in this direction.
            float Crete(float2 a, float graine, float bas, float haut, float ech) { float n = 1. - abs(LIRE(float3(a * ech, graine), 0).x) * 1.5 + LIRE(float3(a * ech * 2.7, graine + 4.), 0).y * .34 + LIRE(float3(a * ech * 8., graine + 7.), 0).z * .12 + LIRE(float3(a * ech * 27., graine + 2.), 0).x * .045; return bas + haut * n * (.55 + .9 * saturate(LIRE(float3(a * ech * .4, graine + 1.), 0).w + .4)); }
            /// Broken line of a bolt: straight pieces, sharp corners.
            float Zig(float y, float n, float g) { float k = floor(y * n); return lerp(Hash(float3(k, g, n)).x, Hash(float3(k + 1., g, n)).x, frac(y * n)) - .5; }
            float4 frag(V i) : SV_Target
            {
                // l, the moon: on the side of the shadow light, but lower to stay in sight
                float3 d = normalize(i.d), l = normalize(float3(_MainLightPosition.x, length(_MainLightPosition.xz) * .36, _MainLightPosition.z)); float h = max(d.y, 0.), m = dot(d, l);
                float3 c = lerp(BAS_NUIT, HAUT_NUIT, pow(saturate(h * 1.5), .6)), mont = 0.; float2 q = d.xz / (h + .22), a2 = d.xz / max(length(d.xz), 1e-4), vent = _Time.y * float2(.006, .003); float3 pn = float3(q * .9 + vent, _Time.y * .01); float couvre = 0., pente = d.y / max(length(d.xz), 1e-4), angle = 2. / (abs(UNITY_MATRIX_P._m11) * _ScreenParams.y), pxd = 1.41 * angle, pxp = angle * (1. + pente * pente),
                    // size of a pixel from the lens, not from ddx: the compiler moves ddx into the branches below, where it is wrong along their edge and draws a line across the sky
                    s1 = h + .22, niv = log2(7.2 * angle * (1. + .22 * h) / (s1 * s1));
                float3 xl = normalize(cross(float3(0, 1, 0), l)); float2 lu = float2(dot(d, xl), dot(d, cross(l, xl))) / RAYON_LUNE; m = min(m, cos(RAYON_LUNE));      // the glow lies in front of the disc: as bright on it as along its edge
                float halo = pow(saturate(m), _ActeCarteV.w > .5 ? 460. : 900.) * .30 + pow(saturate(m), 60.) * .030 + pow(saturate(m), 8.) * .010;
                // a storm far behind the mountains, silent: one flash in two beats every nine seconds, somewhere around. eclair: the glow, trait: the bolt
                float eclair = 0., trait = 0., te = _Time.y / 9., fe = frac(te) * 9.;
                [branch] if (fe < .9)
                {
                    float3 z = Hash(float3(floor(te), 11., 5.)); float s, k0; sincos(z.x * TWO_PI, s, k0); float cote = a2.x * k0 - a2.y * s, bat = (exp(-fe * 9.) + .8 * step(.30, fe) * exp(-(fe - .30) * 6.)) * (1. - Lis(fe, .65, .9)) * step(0., a2.x * s + a2.y * k0), w = max(angle * 1.2, .0012);
                    eclair = bat * exp(-cote * cote * 5.) * exp(-max(pente, 0.) * 3.2);
                    // the trunk, then a fork that leaves it halfway down and dies out
                    float g = z.y * 90., x = cote - (Zig(pente, 13., g) * .075 + Zig(pente, 47., g) * .022 + Zig(pente, 140., g) * .007), part = .26 - pente, y = x - part * (z.z > .5 ? .55 : -.55) - Zig(pente, 60., g + 9.) * .018, haut = 1. - Lis(pente, .30, .46), fin = step(0., part) * saturate(1. - part / .15);
                    trait = bat * ((exp(-x * x / (w * w)) * (.0012 / w) + .10 * exp(-abs(x) * 55.)) * haut + (exp(-y * y / (w * w * .5)) * (.0012 / w) * .55 + .04 * exp(-abs(y) * 70.)) * fin);
                }
                // act 1: the castle on its hill, in front of the mountains. Its foot sinks into the ground as he comes near: the real gate stands on the plain
                float chateau = 0., aube = 0.;
                [branch] if (_ActeChateau.w > .001 && _ActeCarteV.w > .5)
                {
                    float z = _ActeChateau.z, face = dot(a2, _ActeChateau.xy); aube = _ActeChateau.w * exp(-(1. - face) * .55 / (z * z)) * Lis(face, 0., .3); float x = (a2.x * _ActeChateau.y - a2.y * _ActeChateau.x) / max(face, .05); float2 k = float2(.5 + x / (4. * z), pente / (2. * z) + .22 * Lis(z, .13, .25) - .005);
                    [branch] if (face > .1 && k.x > 0. && k.x < 1. && k.y > -.2 && k.y < 1.)
                    {
                        float3 m = SAMPLE_TEXTURE2D_LOD(_Chateau, sampler_Chateau, float2(k.x, max(k.y, .002)), max(log2(pxp * 1024. / (2. * z)), 0.)).rgb; float lune = pow(saturate(dot(a2, l.xz / max(length(l.xz), 1e-4)) * .5 + .5), 5.), pied = exp(-max(k.y - .06, 0.) * 7.5);
                        chateau = m.r * _ActeChateau.w; mont = chateau * (lerp(float3(.0024, .0038, .0076), float3(.0076, .0114, .0205), m.b * .75) * (.45 + 1.5 * m.g) * (1. + .6 * lune) + BRUME_NUIT * (.30 + .8 * lune) * pied); couvre = chateau; aube *= 1. - chateau * (1. - pied); chateau *= Lis(k.y, .10, .55);
                    }
                }
                // the ridges first, the nearest before the others: what they hide is not worked out
                [branch] if (d.y < .30 && d.y > -.02)
                {
                    float face = pow(saturate(dot(a2, l.xz / max(length(l.xz), 1e-4)) * .5 + .5), 5.);
                    [unroll] for (int k = 2; k >= 0; k--) { [branch] if (couvre < .995) { float y = Crete(a2, 3. + k * 5., .035 - .012 * k, .150 - .042 * k, 1.5 + 1.1 * k), dedans = saturate((y - pente) / pxp + .5) * (1. - couvre), fond = saturate((y - pente) / .10); mont += dedans * (lerp(float3(.0125, .0180, .0315), float3(.0040, .0062, .0120), k * .5) * (1. + 1.5 * face * exp(-fond * 9.)) + BRUME_NUIT * (.30 + .8 * face) * fond * (1. - .28 * k)); couvre += dedans; } }      // darker as they come closer, drowned at their feet
                }
                [branch] if (couvre < .995)
                {
                    float3 e = Etoiles(d, 60., .82, 1.6, pxd) + Etoiles(d, 110., .80, .7, pxd); float n = BruitN(pn, 5, .55, niv), nuage = Lis(n, .44, .74), lueur = halo;
                    float dehors = max(length(lu) - 1., 0.); float4 L = Lune(lu, dot(d, l), angle / RAYON_LUNE); c += e * (1. - nuage) * (1. - L.a) + halo * float3(.60, .76, 1.) + AIR_LUNE * exp(-dehors * 3.2) + L.rgb;
                    // a shooting star now and then
                    float tf = _Time.y / 5.5, f = frac(tf) * 5.5; [branch] if (f < .75) { float3 z = Hash(float3(floor(tf), 3., 8.)); float s, k0; sincos(z.x * TWO_PI, s, k0); float3 A = normalize(float3(s, lerp(.22, .62, z.y), k0)), D = normalize(cross(A, float3(0, 1, 0)) * (z.z > .5 ? 1. : -1.) + float3(0, -.55, 0)), T = normalize(A + D * f * .75); float x = dot(T - d, D), y = dot(d, normalize(cross(A, D))) + step(dot(d, T), 0.), w = max(pxd * .9, .0011); c += float3(.75, .88, 1.) * step(0., x) * exp(-x * 14.) * exp(-y * y / (w * w)) * (.0011 / w) * 1.6 * sin(f / .75 * PI) * (1. - nuage) * (1. - L.a); }
                    [branch] if (nuage > .002 || n > .38) { float2 v = l.xz / (l.y + .22) - q; float n2 = BruitN(pn + float3(v / max(length(v), .01) * .117, 0.), 5, .55, niv), pres = saturate(m); lueur += saturate((n - n2) * 5.) * Lis(n, .40, .56) * (pow(pres, 24.) * .16 + pow(pres, 5.) * .040 + .004) + pow(pres, 220.) * .06; }      // the side of the clouds turned to the moon is silver
                    c = lerp(c, float3(.011, .015, .026) * (.5 + n) + lueur * float3(.8, .9, 1.) * .9, nuage * .72) + float3(.52, .62, 1.) * (eclair * (.10 + .75 * Lis(n, .38, .70)) + trait * 2.2 * (1. - nuage * .5));
                    [branch] if (m > .90)
                    {
                        float v = Voile(lu, max(niv - 1., 0.)) * Lis(m, .90, .955);
                        c = c * exp(-v * 2.1) + v * (1. - .42 * v) * (float3(.62, .76, 1.) * (.300 * exp(-dehors * 1.5) + .060 * exp(-dehors * .45)) + float3(.95, .80, .62) * .020 * Gauss(dehors - .95, .38));      // thin cloud shines around the moon, thick cloud hides it
                    }
                }
                c = c * (1. - couvre) + mont; if (aube > .001) c += BRUME_NUIT * .75 * aube * exp(-max(pente, 0.) / (1.5 * _ActeChateau.z));      // the mist glows behind the castle, or it would drown in the mountains
                // the tornado of the orc winds the clouds above it: a flat disc seen from below, arms that turn, red near the column
                [branch] if (_TorPied.w > .01)
                {
                    float2 x = (_WorldSpaceCameraPos.xz + d.xz * min((24. - _WorldSpaceCameraPos.y) / max(d.y, .02), 260.)) / _SortT - _TorPied.xy; float r = max(length(x), 1.), a = 16. * (atan2(x.y, x.x) - _TorForme.w * .35) * .1591549, lr = log(r); float2 w = LIRE(float3(a, lr * 2.2 + a, _Time.y * .06), 0).xy;
                    float bras = Lis(LIRE(float3(a + w.x * .5, lr * 5. + 2. * a + w.y, 6.), 0).x + .55 * w.x + .35 * LIRE(float3(2. * a, lr * 12. + 4. * a, 2.), 0).y, -.28, .50), f = _TorPied.w * Lis(d.y, .02, .16) * (1. - Lis(r, 70., 240.)); c = lerp(c, float3(.007, .009, .015) + FEU_TOR * bras * bras * _TorVent.z * (.26 * exp(-r * .020) + .020), f * (.35 + .60 * bras));
                }
                float bancs = Bruit(float3(d.xz / max(length(d.xz), 1e-4) * 3.1, h * 5. + _Time.y * .012), 1., 4, .55); return float4(lerp(c, Dessous(d) + halo * float3(.35, .45, .6) + eclair * float3(.075, .092, .150), exp(-h * lerp(4., 17., Lis(bancs, .3, .7))) * (1. - .74 * chateau)), 1.);   // banks of mist of uneven height
            }
            ENDHLSL
        }
    }
}
