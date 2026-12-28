// The crescents of the salvo at full definition, on flat grids bent in the vertex shader. Three kinds of sheet, _C2.w: 0 a stroke of a brush of fire that sweeps the arc, 1 the wake, fire lying along the flight that goes from white to red to black rags, 2 ribbons turned to the camera: strands, stars and glare.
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
            #define CAMERA (_WorldSpaceCameraPos / _SortT)                       // like all the shape: see Salve.hlsl
            #define TRAIT (_C2.w < .5)
            #define SILLAGE (_C2.w < 1.5)
            float Hasard(float n, float k) { return frac(sin(n * 127.1 + k * 311.7 + _Graine * 13.) * 43758.5453); }
            float Fondre(float4 cs, float l) { return saturate((LinearEyeDepth(LoadSceneDepth(uint2(cs.xy)), _ZBufferParams) - cs.w) / l); }
            /// Metres to the right of the flight and along it, fixed to the arena: the wake stays where it was lit.
            float2 Fixe(int i, float2 p) { float2 f = _SalCap[i].xy; return float2(p.x * f.y - p.y * f.x, dot(p, f)); }
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float4 u : TEXCOORD1; float4 v : TEXCOORD2; };              // along the arc -1 to 1, across 0 to 1 (1 at the edge), metres along the arc, metres behind the edge
            /// A point of the crescent: place along the arc, metres behind the edge, metres higher.
            float3 Point(int i, float s, float d, float y) { float4 F = _SalForme[i]; float3 w; w.xz = Monde(i, ArcSal(i, s, 1. - d / (.5 * (F.x + F.y)))); w.y = max(F.z + _C2.x * s - d * .16 + y, .06); return w; }
            /// How far the crescent has opened at s: the sword draws it from one tip to the other.
            float Ouvert(float s) { return Lis(_C2.z * 2.5 - 1.2 - _C2.y * s, 0., .25); }
            // Strands: ribbons turned to the camera, g: across, along, number. 0 the glare, 1 and 2 the stars that run along the edge, then black strands, then strands of fire. _C1.z, _C1.y: which ones, first and last
            V Brin(float3 g)
            {
                V o; int i = (int)_C1.x; float4 F = _SalForme[i]; float n = g.z, q = g.y, h = g.x * 2. - 1., t = _Tete, fin = _SalCap[i].z, sens = _C2.y; float3 w; o.cs = 0.; o.ws = 0.; o.u = 0.; o.v = 0.; if (n < _C1.z || n >= _C1.y) return o;
                if (n > .5 && n < 2.5)
                {
                    float s = sens * (frac(t * (1.15 + .3 * n) + n * .43) * 2.3 - 1.15), G = Galbe(clamp(s, -1., 1.)), T = (.7 + .42 * F.w) * sqrt(G) * (1. - fin) * (.8 + .3 * sin(t * 90. + n)); w = Point(i, clamp(s, -1., 1.), .02, 0.) + UNITY_MATRIX_V[0].xyz * (q * 2. - 1.) * T * 1.7 + UNITY_MATRIX_V[1].xyz * h * T * .8; w += normalize(CAMERA - w) * .3; o.u = float4(q * 2. - 1., h, 0., 1.);
                }
                else
                {
                    float a = Hasard(n, 1.), b = Hasard(n, 2.), c = Hasard(n, 3.), e = Hasard(n, 4.), L = lerp(.40, 1.25, a), noir = step(n, 2.5 + .22 * _C1.y), s, d, y, l, ph = 0.;
                    { ph = frac(t * lerp(1.0, 1.9, b) + c * 7.3); s = sens * (ph * (2.15 + L) - 1.08 - (1. - q) * L); }
                    if (n < .5) s = q * 2. - 1.; s = clamp(s, -1., 1.); float ds = .012, G = Galbe(s), G1 = Galbe(s + ds), z = 1. - q, an = s * lerp(5., 11., e) + c * 6.28 - t * sens * 9., am = F.w * lerp(.015, .075, a);
                    float off = noir > .5 ? lerp(.25, .95, e) : e * e * .72, peau = z * z * lerp(0., .42, b) * F.w; d = G * (F.w * off + peau) + G * am * cos(an); y = G * am * sin(an) * .8 + z * z * a * .10 * F.w * G; float an1 = an + ds * lerp(5., 11., e);
                    if (n < .5) { d = .10 * F.w * G; y = 0.; } w = Point(i, s, d, y); float3 w1 = Point(i, s + ds, n < .5 ? .10 * F.w * G1 : d + G * am * (cos(an1) - cos(an)), n < .5 ? 0. : y + G * am * .8 * (sin(an1) - sin(an)));
                    float3 vue = CAMERA - w; float loin = length(vue), px = 2. * loin / (abs(UNITY_MATRIX_P._m11) * _ScreenParams.y); float3 cote = normalize(cross(w1 - w, vue) + 1e-6);
                    l = n < .5 ? (.35 + .42 * F.w) * pow(G, .6) : F.w * (.006 + .026 * c * c * c + noir * .022) * pow(q, .7) * (1. - Lis(q, noir > .5 ? .45 : .86, 1.)) * saturate(G * 3.) * saturate(1.6 * (1. - fin) - .6 * a) * Ouvert(s); float mince = saturate(l / (px * .7)); l = max(l, px * .7 * step(1e-4, l));
                    w += cote * h * l; o.u = float4(q, h, noir, mince); o.v = float4(s, lerp(.62, 1.02, Hasard(n, 5.)) - .30 * off, c, G);
                }
                o.v.w = n < .5 ? o.v.w : n < 2.5 ? -1. : -2.; o.ws = w; o.cs = TransformWorldToHClip(w * _SortT); return o;
            }
            float4 Fil(V i, int k, float t, float fin)
            {
                float h = i.u.y; if (i.v.w >= 0.) { float s = i.v.x, a = exp(-h * h * 5.) - exp(-5.); return float4(float3(1., .20, .03) * a * (.30 + .22 * LIRE(float3(s * 3. - _C2.y * t * 4., t * 2., 3.), 0).x) * (1. - fin) * Ouvert(s) * saturate(i.v.w * 3.), a * .10); }
                if (i.v.w > -1.5) { float x = abs(i.u.x), y = abs(h), r = x * x + y * y, a = (exp(-y * 26.) * exp(-x * 3.2) + .55 * exp(-x * 34.) * exp(-y * 5.) + 1.1 * exp(-r * 46.)) * saturate(1. - r); return float4(float3(1., .56, .20) * a * 2.4 + float3(1., .9, .7) * a * a * 1.6, 0.); }
                float q = i.u.x, c = 1. - h * h, cov = saturate((1. - abs(h)) / max(fwidth(h), 1e-4)) * i.u.w, g = .72 + .75 * LIRE(float3(q * 5. - t * 3., i.v.z * 9., 1.), 0).x;
                if (i.u.z > .5) { float T = pow(1. - c, 2.) * .42 * q; return float4(Pal(T) * (.3 + T), 1.) * cov * Lis(q, 0., .12); }
                float T = saturate(i.v.y * (.30 + .72 * q) * lerp(.72, 1., c) * g); return float4(Pal(T) * (.22 + T * T * 3.2), lerp(.35, .8, T)) * cov * Lis(q, 0., .18);
            }
            // _C1.x: which crescent. _C2.y: way the sword went. Strands: _C2.x metres one tip is higher, _C2.z how much is open, _Tete age in seconds.
            // Stroke: _C1.y metres behind the edge, _C1.z breadth, _C1.w metres higher, _C2.x its own tilt, _C2.z place of its head 0 to 1, _Tete its turn in radians.
            // Wake: _C1.y length (_Longueur that of the longest sheet: both cool together), _C1.z height of its tongues, _C1.w metres lower, _C2.z how far it has died out
            V vert(float4 p : POSITION, float3 g : TEXCOORD0)
            {
                if (!SILLAGE) return Brin(g);
                V o; o.v = 0.; int i = (int)_C1.x; float4 F = _SalForme[i]; float u = g.y * 2. - 1., h = g.x, s = sin(u * 1.5) / .9975, R = .5 * (F.x + F.y); float3 w; float2 l;
                if (TRAIT) { float d = _C1.z * Galbe(s) * (1. - h), a = s + _Tete / ARC_SAL; l = ArcSal(i, a, 1. - (_C1.y + d) / R); w.y = max(F.z + _C1.w + _C2.x * a - d * .25, .08); o.u = float4(s, h, s * ARC_SAL * F.x, d); }
                else
                {
                    float a = u * 1.52, L = min(_C1.y * (1. - .5 * u * u), _SalPied[i].w + .9), d = L * pow(1. - h, 1.25), k = d / _C1.y; l = float2(sin(a) * F.x, (cos(a) - 1.) * F.y - d - .10 - .28 * F.w * Galbe(sin(a))); float2 q = Fixe(i, Monde(i, l));
                    float n = LIRE(float3(q.x * .85, q.y * .32 - _Time.y * 1.3, _Graine), 0).x + .5 * LIRE(float3(q.x * 2.1, q.y * .7 - _Time.y * 2., _Graine + 3.), 0).y; w.y = lerp(F.z - .16 - .07 * F.w, .14, Lis(k, -.1, .9)) - _C1.w * (1. - k) + _C1.z * saturate(.35 + n) * Lis(k, .06, .34) * (1. - .75 * k); w.y = max(lerp(w.y, .06, Lis(_C2.z, .30, .85)), .06); o.u = float4(u, h, k, d);                // once the blade is gone the rags fall
                }
                w.xz = Monde(i, l); o.ws = w; o.cs = TransformWorldToHClip(w * _SortT); return o;
            }
            float Ride(float3 p, float l) { return saturate(1. - abs(LIRE(p, l).x) * 7.); }              // thin bright lines where the noise changes sign
            float4 Trait(V i, float4 F, float t, float fin, float faible)
            {
                float s = i.u.x, h = i.u.y, m = i.u.z - _C2.y * t * 14., e = 1.6 / (.6 + F.w), tete = _C2.z * 2.9 - 1.1 - s * _C2.y, la = Lis(tete, 0., .10) * (1. - Lis(tete, .55, 1.5)), px = max(fwidth(h), 1e-4), lm = Niveau(float3(m * .20 * e, h * 2.6, 0.)); [branch] if (la <= 0.) return 0.;
                float w = LIRE(float3(m * .10 * e, h * .8, _Graine), 0).x, S = Lin(BruitN(float3(m * .20 * e, h * 3.1 + w * .8, _Graine), 3, .62, lm), .30, .70), f = Lin(BruitN(float3(m * .22 * e, h * 12. + w * 1.4, _Graine + 4.), 3, .60, lm + 1.6), .33, .67);
                float d = S * .85 + f * .95 + h * .55 - 1.55 + la * .75 - fin * 1.6 - faible - .35 * Lis(abs(s), .6, 1.), a = Lis(d, 0., .10) * la, noir = 1. - Lis(h + (f - .5) * .5, .28, .50); a *= Lis(h - 1. + Lis(tete, 0., .55) * (1. - Lis(tete, .55, 1.5)), 0., .12);                // the inner half is a black stroke of the brush
                float T = saturate(.30 + d * .55 + .30 * h * h) * (1. - .9 * noir), fil = exp(-pow((1. - h) / max(.07, px * 1.3), 2.)) * la * Lis(d, -.25, .15);
                a = max(a, fil) * saturate((1. - h) / px + .3); return float4(Pal(max(T, fil * .88)) * (.20 + T * T * 2.2 + fil * 1.5) * a, a * lerp(.60, 1., noir));
            }
            float4 Sillage(V i, float4 F, float t, int n)
            {
                float u = i.u.x, mort = _C2.z; float2 q = Fixe(n, i.ws.xz); float G = LIRE(float3(q.x * .36, q.y * .06 - t * .3, n * 7.), 0).x + .45 * LIRE(float3(q.x * 1.05, q.y * .13 - t * .5, n * 7. + 3.), 0).y, k = i.u.z * exp(-G * 1.9), age = k * _C1.y / _Longueur;                // a few great tongues, not a fringe
                float3 g = float3(q.x * 1.7, q.y * .24 - t * .9, _Graine); g.x += .55 * LIRE(float3(q.x * .6, q.y * .35 - t * .5, _Graine + 7.), 0).x;
                float lv = Niveau(g), S = Lin(BruitN(g, 4, .60, lv), .31, .69), d = S * .95 + .06 - .98 * pow(k, .85) - .8 * Lis(i.u.y, .45, 0.) - mort * 1.15 - .55 * Lis(abs(u), .62, 1.) - .55 * Lis(LIRE(float3(q.x * .62 + 4., q.y * .05 - t * .2, n * 5.), 0).z, .02, .40) * Lis(k, 0., .25) - .75 * (1. - Lis(i.u.z, 0., .16)) - 1.6 * (1. - Lis(_Tete * 2.5 - 1.2 - _C2.y * u, 0., .4)); [branch] if (d <= -.42) return 0.;                // nothing here whatever the fine grain says
                float f = Lin(BruitN(g * float3(4.2, 2.1, 1.) + 3., 3, .60, lv + 2.), .32, .68), nerf = saturate(Ride(g * float3(3.1, 3.4, 1.) + 11., lv + 1.7) * 1.7 - .7) * f; d += f * .42; float a = Lis(d, 0., .09), frais = exp(-age * 3.1) * (1. - mort);
                float suie = Lis(age + (f - .5) * .55 + mort * .5, .26, .66), T = saturate(.02 + .70 * frais * (.22 + 1.05 * f) + d * .42) * (1. - .88 * suie * Lis(d, .05, .16)); T = min(max(T, suie * nerf * .58), .84); T = max(T, suie * (1. - Lis(d, 0., .10)) * .50);      // old rags: black, veined with fire, with a burning edge
                return float4(Pal(T) * (.16 + T * T * (1.8 + .8 * frais)) * a, a * lerp(.45, .88, suie));
            }
            float4 frag(V i) : SV_Target
            {
                int k = (int)_C1.x; float4 F = _SalForme[k], c; float fin = _SalCap[k].z, faible = 1. - _SalPied[k].z; if (TRAIT) c = Trait(i, F, _Time.y, fin, faible); else if (SILLAGE) c = Sillage(i, F, _Time.y, k); else c = Fil(i, k, _Tete, fin);
                return c * Lis(i.cs.w / _SortT, 1.4, 4.) * Fondre(i.cs, .30 * _SortT) * _Force;
            }
            ENDHLSL
        }
    }
}
