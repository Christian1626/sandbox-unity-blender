// Night sky: gradient, twinkling stars, slow clouds, and a moon where the shadow light comes from.
Shader "Orc/Ciel"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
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
            struct V { float4 cs : SV_POSITION; float3 d : TEXCOORD0; };
            V vert(float4 p : POSITION) { V o; o.cs = TransformObjectToHClip(p.xyz); o.d = p.xyz; return o; }
            float3 Hash(float3 p) { p = float3(dot(p, float3(127.1, 311.7, 74.7)), dot(p, float3(269.5, 183.3, 246.1)), dot(p, float3(113.5, 271.9, 124.6))); return frac(sin(p) * 43758.5453); }
            /// One star at most per cell. Never thinner than a pixel, with the same total light: no flicker when the camera turns.
            float3 Etoiles(float3 d, float ech, float seuil, float force)
            {
                float3 p = d * ech, c = floor(p), h = Hash(c), h2 = Hash(c + 17.); float px = length(fwidth(d)) * ech * .6, r = max(.05, px), e = length(p - c - .5 - (h - .5) * .7);
                float s = step(seuil, h2.x) * exp(-e * e / (r * r)) * (.05 * .05) / (r * r) * (.35 + h2.y * h2.y * 2.5) * (.75 + .25 * sin(_Time.y * (1.5 + h2.z * 4.) + h.x * 50.)); return s * force * lerp(float3(.62, .78, 1.), float3(1., .86, .68), h2.z * h2.z);
            }
            float4 frag(V i) : SV_Target
            {
                // l, the moon: on the side of the shadow light, but lower to stay in sight
                float3 d = normalize(i.d), l = normalize(float3(_MainLightPosition.x, length(_MainLightPosition.xz) * .36, _MainLightPosition.z)); float h = max(d.y, 0.), m = dot(d, l);
                float3 c = lerp(BAS_NUIT, HAUT_NUIT, pow(saturate(h * 1.5), .6)), e = Etoiles(d, 60., .82, 1.6) + Etoiles(d, 110., .80, .7);
                float2 q = d.xz / (h + .22); float n = Bruit(float3(q * .9 + _Time.y * float2(.006, .003), _Time.y * .01), 1., 5, .55), nuage = Lis(n, .44, .74);
                float disque = smoothstep(.99885, .99905, m), mer = Bruit(d * 26., 1., 5, .6); c += e * (1. - nuage) * (1. - disque);
                c = lerp(c, disque * float3(.80, .86, 1.) * (.34 + Lis(mer, .36, .60) * .60), disque); float halo = pow(saturate(m), 900.) * .30 + pow(saturate(m), 60.) * .030 + pow(saturate(m), 8.) * .010; c += halo * float3(.60, .76, 1.);
                c = lerp(c, float3(.011, .015, .026) * (.5 + n) + halo * float3(.8, .9, 1.) * .9, nuage * .72);
                // the tornado of the orc winds the clouds above it: a flat disc seen from below, arms that turn, red near the column
                [branch] if (_TorPied.w > .01)
                {
                    float2 x = _WorldSpaceCameraPos.xz - _TorPied.xy + d.xz * min((24. - _WorldSpaceCameraPos.y) / max(d.y, .02), 260.); float r = max(length(x), 1.), a = 16. * (atan2(x.y, x.x) - _TorForme.w * .35) * .1591549, lr = log(r); float2 w = LIRE(float3(a, lr * 2.2 + a, _Time.y * .06), 0).xy;
                    float bras = Lis(LIRE(float3(a + w.x * .5, lr * 5. + 2. * a + w.y, 6.), 0).x + .55 * w.x + .35 * LIRE(float3(2. * a, lr * 12. + 4. * a, 2.), 0).y, -.28, .50), f = _TorPied.w * Lis(d.y, .02, .16) * (1. - Lis(r, 70., 240.)); c = lerp(c, float3(.007, .009, .015) + FEU_TOR * bras * bras * _TorVent.z * (.26 * exp(-r * .020) + .020), f * (.35 + .60 * bras));
                }
                float bancs = Bruit(float3(d.xz / max(length(d.xz), 1e-4) * 3.1, h * 5. + _Time.y * .012), 1., 4, .55); return float4(lerp(c, Horizon(d) + halo * float3(.35, .45, .6), exp(-h * lerp(4., 17., Lis(bancs, .3, .7)))), 1.);   // banks of mist of uneven height
            }
            ENDHLSL
        }
    }
}
