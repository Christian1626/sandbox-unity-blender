// Digs the furrow of the moon beam, on a map of the floor. Pass 0 keeps the furthest inside the beam each place has ever been, pass 1 breaks the floor there: same honeycombs as Editor/Crevasses.cs, worked out live because she can turn while the beam digs.
Shader "Hidden/Orc/Sillon"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
    HLSLINCLUDE
    #pragma target 4.5
    #include "FxCommun.hlsl"
    #include "Sillon.hlsl"
    float4 _SillonA, _SillonB;                                                       // both ends of the beam on the floor: x, z; then width of the brush, now
    struct V { float4 cs : SV_POSITION; float2 p : TEXCOORD0; };
    V vert(uint i : SV_VertexID)
    {
        float2 d = _SillonB.xy - _SillonA.xy, u = d / max(length(d), 1e-4), n = float2(u.y, -u.x), k = float2(i == 1 || i == 2 || i == 4, i == 2 || i == 4 || i == 5) * 2. - 1.;
        V o; o.p = (_SillonA.xy + _SillonB.xy) * .5 + u * k.x * (length(d) * .5 + _SillonA.z) + n * k.y * _SillonA.z; float2 c = SillonUV(o.p) * 2. - 1.;
    #if UNITY_UV_STARTS_AT_TOP
        c.y = -c.y;
    #endif
        o.cs = float4(c, .5, 1.); return o;
    }
    float3 Has(float2 c) { float3 q = frac(float3(c.xyx) * float3(.1031, .1030, .0973)); q += dot(q, q.yxz + 33.33); return frac((q.xxy + q.yzz) * q.zyx); }
    float2 Coeur(float2 c, float t, float g) { return (c + .5 + (Has(c + g).xy - .5) * .86) * t; }
    ENDHLSL
    SubShader
    {
        ZTest Always  ZWrite Off  Cull Off
        Pass
        {
            Blend One One  BlendOp Max
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 frag(V i) : SV_Target
            {
                float2 d = _SillonB.xy - _SillonA.xy, w = i.p - _SillonA.xy; float l = max(length(d), 1e-3), z = clamp(dot(w, d) / l, 0., l), n = LIRE(float3(i.p * .9, 2.), 0).x * .5 + LIRE(float3(i.p * 2.7, 4.), 0).y * .28;
                float s = length(w - d / l * z) - (lerp(.02, .66, Lis(z, .2, 5.5)) + .025 * max(z - 4.5, 0.)) * (1. + n * .75); return float4(-s, s < .12 ? _SillonB.w : 0., 0., 0.);       // narrow at her feet, wide where the beam grazes the floor
            }
            ENDHLSL
        }
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 frag(V i) : SV_Target
            {
                const float GRAND = .80, PETIT = .21; float2 p = i.p; float s = SillonS(p).x; if (s > 1.35) return 0.;
                float2 w = p + float2(LIRE(float3(p * 2.2, 1.), 0).x, LIRE(float3(p * 2.2, 5.), 0).y) * .030 + float2(LIRE(float3(p * 9., 3.), 0).x, LIRE(float3(p * 9., 7.), 0).y) * .007; int x, y; float h = 0.;
                // slabs, heaved or sunk as a whole
                float2 a = 0., b = 0., ia = 0.; float da = 9., db = 9.; float2 g = floor(w / GRAND);
                for (y = -2; y <= 2; y++) for (x = -2; x <= 2; x++) { float2 k = g + float2(x, y), c = Coeur(k, GRAND, 11.); float e = distance(w, c); if (e < da) { db = da; b = a; da = e; a = c; ia = k; } else if (e < db) { db = e; b = c; } }
                float sc = SillonS(a).x, pres = 1. - Lis(sc, .15, .85); float3 r = Has(ia + 22.); h = pres * (lerp(-.060, .130, r.x) * saturate(1.1 - max(s, 0.) / .95) + (r.y - .5) * .16 * (w.x - a.x) + (r.z - .5) * .16 * (w.y - a.y)); h -= .075 * pres * pow(saturate(1. - dot((a + b) * .5 - w, normalize(b - a)) / .024), 1.5);
                // stones: gone in the furrow, chipped along its edge
                float2 m = 0., im = 0.; float dm = 9.; g = floor(w / PETIT); for (y = -2; y <= 2; y++) for (x = -2; x <= 2; x++) { float2 k = g + float2(x, y), c = Coeur(k, PETIT, 31.); float e = distance(w, c); if (e < dm) { dm = e; m = c; im = k; } }
                float sm = SillonS(m).x, vide = 9., joint = 9.; float3 q = Has(im + 41.); for (y = -1; y <= 1; y++) for (x = -1; x <= 1; x++) { if (x == 0 && y == 0) continue; float2 c = Coeur(im + float2(x, y), PETIT, 31.); float e = dot((m + c) * .5 - w, normalize(c - m)); joint = min(joint, e); if (SillonS(c).x < 0.) vide = min(vide, e); }
                if (sm < 0.)                                                                // at the bottom: slabs thrown over one another, rubble between them
                {
                    float fond = lerp(-.10, -.40, Lis(-sm, 0., .45)), bord = dot((a + b) * .5 - w, normalize(b - a)), gros = fond + .09 + (r.x - .5) * .24 + (r.y - .5) * .85 * (w.x - a.x) + (r.z - .5) * .85 * (w.y - a.y) - .5 * saturate(1. - (bord - .05 * q.x) / .05), petit = fond - .07 + (q.x - .5) * .20 + (q.y - .5) * .9 * (w.x - m.x) + (q.z - .5) * .9 * (w.y - m.y) - .10 * pow(saturate(1. - joint / .035), 1.4);
                    h = sc < -.05 && r.x + r.y * .3 > .42 ? max(gros, petit) : petit;
                }
                else { if (q.x < .42 * exp(-sm / .12)) h -= lerp(.02, .07, q.y); h -= .055 * pow(saturate(1. - vide / (.015 + .045 * q.z)), 1.6); }
                return clamp(h, SILLON_FOND, SILLON_HAUT);
            }
            ENDHLSL
        }
    }
}
