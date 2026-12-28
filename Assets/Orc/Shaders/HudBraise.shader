// Drawn over the game with Graphics.DrawTexture, in units of a screen Options.Haut high. Default: one of the three slabs of burnt bark of a choice of spell (Cartes.cs), its sign, title and level carved in it and glowing. _H_BARRE: the crack under his life that fills with embers as he grows (Fil.cs).
// Pictures: blender/hud/cartes.py and gravures.py.
Shader "Orc/HudBraise"
{
    Properties { [NoScaleOffset] _MainTex ("Bois : trois planches", 2D) = "black" {}  [NoScaleOffset] _Braise ("Lueur, fissures, bois", 2D) = "black" {}  [NoScaleOffset] _Gravures ("Gravures : distance au bord", 2D) = "black" {} }
    SubShader
    {
        Tags { "Queue" = "Overlay" }  Cull Off  ZWrite Off  ZTest Always  Blend One OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local _H_BARRE
            #include "UnityCG.cginc"
            sampler2D _MainTex, _Braise, _Gravures; float4 _Cadre;       // size of the quad in units, then its middle seen from the middle of the slab
            float _T, _Vif, _Brule, _Vis, _Part; float3 _Quoi;           // seconds; under the mouse; 0 to 1, taken and burning; how much it is there; how much he has grown. _Quoi: which slab, which sign, which title; the level is in _Niveau
            float _Niveau, _Coeurs;
            struct A { float4 pos : POSITION; float2 uv : TEXCOORD0; }; struct V { float4 cs : SV_POSITION; float2 p : TEXCOORD0; };
            V vert(A i) { V o; o.cs = UnityObjectToClipPos(i.pos); o.p = (i.uv - .5) * _Cadre.xy + _Cadre.zw; return o; }
            float H(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
            float N(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3. - 2. * f); return lerp(lerp(H(i), H(i + float2(1, 0)), f.x), lerp(H(i + float2(0, 1)), H(i + 1.), f.x), f.y); }
            float F(float2 p) { return N(p) * .53 + N(p * 2.1 + 7.) * .29 + N(p * 4.3 + 3.) * .18; }
            float Lis(float x, float a, float b) { x = saturate((x - a) / (b - a)); return x * x * (3. - 2. * x); }
            /// Embers, from dull red to pale yellow.
            float3 E(float x) { x = max(x, 0.); return float3(1.10, .040, .006) * Lis(x, 0., .60) + float3(.55, .21, .012) * Lis(x, .45, 1.05) + float3(.35, .62, .28) * Lis(x, .95, 1.6); }
            /// The same for the slabs, in amber: beside the blue night a red one is all the eye sees.
            float3 Ambre(float x) { x = max(x, 0.); return float3(.46, .105, .018) * Lis(x, 0., .60) + float3(.52, .25, .055) * Lis(x, .45, 1.05) + float3(.40, .52, .30) * Lis(x, .95, 1.6); }
            /// Distance inside the strokes of one cell of the carvings, in units; c: its middle on the slab, t: its size there.
            float Grave(float2 p, float2 c, float2 t, float4 cellule) { float2 u = (p - c) / t + .5; if (any(u < .01) || any(u > .99)) return -24. * t.x / cellule.z; u = float2(cellule.x + u.x * cellule.z, 1024. - cellule.y - cellule.w + u.y * cellule.w) / float2(2048., 1024.); return (tex2Dlod(_Gravures, float4(u, 0, 0)).r - .5) * 48. * t.x / cellule.z; }
            float4 frag(V i) : SV_Target
            {
                float2 p = i.p; float3 c = 0.; float a = 0.;
            #if defined(_H_BARRE)
                const float L = 190.; float x = p.x / L, g = F(p * float2(.11, .5) + 9.), bout = saturate((1. - abs(x)) * 14.), h = (2.1 + 2.0 * (g - .5) + 1.1 * (N(float2(p.x * .045, 2.)) - .5)) * sqrt(bout), y = p.y + 1.6 * (F(float2(p.x * .035, 5.)) - .5), d = h - abs(y);
                float px = fwidth(p.y) * .8, bois = Lis(d + 1.7, -px, px + .5), plein = 1. - Lis(p.x, (_Part * 2. - 1.) * L - 3. * g, (_Part * 2. - 1.) * L + 1.5), creux = Lis(d, -px, px + .4);
                a = max(bois * .82, .35 * exp(-max(-d - 1.7, 0.) * .35)); c = lerp(float3(.030, .026, .026), float3(.012, .010, .010), creux) * (.5 + g) * bois + float3(.10, .085, .07) * bois * (1. - creux) * Lis(y, .5, 2.6) * (.4 + g);
                float n = F(float2(p.x * .055 - _T * .10, p.y * .35 + _T * .22)), front = exp(-abs(p.x - (_Part * 2. - 1.) * L) * .10) * step(.003, _Part); float3 feu = E(.02 + n * 1.05 + .60 * front + .20 * Lis(d, .3, 1.8)); c += feu * creux * plein * (.85 + .7 * front); c += E(.42) * plein * exp(-max(-d, 0.) * .42) * (.16 + .35 * front) * bout;
                // a notch where each living heart of the lake holds it back, lit once it is cut; the last one is the end. 0.15: Coeur.PART
                for (int k = 0; k < 4; k++) { float mx = (.1 + .3 * k) * L, u = abs(p.x - mx), l = 1.25 * (1. - saturate(abs(p.y) / 9.)), m = Lis(l - u, -px, px), on = k < 3 ? step(_Coeurs, 2.5 - k) : step(1., _Part + .0005); a = max(a, max(m, .5 * Lis(l + 1.4 - u, -px, px))); c = lerp(c, lerp(float3(.42, .38, .31), E(1.05), on), m); c += E(.5) * on * exp(-length(float2(u, p.y * .5)) * .5) * .5; }
                return float4(c, a) * _Vis;
            #else
                float2 u = float2((p.x / 330. + .5 + _Quoi.x) / 3., (p.y + 215.) / 680.); float dans = step(abs(p.x), 164.) * step(0., u.y) * step(u.y, 1.); float4 b = tex2D(_MainTex, u) * dans, r = tex2D(_Braise, u) * dans; float lum = r.b, vie = .72 + .5 * F(p * .012 + float2(0., -_T * .16)), vif = lerp(.14, 1., _Vif) + 1.2 * _Brule;
                float3 cru = lerp(dot(b.rgb, float3(.33, .40, .27)).xxx, b.rgb, .22), bois = cru * float3(.50, .56, .68) * lerp(.42, 1., Lis(length(p / float2(125., 185.)), .45, 1.15));
                // carved with a rough tool: the grain of the bark breaks the edge of each stroke
                float n = F(p * .16), signe = Grave(p, float2(0., 74.), 176., float4(fmod(_Quoi.y, 8.) * 256., floor(_Quoi.y / 8.) * 256., 256., 256.)), titre = Grave(p, float2(0., -44.), float2(214., 71.), float4(fmod(_Quoi.z, 4.) * 512., 512. + floor(_Quoi.z / 4.) * 170., 512., 170.)), niv = Grave(p, float2(0., -108.), 100., float4((fmod(10. + _Niveau, 8.)) * 256., 256., 256., 256.));
                float dur = (n - .5) + (lum - .12) * 1.6, d = max(signe + dur * 2.6, max(titre + dur * .45, niv + dur * 1.0)), px = max(fwidth(p.y), .3) * .7, fond = Lis(d, -px, px + .35), t = _T * .22;
                float braise = Lis(F(p * .085 + float2(t * .3, -t)), .22, .80), chaud = (.12 + .95 * braise + .22 * Lis(d, .4, 5.) + .10 * (titre > signe ? 1. : 0.)) * (vie + .10) * lerp(.74, 1.15, _Vif) + .7 * _Brule;
                bois *= 1. - .78 * exp(-max(-d, 0.) * .42); bois += cru * Ambre(.62) * exp(-max(-d, 0.) * .16) * 5.5 * vif * vie;                     // burnt lips, then the light it throws on the bark
                bois += cru * Ambre(.60) * r.r * r.r * 4.2 * vif * vie; float coeur = Lis(r.g, .25, .8); bois = lerp(bois, Ambre((.10 + 1.05 * F(p * .06 + float2(3., -t))) * (.62 + .55 * vif)), coeur * lerp(.30, 1., _Vif));
                float levre = 1. - Lis(d, 0., 1.5); bois = lerp(bois, Ambre(chaud) * (1. - .75 * levre), fond); c = bois * b.a; a = b.a;
                c += Ambre(.55) * r.r * r.r * (1. - b.a) * .60 * _Vif * vie * Lis(164. - abs(p.x), 0., 30.);                                          // what the cracks of the edge throw in the air
                [branch] if (_Brule > 0.) { float reste = F(p * .035 + 11.) * 1.1 + .45 * Lis(-d, 0., 15.) + .06 - _Brule * 1.6, bord = 1. - Lis(reste, 0., .07); c = lerp(c, Ambre(1.15 - _Brule * .5) * a, bord) * step(0., reste); a *= step(0., reste); }
                [branch] if (_Vif > .01) for (int k = 0; k < 20; k++)      // sparks leave the edges and rise
                {
                    float h = H(float2(k, 3.7)), v = _T * (.22 + .2 * h) + h * 17., ph = frac(v), s = H(float2(floor(v), k * 1.3)), w = H(float2(k * 2.1, floor(v) + 5.)); float2 o = float2((s < .5 ? -1. : 1.) * (112. + 26. * w) * (k % 3 == 0 ? w : 1.), k % 3 == 0 ? 178. : lerp(-180., 150., w)) + float2(9. * sin(ph * 9. + h * 40.) + (s - .5) * 34. * ph, 120. * ph * (.5 + s));
                    float e = length((p - o) * float2(1., .8)), f = (1. - ph) * Lis(ph, 0., .08) * _Vif; c += Ambre(1.1 - .6 * ph) * (exp(-e * e * .55) * 1.3 + exp(-e * .28) * .05) * f;
                }
                return float4(c, a) * _Vis;
            #endif
            }
            ENDCG
        }
    }
}
