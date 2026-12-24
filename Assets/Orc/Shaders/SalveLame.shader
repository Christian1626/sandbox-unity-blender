// The crescents of the salvo at full definition, on flat grids bent in the vertex shader. Three kinds of sheet, _C2.w: 0 the blade, black glass still molten inside, its back cut in hooks like his sword; 1 a thin stroke of fire that crosses it; 2 the wake, fire lying along the flight that goes from white to red to black rags.
Shader "Orc/SalveLame"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha  ZWrite Off  Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #include "FxCommun.hlsl"
            #include "Salve.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #define LAME (_C2.w < .5)
            #define TRAIT (_C2.w < 1.5)
            float Fondre(float4 cs, float l) { return saturate((LinearEyeDepth(LoadSceneDepth(uint2(cs.xy)), _ZBufferParams) - cs.w) / l); }
            /// Metres to the right of the flight and along it, fixed to the arena: the wake stays where it was lit.
            float2 Fixe(int i, float2 p) { float2 f = _SalCap[i].xy; return float2(p.x * f.y - p.y * f.x, dot(p, f)); }
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float4 u : TEXCOORD1; };              // along the arc -1 to 1, across 0 to 1 (1 at the edge), metres along the arc, metres behind the edge
            // _C1.x: which crescent. _C2.y: way the sword went. Blade: _C2.x metres one tip is higher, _C2.z how much is open, _Tete its age in seconds.
            // Stroke: _C1.y metres behind the edge, _C1.z breadth, _C1.w metres higher, _C2.x its own tilt, _C2.z place of its head 0 to 1, _Tete its turn in radians.
            // Wake: _C1.y length (_Longueur that of the longest sheet: both cool together), _C1.z height of its tongues, _C1.w metres lower, _C2.z how far it has died out
            V vert(float4 p : POSITION, float2 g : TEXCOORD0)
            {
                V o; int i = (int)_C1.x; float4 F = _SalForme[i]; float u = g.y * 2. - 1., h = g.x, s = sin(u * 1.5) / .9975, R = .5 * (F.x + F.y); float3 w; float2 l;
                if (LAME) { float d = F.w * Galbe(s) * (1. - h); l = ArcSal(i, s, 1. - d / R); w.y = F.z + _C2.x * s - d * .16; o.u = float4(s, h, s * ARC_SAL * F.x, d); }
                else if (TRAIT) { float d = _C1.z * Galbe(s) * (1. - h), a = s + _Tete / ARC_SAL; l = ArcSal(i, a, 1. - (_C1.y + d) / R); w.y = max(F.z + _C1.w + _C2.x * a - d * .25, .08); o.u = float4(s, h, s * ARC_SAL * F.x, d); }
                else
                {
                    float a = u * 1.52, L = min(_C1.y * (1. - .5 * u * u), _SalPied[i].w + .9), d = L * pow(1. - h, 1.25), k = d / _C1.y; l = float2(sin(a) * F.x, (cos(a) - 1.) * F.y - d - .10); float2 q = Fixe(i, Monde(i, l));
                    float n = LIRE(float3(q.x * .85, q.y * .32 - _Time.y * 1.3, _Graine), 0).x + .5 * LIRE(float3(q.x * 2.1, q.y * .7 - _Time.y * 2., _Graine + 3.), 0).y; w.y = lerp(F.z - .06, .14, Lis(k, -.1, .9)) - _C1.w * (1. - k) + _C1.z * saturate(.35 + n) * Lis(k, 0., .14) * (1. - .75 * k); w.y = max(lerp(w.y, .06, Lis(_C2.z, .30, .85)), .06); o.u = float4(u, h, k, d);                // once the blade is gone the rags fall
                }
                w.xz = Monde(i, l); o.ws = w; o.cs = TransformWorldToHClip(w); return o;
            }
            float Ride(float3 p, float l) { return saturate(1. - abs(LIRE(p, l).x) * 7.); }              // thin bright lines where the noise changes sign
            float4 Lame(V i, float4 F, float t, float fin, float faible)
            {
                float s = i.u.x, m = i.u.z, x = i.u.w, l = F.w * Galbe(s), px = max(fwidth(x), 1e-4), pas = .34 + .17 * F.w, c = (m * _C2.y + x * .75) / pas, id = floor(c), dent = pow(1. - frac(c), 1.35), alea = frac(sin(id * 127.1 + _Graine) * 43758.5);
                float b = l * (.56 + .44 * dent * (.62 + .38 * alea)) - x, corps = saturate(b / px + .5), lv = Niveau(float3(m * .55, x * 1.15, 0.)); [branch] if (corps <= 0.) return 0.;                                      // metres to the back, cut in hooks that lean with the flight
                float3 q = float3(m * .55, x * 1.15, _Graine); q += LIRE(q * 1.7, 0).yzw * float3(.35, .30, 0.); 
                float pouls = .55 + .45 * LIRE(float3(m * .5 - _C2.y * t * 4., x * 1.2 + t * 1.5, 5.), 0).x, v = max(Ride(q, lv) * .95, Ride(q * 2.7 + 5., lv + 1.4) * .62) * pouls, taille = LIRE(q * float3(1.2, 2.2, 1.) + 9., lv + 1.).y;
                float chaud = exp(-x / (.045 + .070 * F.w)), dos = exp(-max(b, 0.) / (.018 + .012 * F.w)) * (.45 + .55 * alea), T = max(max(v * (.52 + .30 * exp(-x / (.35 * F.w))), chaud * .92), dos * .60);
                // it breaks like glass: pieces with burning edges, then nothing
                float e = BruitN(float3(m * .75, x * .9, _Graine + 9.), 2, .5, lv) * .8 + alea * .25 - fin * 1.25 + .12 - faible, tient = Lis(e, 0., .02); T = max(T, (1. - Lis(e, 0., .07)) * .72 * step(.001, fin));
                float g = s - _C2.y * (frac(_Tete * 1.35) * 3.4 - 1.5), eclat = exp(-g * g * 130.), r = (.026 + .014 * F.w) * (.30 + .70 * Galbe(s)) * (1. + 1.6 * eclat), fil = saturate(1.35 * exp(-x * x / (r * r))) * (1. - Lis(abs(s), .95, 1.));
                float3 col = float3(.016, .009, .010) * (1. + 1.8 * saturate(taille + .1)) + Pal(T) * (T * T * 3.2) + float3(1., .87, .64) * fil * 2.6 + float3(1., .62, .25) * eclat * chaud * 1.6;
                return float4(col, 1.) * corps * tient * saturate(x / px + .5) * Lis(_C2.z * 2.4 - 1.2 - _C2.y * s, 0., .2);
            }
            float4 Trait(V i, float4 F, float t, float fin, float faible)
            {
                float s = i.u.x, h = i.u.y, m = i.u.z - _C2.y * t * 14., e = 1.6 / (.6 + F.w), tete = _C2.z * 2.9 - 1.1 - s * _C2.y, la = Lis(tete, 0., .10) * (1. - Lis(tete, .55, 1.5)), px = max(fwidth(h), 1e-4), lm = Niveau(float3(m * .20 * e, h * 2.6, 0.)); [branch] if (la <= 0.) return 0.;
                float w = LIRE(float3(m * .10 * e, h * .8, _Graine), 0).x, S = Lin(BruitN(float3(m * .20 * e, h * 3.1 + w * .8, _Graine), 3, .62, lm), .30, .70), f = Lin(BruitN(float3(m * .22 * e, h * 12. + w * 1.4, _Graine + 4.), 3, .60, lm + 1.6), .33, .67);
                float d = S * .85 + f * .95 + h * .55 - 1.55 + la * .75 - fin * 1.6 - faible - .35 * Lis(abs(s), .6, 1.), a = Lis(d, 0., .10) * la, noir = 1. - Lis(h + (f - .5) * .5, .28, .50); a *= Lis(h - 1. + Lis(tete, 0., .55) * (1. - Lis(tete, .55, 1.5)), 0., .12);                // the inner half is a black stroke of the brush
                float T = saturate(.30 + d * .55 + .30 * h * h) * (1. - .9 * noir), fil = exp(-pow((1. - h) / max(.07, px * 1.3), 2.)) * la * Lis(d, -.25, .15);
                a = max(a, fil) * saturate((1. - h) / px + .3); return float4(Pal(max(T, fil * .88)) * (.20 + T * T * 2.2 + fil * 1.5) * a, a * lerp(.60, .85, noir));
            }
            float4 Sillage(V i, float4 F, float t, int n)
            {
                float u = i.u.x, mort = _C2.z; float2 q = Fixe(n, i.ws.xz); float G = LIRE(float3(q.x * .36, q.y * .06 - t * .3, n * 7.), 0).x + .45 * LIRE(float3(q.x * 1.05, q.y * .13 - t * .5, n * 7. + 3.), 0).y, k = i.u.z * exp(-G * 1.9), age = k * _C1.y / _Longueur;                // a few great tongues, not a fringe
                float3 g = float3(q.x * 1.7, q.y * .24 - t * .9, _Graine); g.x += .55 * LIRE(float3(q.x * .6, q.y * .35 - t * .5, _Graine + 7.), 0).x;
                float lv = Niveau(g), S = Lin(BruitN(g, 4, .60, lv), .31, .69), d = S * .95 + .06 - .98 * pow(k, .85) - .8 * Lis(i.u.y, .45, 0.) - mort * 1.15 - .55 * Lis(abs(u), .62, 1.); [branch] if (d <= -.42) return 0.;                // nothing here whatever the fine grain says
                float f = Lin(BruitN(g * float3(4.2, 2.1, 1.) + 3., 3, .60, lv + 2.), .32, .68), nerf = saturate(Ride(g * float3(3.1, 3.4, 1.) + 11., lv + 1.7) * 1.7 - .7) * f; d += f * .42; float a = Lis(d, 0., .09), frais = exp(-age * 3.1) * (1. - mort);
                float suie = Lis(age + (f - .5) * .55 + mort * .5, .26, .66), T = saturate(.06 + .66 * frais * (.55 + .75 * f) + d * .55) * (1. - .88 * suie * Lis(d, .05, .16)); T = min(max(T, suie * nerf * .58), .84); T = max(T, suie * (1. - Lis(d, 0., .10)) * .50);      // old rags: black, veined with fire, with a burning edge
                return float4(Pal(T) * (.16 + T * T * (2.0 + 1.0 * frais)) * a, a * lerp(.45, .88, suie));
            }
            float4 frag(V i) : SV_Target
            {
                int k = (int)_C1.x; float4 F = _SalForme[k], c; float fin = _SalCap[k].z, faible = 1. - _SalPied[k].z; if (LAME) c = Lame(i, F, _Time.y, fin, faible); else if (TRAIT) c = Trait(i, F, _Time.y, fin, faible); else c = Sillage(i, F, _Time.y, k);
                return c * Lis(i.cs.w, 1.4, 4.) * Fondre(i.cs, LAME ? .06 : .30) * _Force;
            }
            ENDHLSL
        }
    }
}
