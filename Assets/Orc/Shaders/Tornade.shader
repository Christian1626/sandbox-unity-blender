// Body of the tornado of the orc, marched at half size right after the mist, see BrumeVolume.cs. Ropes of black smoke that climb as they turn, red from within, with an opening between the camera and the orc: he must be seen in the middle of it. The sharp fire is laid over it by TornadeCoque.shader.
Shader "Orc/Tornade"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            ZWrite Off  ZTest Always  Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment frag
            #include "FxCommun.hlsl"
            #include "Tornade.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            #define PAS 22
            float4 _OrcVue;                                                          // chest of the orc
            /// Thickness of the smoke at p. u: 0 on the axis, 1 on the wall. n: the noise that tears it. rad: away from the axis.
            float Corps(float3 p, out float u, out float n, out float h, out float2 rad)
            {
                h = p.y / _TorPied.z; float2 d = p.xz - AxeTor(p.y); float r = length(d); rad = d / max(r, 1e-3); u = r / RayonTor(h); n = 0.; if (u > 1.5 || h > 1.) return 0.;
                // ropes: a field stretched along the height, then twisted
                float s, c; sincos(_TorForme.w - p.y * .85, s, c); float4 g = LIRE(float3(float2(d.x * c + d.y * s, d.y * c - d.x * s) * .55, p.y * .14 + _Time.y * .3), 0);
                float coque = Gauss(u - .82, .27) + .40 * (1. - u) * step(u, 1.), pied = 1. - Lis(p.y, .1, 1.3), b = coque * 1.05 + g.x * 1.5 + pied * .20 * Gauss(u - .95, .45) - .56 - .95 * Lis(h + g.w * .25, .55, 1.) - (1. - _TorPied.w) * .9 - _TorVent.w * (1.7 - .8 * h) - .9 * Lis(u, 1.05, 1.5);
                if (b < -.75) return 0.;
                // threads along the ropes. One turn is one period of the noise: no seam
                float a = 16. * (atan2(d.y, d.x) - _TorForme.w) * .1591549; float3 q = float3(a, p.y * 2.2 + a + g.y * 1.5, r * 1.1 + g.z); n = LIRE(q, 0).x * .66 + LIRE(q * 2. + 3., 0).y * .44; b += n * 1.05; n = n * .75 + g.x * .85; return b;
            }
            float4 frag(Varyings i) : SV_Target
            {
                float3 o = _WorldSpaceCameraPos / _SortT, v = ComputeWorldSpacePosition(i.texcoord, SampleSceneDepth(i.texcoord), UNITY_MATRIX_I_VP) / _SortT - o; float fin = length(v), H = _TorPied.z; v /= fin;
                // where the ray crosses the cylinder that holds this part of the funnel: the steps are not wasted around it
                float2 e = o.xz - _TorPied.xy; float A = dot(v.xz, v.xz), y = o.y - v.y * dot(e, v.xz) / max(A, .02), t0 = .4, t1 = min(fin, 90.); float hc = saturate((y + 1.6 + 5. * abs(v.y)) / H); float2 c = _TorPied.xy + _TorVent.xy * hc * hc * .7; e = o.xz - c;
                float R = RayonTor(hc) * 1.35 + .9 + .3 * length(_TorVent.xy) * hc, b = dot(e, v.xz), D = b * b - A * (dot(e, e) - R * R); if (A > .02) { if (D <= 0.) return 0.; D = sqrt(D); t0 = max(t0, (-b - D) / A); t1 = min(t1, (-b + D) / A); }
                if (abs(v.y) > 1e-4) { float ya = -o.y / v.y, yb = (H - o.y) / v.y; t0 = max(t0, min(ya, yb)); t1 = min(t1, max(ya, yb)); } if (t1 <= t0) return 0.;
                // how close the ray passes to the orc: clear in front of him, darker behind
                float so, ouvert, ombre; Ouvrir(o, v, _OrcVue.w, so, ouvert, ombre);
                uint2 px = (uint2)i.positionCS.xy & 1; float ds = (t1 - t0) / PAS, j = (px.x ^ px.y ? (px.y ? .625 : .875) : (px.y ? .375 : .125)), T = 1.; float3 C = 0.; float2 L = normalize(_MainLightPosition.xz + 1e-4); float chaud = _TorVent.z * (1. - .75 * _TorVent.w);      // four offsets, averaged when it is laid over the picture
                [loop] for (int k = 0; k < PAS; k++)
                {
                    float s = t0 + (k + j) * ds; float3 p = o + v * s; float u, n, h; float2 rad; float d = Corps(p, u, n, h, rad); if (d <= 0.) continue; float av = 1. - Lis(s, so - 1.2, so + .4);
                    float lisere = 1. - Lis(d, .0, .34); d = min(d, 1.1) * (1. - ouvert * av) * Lis(s, .8, 4.) * saturate((fin - s) * 2.5); float a = 1. - exp(-d * 2.2 * ds); if (a < .002) continue;
                    // smoke first: nearly black, blue on the side of the moon, red where it hangs over the fire. The fire keeps the foot and the heart of the ropes; the rim of a rope glows
                    float x = saturate(chaud * (.64 - .95 * h - .45 * Lis(u, .55, 1.25) - .40 * ombre * (1. - av)) + n * .95), feu = Lis(x, .34, .66) * chaud, lune = saturate(.5 + .5 * dot(rad, L));
                    float3 fum = lerp(FUM_S * 1.5, BRU_C * .60, lune * lune * saturate(.35 + n)) + Pal(.34) * chaud * .34 * exp(-u * 1.1) * (1. - .75 * h), c3 = lerp(fum, Pal(.12 + x * .52) * (.24 + x * x * 1.6), feu) + Pal(.40) * lisere * chaud * .22 * (1. - .8 * h);
                    C += T * a * c3; T *= 1. - a; if (T < .02) break;
                }
                return float4(C, 1. - T);
            }
            ENDHLSL
        }
    }
}
