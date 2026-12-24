// Moon beam of the Veuve. Default: the beam, a hollow cylinder of moon rock and light, worked out for each view ray inside a box. _DISQUE: glow, rings and seal around the globe it comes out of, see LunePierre.shader. _Lune: R rock, G relief, B veins, A engraving.
Shader "Orc/Rayon"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Lune ("Lune", 2D) = "black" {}  [Enum(UnityEngine.Rendering.CompareFunction)] _ZT ("ZTest", Float) = 8  [Enum(UnityEngine.Rendering.CullMode)] _Face ("Cull", Float) = 1 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha  ZWrite Off  ZTest [_ZT]  Cull [_Face]
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local _ _DISQUE
            #include "Ciel.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "OrcLumiere.hlsl"
            TEXTURE2D(_Lune); SAMPLER(sampler_Lune);
            float4 _Depart, _Axe, _Etat;                                               // start, and radius of the globe; direction; first and last lit metre, radius, strength
            float4 _Forme;                                                             // globe: drawn, filled, broken, power of the beam
            float _Temps;
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float2 u : TEXCOORD1; };
            V vert(float4 p : POSITION, float2 u : TEXCOORD0) { V o; o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); o.u = u * 2. - 1.; return o; }
            static const float3 LILAS = float3(.46, .43, 1.), ARGENT = float3(.80, .79, 1.);
            float Fil(float x, float l) { return l / (abs(x) + l); }                    // thin line where a field crosses zero, with a soft foot
        #if defined(_DISQUE)
            float4 _Palme;                                                             // middle of her palms, radius of the seal
            /// Around the globe (LunePierre.shader), all of it at its true depth: the glow, rings that pass in front and behind, and the seal that calls the stones.
            float4 frag(V i) : SV_Target
            {
                float3 o = _WorldSpaceCameraPos, v = normalize(i.ws - o), C = _Depart.xyz, D = _Axe.xyz, X = normalize(cross(float3(0, 1, 0), D)), Y = cross(D, X), w = o - C, c = 0.; float R = _Depart.w, T = _Temps, tc = -dot(w, v), d = length(w + v * tc), fait = _Forme.x, plein = _Forme.y, casse = _Forme.z, tir = _Forme.w;
                float fin = LinearEyeDepth(LoadSceneDepth(uint2(i.cs.xy)), _ZBufferParams) / max(dot(v, -UNITY_MATRIX_V[2].xyz), .01), hors = max(d - R, 0.), ici = saturate((fin - tc) / .15 + 1.) * step(0., tc);
                float3 bord = (w + v * tc) / max(d, 1e-3); float vif = Lis(LIRE(bord * 1.7 + float3(0, 0, T * 1.6), 0).x, -.35, .40);
                c += LILAS * (exp(-hors / (R * .055)) * lerp(.16, .55, vif) + exp(-hors / (R * .26)) * .13) * (.22 * plein + .85 * tir) * ici * (1. - Lis(d, R * 1.25, R * 1.75)) * (1. - casse);
                c += ARGENT * exp(-d / (R * .42)) * exp(-casse * 7.) * step(.001, casse) * .55 * ici;                    // the core goes out
                c += LILAS * exp(-max(d - R * lerp(.10, .66, fait), 0.) / (R * .13)) * .55 * fait * (1. - plein) * ici;      // the ember, before the stones close over it
                [unroll] for (int k = 0; k < 3; k++)
                {
                    // the closest point of the ring is looked for in its plane and on its sphere: a thin line from any angle
                    float s = k % 2 ? -1. : 1., rk = R * (1.20 + .15 * k), q2 = rk * rk - d * d, pli = .50 + .38 * k, az = T * (1.1 + .25 * k) * s + k * 1.9, sp, cp, sa, ca; sincos(pli, sp, cp); sincos(az, sa, ca); float3 N = D * cp + (X * ca + Y * sa) * sp, U1 = normalize(cross(N, Y)), U2 = cross(N, U1); float vn = dot(v, N), mieux = 0.;
                    [unroll] for (int f = 0; f < 3; f++)
                    {
                        float t = f < 2 ? tc + (f ? 1. : -1.) * sqrt(max(q2, 0.)) : -dot(w, N) / (abs(vn) < .01 ? .01 : vn); float3 p = (w + v * t) / rk; float x = f < 2 ? dot(p, N) + (q2 < 0. ? 9. : 0.) : length(p) - 1., tour = frac((atan2(dot(p, U2), dot(p, U1)) / TWO_PI + .5) * s + T * (.62 + .14 * k));
                        mieux = max(mieux, Gauss(x, .0042 + t * .0009 / rk) * pow(tour, 1.9) * Lis(1. - tour, 0., .03) * saturate((fin - t) / .04) * step(0., t) * (t < tc && d < R * 1.03 ? .30 : 1.));                    // fainter over the rock: it is the moon that one must see
                    }
                    c += lerp(LILAS, ARGENT, .45) * mieux * fait * (1. - casse) * (.40 + .60 * tir);
                }
                float vD = dot(v, D), t = dot(_Palme.xyz - o, D) / (abs(vD) < .02 ? .02 : vD); float3 p = o + v * t - _Palme.xyz; float2 u = float2(dot(p, X), dot(p, Y)) / _Palme.w; float r = length(u), px = t * .0011 / (_Palme.w * max(abs(vD), .1)), sa, ca; sincos(T * 1.4, sa, ca);
                float grav = SAMPLE_TEXTURE2D_LOD(_Lune, sampler_Lune, float2(ca * u.x - sa * u.y, sa * u.x + ca * u.y) * .5 + .5, log2(max(px * 512., 1.))).a, an = atan2(u.y, u.x) / TWO_PI + .5, trace = Lis(fait * 1.35 - frac(an + r * .8), 0., .10) * (1. - Lis(T, .46, .62)), choc = max(T - .62, 0.);
                c += (lerp(LILAS, ARGENT, .55) * grav * .85 + ARGENT * Gauss(r - .97, .010 + px) * .7) * (1. - Lis(r, .985, .985 + 2. * px)) * trace * saturate((fin - t) / .04) * step(0., t);
                c += lerp(ARGENT, LILAS, saturate(choc * 5.)) * Gauss(r - 1. - 7. * choc, .02 + px + choc * .22) * exp(-choc * 11.) * step(.0001, choc) * .8 * saturate((fin - t) / .04) * step(0., t);
                return float4(Doux(c), 0.);
            }
        #else
            /// Fibres of light that wind along the beam. p: around, along. g: noise texels that one pixel covers, for a pattern of one turn per unit.
            float Fibres(float2 cs, float z, float vit, float vrille, float graine, float l, float g)
            {
                float a = z * vrille - _Temps * vit * .35, s, c; sincos(a, s, c); float2 q = float2(c * cs.x - s * cs.y, s * cs.x + c * cs.y) * 1.5; float4 n = LIRE(float3(q * 1.6 + graine, z * .30 - _Temps * vit), log2(max(g * 2.4, 1.))), m = LIRE(float3(q * 4.1, z * .55 - _Temps * vit * 1.4 + graine), log2(max(g * 6.1, 1.)));
                return Fil(n.x + m.y * .40, l) * (1. - .75 * Lis(g, .25, 1.2)) * Lis(n.z + m.x * .4, -.30, .35);
            }
            /// The beam leaves the moon narrow and opens as it goes: of a constant width, perspective would sharpen it like a pencil.
            float Large(float z) { return lerp(.66, 1., Lis(z, 0., 1.8)) + .045 * max(z, 0.); }
            /// Its wall is never still: long swells that differ on each side, small ones over them, all carried by the flow.
            float Vivant(float2 cs, float z) { return Large(z) * (1. + .24 * LIRE(float3(cs * .9, z * .32 - _Temps * 3.6), 0).x + .10 * LIRE(float3(cs * 2.3 + 5., z * .95 - _Temps * 8.), 0).y); }
            float4 frag(V i) : SV_Target
            {
                float3 o = _WorldSpaceCameraPos, v = normalize(i.ws - o), D = _Axe.xyz, X = normalize(cross(float3(0, 1, 0), D)), Y = cross(D, X), w = o - _Depart.xyz; float3 O = float3(dot(w, X), dot(w, Y), dot(w, D)), U = float3(dot(v, X), dot(v, Y), dot(v, D));
                float fin = LinearEyeDepth(LoadSceneDepth(uint2(i.cs.xy)), _ZBufferParams) / max(dot(v, -UNITY_MATRIX_V[2].xyz), .01), z0 = _Etat.x, z1 = _Etat.y, R = _Etat.z, F = _Etat.w;
                float aa = max(dot(U.xy, U.xy), 1e-5), tc = -dot(O.xy, U.xy) / aa; float3 pc = O + U * tc; float d = length(pc.xy), pix = max(tc, 1.) * .0011;
                float2 dc = pc.xy / max(d, 1e-4); float Rc = R * Vivant(dc, pc.z), bord = d - Rc, long_ = lerp(4., 9., Lis(dot(-UNITY_MATRIX_V[2].xyz, D), .60, .92));      // from behind her the rock is squeezed by the perspective: longer pattern
                #define LONG(z) (Lis(z, z0 - .05, z0 + .10) * (1. - Lis(z, z1 - lerp(1.2, 5., Lis(z1, 9., 18.)), z1)))
                float3 c = 0.; float a = 0.;
                [branch] if (bord < R * .35)
                    [unroll] for (int k = 1; k >= 0; k--)                                                       // the far wall, then the near one over it
                    {
                        float Rk = Rc, t; float3 p; float2 cs; [unroll] for (int j = 0; j < 2; j++) { t = tc + (k ? 1. : -1.) * sqrt(max(Rk * Rk - d * d, 0.) / aa); p = O + U * t; cs = p.xy / max(length(p.xy), 1e-4); Rk = R * Vivant(cs, p.z); }      // the wall moves: walk to where it is
                        float l = LONG(p.z) * step(0., t) * saturate((fin - t) / .12 + .02 * k) * (1. - Lis(d / Rk, .88, 1.03)); [branch] if (l < .002) continue;
                        float s, q; sincos(p.z * .30 - _Temps * 1.3, s, q); float2 tors = float2(q * cs.x - s * cs.y, s * cs.x + q * cs.y);
                        float face = abs(dot(cs, U.xy)) / sqrt(aa), rase = pow(1. - face, 2.), nv = max(abs(dot(cs, U.xy)), .06), g = t * .0088 / (nv * Rk);
                        float nuee = Lis(LIRE(float3(cs * 1.2, p.z * .30 - _Temps * 4.6), log2(max(g * 1.2, 1.))).z + .55 * LIRE(float3(cs * 2.9, p.z * .75 - _Temps * 7.5), log2(max(g * 2.9, 1.))).w, -.30, .42), trait = saturate(LIRE(float3(tors * 4.2, p.z * .15 - _Temps * 3.), log2(max(g * 4.2, 1.))).x * 1.5 + LIRE(float3(tors * 9., p.z * .3 - _Temps * 5.), log2(max(g * 9., 1.))).y * .5 - .05); trait *= trait; l *= lerp(1., nuee, Lis(p.z, z1 - 8., z1 - 1.5));
                                                float2 uv = float2(atan2(cs.y, cs.x) / TWO_PI + _Temps * .11 + p.z * .03, (p.z - _Temps * 7.) / long_); float lod = clamp(log2(t * .0011 / nv * 350.) - .3, 0., 6.); float4 roc = SAMPLE_TEXTURE2D_LOD(_Lune, sampler_Lune, uv, lod); float bosse = roc.g - SAMPLE_TEXTURE2D_LOD(_Lune, sampler_Lune, uv + float2(.006, .008), lod).g;
                        float f1 = Fibres(cs, p.z, 4.2, .9, 0., .010, g), f2 = Fibres(cs, p.z, 6.5, -1.6, 7., .006, g), pres = exp(-(p.z - z0) * 1.6), tete = exp(-(z1 - p.z) * .8);
                        float3 e = lerp(float3(.020, .022, .050), float3(.40, .40, .56), roc.r * roc.r) * clamp(.62 + bosse * 16., .08, 1.7) * (k ? .50 : .85) * lerp(.45, 1.15, nuee);                                          // moon rock seen through light that comes and goes
                        e += LILAS * (rase * .38 + pres * .35 + tete * .35 + .10 * nuee) + ARGENT * (trait * lerp(.55, .95, rase) + rase * rase * .30 * nuee + f1 * .50 * (.25 + rase) + f2 * .40 + roc.b * .45); float ak = saturate((k ? .40 : .56) * lerp(.30, 1., nuee) + .30 * rase * nuee + .55 * trait + .35 * (f1 + f2)) * l;
                        c = c * (1. - ak) + e * l * lerp(.55, 1., nuee) * F; a = a * (1. - ak) + ak * F;
                    }
                // edge: burns here, fades there. Beyond it tongues of light tear off and lag behind the flow
                float hors = max(bord, 0.); float4 b1 = LIRE(float3(dc * 1.6, pc.z * .55 - _Temps * 6.5), 0), b2 = LIRE(float3(dc * 3.1 + hors * 1.4, pc.z * 1.1 - _Temps * 9. + hors * 5.), 0); float vif = Lis(b1.x + .5 * b2.y, -.12, .50), langue = Lis(b1.w + .7 * b2.x, -.02, .55), lh = LONG(pc.z) * step(0., tc) * saturate((fin - tc) / .35 + .3);
                c += (LILAS * (exp(-hors / .075) * lerp(.10, .34, vif) + exp(-hors / (.07 + .20 * langue)) * .30 * langue + exp(-hors / .45) * .035) * Lis(bord, -.05, .015) * (1. - Lis(d, 1.6, 2.6)) + ARGENT * Gauss(bord + .02, lerp(.055, .020, vif) + pix) * .55 * vif) * lh * F;
                // stray threads, further out than the beam
                float R2 = Rc * 1.20, k2 = R2 * R2 - d * d; [branch] if (k2 > 0.) { float t = tc - sqrt(k2 / aa); float3 p = O + U * t; c += ARGENT * Fibres(p.xy / R2, p.z, 7.5, 2.2, 13., .0045, t * .0088 / (max(sqrt(k2) / R2 * sqrt(aa), .06) * R2)) * Lis(LIRE(float3(p.z * .5 - _Temps * 4., p.xy * 2.), 0).w, .05, .4) * LONG(p.z) * step(0., t) * step(t, fin) * F * .45; }
                // three ribbons of light coil around it, clear of its wall, and run ahead: from behind her, sparks that fly away are only dots
                [branch] if (d < Rc * 1.75)
                    [unroll] for (int h = 0; h < 2; h++)
                    {
                        float Rh = Rc * 1.34, t; float3 p; [unroll] for (int j = 0; j < 2; j++) { t = tc + (h ? 1. : -1.) * sqrt(max(Rh * Rh - d * d, 0.) / aa); p = O + U * t; Rh = R * Large(p.z) * (1.30 + .16 * sin(p.z * .9 - _Temps * 5.)); }
                        float l = LONG(p.z) * step(0., t) * saturate((fin - t) / .25) * (1. - Lis(d / Rh, .90, 1.)); [branch] if (l < .002) continue;
                        float tour = frac((atan2(p.y, p.x) - _Temps * 7. + p.z * .62) / TWO_PI * 3.) - .5, n = LIRE(float3(p.xy / Rh * 1.4, p.z * .42 - _Temps * 4.4), 0).x, m = LIRE(float3(p.xy / Rh * 3.5, p.z * 1.1 - _Temps * 6.), 0).y, x = abs(tour + n * .10), px = t * .0011 * 3. / (TWO_PI * Rh * max(abs(dot(p.xy / Rh, U.xy)), .10));
                        float dur = Lis(n + m * .7, -.28, .30); c += (lerp(LILAS, ARGENT, .75) * Gauss(x, .012 + px) * .85 + LILAS * exp(-x / .055) * .20) * dur * l * F * (h ? .45 : 1.);
                    }
                // rings of light thrown forwards: bent, broken, they open as they go
                [unroll] for (int r_ = 0; r_ < 2; r_++) { float x = frac(_Temps * .62 + r_ * .5), z = z0 + .3 + 15. * x * (.45 + .55 * x), t = (z - O.z) / U.z; float2 p = O.xy + U.xy * t; float r = length(p), l = t * .0009; float2 e = p / max(r, 1e-4); float4 n = LIRE(float3(e * 1.1, r_ * 4. + _Temps * 1.6), 0); float rk = R * Large(z) * (1.18 + .40 * x) * (1. + .22 * n.x); c += lerp(ARGENT, LILAS, x) * (Gauss(r - rk, .010 + l) + .14 * Gauss(r - rk, .06)) * Lis(n.y, -.18, .28) * saturate((z1 - z) * 2.) * step(0., t) * step(t, fin) * Lis(x, 0., .05) * (1. - Lis(x, .55, 1.)) * F * .8; }
                clip(max(c.r, max(c.g, c.b)) + a - .002); return float4(Doux(c), saturate(a));
            }
        #endif
            ENDHLSL
        }
    }
}
