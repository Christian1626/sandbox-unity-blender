// Second skin of a healed body: the light the veil leaves on it, and wounds that open as seams of gold where the band has passed, flare when it pulls tight and close. Reads the atlas of the orc: uv1 = metres, uv2 = which surface (1 skin).
Shader "Orc/VoilePeau"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  _Tete ("", Float) = 1  _Force ("", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-10" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One One  ZWrite Off  Cull Off  Offset -1, -1
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Ciel.hlsl"
            float4 _Axe0, _Axe1, _Helice; float _Queue, _Age;                                    // middle of the body, low and high; helix: angle, turn, half width, seconds to climb
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float3 m : TEXCOORD2; };
            V vert(float4 p : POSITION, float3 n : NORMAL, float2 u1 : TEXCOORD1, float2 u2 : TEXCOORD2) { V o; o.ws = TransformObjectToWorld(p.xyz); o.n = TransformObjectToWorldNormal(n); o.m = float3(u1, u2.x); o.cs = TransformWorldToHClip(o.ws); return o; }
            float2 Hasard(float2 c) { return frac(sin(float2(dot(c, float2(127.1, 311.7)), dot(c, float2(269.5, 183.3)))) * 43758.5453); }
            /// Distance to the nearest edge between irregular cells.
            float Fente(float2 x)
            {
                float2 c = floor(x), f = frac(x), g0 = 0., r0 = 0.; float best = 9.; int a, b;
                for (a = -1; a <= 1; a++) for (b = -1; b <= 1; b++) { float2 g = float2(b, a), r = g + Hasard(c + g) - f; float d = dot(r, r); if (d < best) { best = d; g0 = g; r0 = r; } } best = 9.;
                for (a = -2; a <= 2; a++) for (b = -2; b <= 2; b++) { float2 g = g0 + float2(b, a), r = g + Hasard(c + g) - f; if (dot(r - r0, r - r0) > 1e-5) best = min(best, dot(.5 * (r0 + r), normalize(r - r0))); } return best;
            }
            float4 frag(V i) : SV_Target
            {
                float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n); float haut = _Axe1.y - _Axe0.y, sy = (i.ws.y - _Axe0.y) / haut; float2 o = i.ws.xz - lerp(_Axe0.xz, _Axe1.xz, saturate(sy)); float loin = 1. - Lis(length(o), .75, 1.15), rase = pow(1. - abs(dot(n, v)), 2.);
                // the turn of the band closest to this point, and how much of it is there
                float k = _Helice.y, ecart = atan2(o.y, o.x) - _Helice.x, m = round((sy * k - ecart) / 6.2831853), s = (ecart + m * 6.2831853) / k, d = (sy - s) * haut / _Helice.z, la = Lis(s, _Queue - .10, _Queue + .12) * Lis(_Tete - s, 0., .05) * step(-.05, s);
                float3 c = float3(.50, .48, .86) * exp(-d * d * .55) * la * (.09 + .16 * rase);
                // seams: skin mostly, a trace on leather and cloth
                float depuis = _Age - _Helice.w * (1. - pow(1. - saturate(sy), .3333)), ferme = Lis(_Age, .50, 1.15), vie = Lis(depuis, .02, .12) * (.60 + 1.6 * exp(-pow((_Age - .49) / .11, 2.))) * (1. - ferme); bool peau = abs(i.m.z - 1.) < .5;
                if (peau && vie > .01) { float3 w = LIRE(float3(i.m.xy * 14., 3.), 0).xyz; float f = Fente(i.m.xy * 4.6 + w.xy * .42), plaie = Lis(LIRE(float3(i.m.xy * 2.6, 11.), 0).x - .25 * ferme, .02, .26), large = (.075 + .05 * w.z) * plaie * (1. - .8 * ferme) + .001; c += vie * plaie * (float3(1., .60, .20) * (1. - Lis(f, large * .4, large)) * 1.9 + float3(1., .46, .13) * exp(-f * 9.) * .34); }
                return float4(c * _Force * loin, 0.);
            }
            ENDHLSL
        }
    }
}
