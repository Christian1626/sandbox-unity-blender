// Water that is really pushed: heights of its surface in a picture of the 32 m around the orc, kept by Ondes.cs and read by Sol.shader. x height in metres, y how much it moves in one step, z how fast waves run there: 0 in a trunk, on a slab, on dry ground.
Shader "Hidden/Orc/Ondes"
{
    SubShader
    {
        ZTest Always  ZWrite Off  Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #pragma vertex vert
        #pragma fragment frag
        #include "Assets/Orc/Shaders/FxCommun.hlsl"
        #include "Assets/Orc/Shaders/Acte1.hlsl"
        #define N 768
        Texture2D<float4> _OndesEtat; float4 _OndesCoin, _OndesGlisse, _OndesPart;          // corner in the world (x, z), side of a texel; texels the picture has slid by, 1 to start anew, number of obstacles; which part of the frame this step is, share of a step still to come
        float2 Monde(float2 pixel) { return _OndesCoin.xy + pixel * _OndesCoin.z; }
        ENDHLSL
        Pass
        {
            Name "Avancer"
            HLSLPROGRAM
            float4 _Obstacles[256];
            float4 vert(uint id : SV_VertexID) : SV_POSITION { return float4(id == 1 ? 3. : -1., id == 2 ? 3. : -1., 0., 1.); }
            /// Pull of the waves over this ground, 1 in open water. The bed is uneven: a front that comes in round bends, thins out and breaks up.
            float Fond(float2 p)
            {
                float4 a = ActeSol(p); float f = LIRE(float3(p * .15, 5.), 0).x + .45 * LIRE(float3(p * .47, 1.), 0).y + .12 * LIRE(float3(p * 1.9, 7.), 0).z + (_ActeCarteV.w > .5 ? ActeEau(p, a) : 0.), m = Lis(f, .22, .42);      // the water of Sol.shader
                [loop] for (int k = 0; k < (int)_OndesGlisse.w; k++) m *= Lis(distance(p, _Obstacles[k].xy) - _Obstacles[k].z, -.12, .08); return m * 1.25 * clamp(1. + 1.1 * LIRE(float3(p * .42, 9.), 0).x + .7 * LIRE(float3(p * 1.3, 2.), 0).y, .35, 1.7);
            }
            float4 frag(float4 pos : SV_POSITION) : SV_Target
            {
                int2 i = pos.xy, j = i + (int2)_OndesGlisse.xy; [branch] if (_OndesGlisse.z > .5 || any(j < 0) || any(j >= N)) return float4(0., 0., Fond(Monde(pos.xy)), 0.);
                float4 o = _OndesEtat.Load(int3(j, 0)); [branch] if (o.z < .001) return float4(0., 0., o.z, 0.);
                // Sixteen neighbours, one and four texels away, stand for the wide kernel of Tessendorf's iWave (13 x 13): waves run at .89 m/s when 60 cm long, .72 at 30 cm, .46 at 15 cm, as real ones do and the same in every direction. So a push opens into a train of ripples, not into one hard line
                #define E(x, y) _OndesEtat.Load(int3(clamp(j + int2(x, y), 0, N - 1), 0)).xy
                float2 pres = E(1, 0) + E(-1, 0) + E(0, 1) + E(0, -1), coins = E(1, 1) + E(-1, 1) + E(1, -1) + E(-1, -1), loin = E(4, 0) + E(-4, 0) + E(0, 4) + E(0, -4), biais = E(3, 3) + E(-3, 3) + E(3, -3) + E(-3, -3);
                float tire = .02739 * pres.x + .00599 * coins.x + .00300 * loin.x + .00325 * biais.x - .15852 * o.x, frotte = (4. * pres.y + coins.y - 20. * o.y) / 6.; float2 e = min(i, N - 1 - i); float bord = saturate(min(e.x, e.y) / 48.) * Lis(o.z, 0., .3);      // nothing comes back from the edge of the picture
                float v = (o.y + o.z * tire + .012 * frotte) * lerp(.86, .996, bord); return float4((o.x + v) * lerp(.90, .9995, bord), v, o.z, 0.);                      // the thinner a ripple, the sooner it dies
            }
            ENDHLSL
        }
        Pass
        {
            Name "Toucher"
            Blend One One  ColorMask R
            HLSLPROGRAM
            float4 _Ou[256], _Quoi[256];                                                        // place at the last step and now (x, z); radius, depth then, depth now, heading of a foot, or 100: a blade drawn through the water, 200: a blow
            struct V { float4 cs : SV_POSITION; nointerpolation uint k : TEXCOORD0; };
            V vert(uint id : SV_VertexID)
            {
                V o; o.k = id / 6; uint c = id % 6; float2 u = float2(c == 1 || c == 2 || c == 4 ? 1. : 0., c == 2 || c == 4 || c == 5 ? 1. : 0.); float4 m = _Ou[o.k]; float r = _Quoi[o.k].x * 3.6;
                u = lerp(min(m.xy, m.zw) - r, max(m.xy, m.zw) + r, u); u = (u - _OndesCoin.xy) / (_OndesCoin.z * N); o.cs = float4(u.x * 2. - 1., 1. - u.y * 2., 0., 1.); return o;
            }
            float Pied(float2 q, float4 f) { float2 d = float2(sin(f.w), cos(f.w)); q -= d * clamp(dot(q, d), -1.2 * f.x, 1.2 * f.x); return exp(-dot(q, q) / (f.x * f.x)); }
            float4 frag(V i) : SV_Target
            {
                float4 m = _Ou[i.k], f = _Quoi[i.k]; float2 p = Monde(i.cs.xy); p += f.x * .9 * LIRE(float3(p * .45 / f.x, 3.), 0).xy;      // nothing that enters water is round
                if (f.w > 150.) { float2 q = p - m.zw; float d = dot(q, q) / (f.x * f.x); return _OndesPart.x > 0. ? 0. : -f.z * (1. - d) * exp(-d); }                              // pushed down in the middle, up around: no water is added
                float2 a = lerp(m.xy, m.zw, _OndesPart.x), b = lerp(m.xy, m.zw, _OndesPart.y);
                if (f.w > 50.) { float2 ab = b - a; float l = max(dot(ab, ab), 1e-6), t = dot(p - a, ab) / l, s = (p.x - a.x) * ab.y - (p.y - a.y) * ab.x; s = s * s / (l * f.x * f.x); return t < 0. || t >= 1. ? 0. : -f.z * (1. - 2. * s) * exp(-s); }
                return lerp(f.y, f.z, _OndesPart.y) * Pied(p - b, f) - lerp(f.y, f.z, _OndesPart.x) * Pied(p - a, f);      // what sinks pushes its own volume aside, what comes out leaves a hole: the sum is the same whatever the number of steps
            }
            ENDHLSL
        }
        Pass
        {
            Name "Pente"
            HLSLPROGRAM
            float4 vert(uint id : SV_VertexID) : SV_POSITION { return float4(id == 1 ? 3. : -1., id == 2 ? 3. : -1., 0., 1.); }
            float H(int x, int y) { float2 o = _OndesEtat.Load(int3(clamp(int2(x, y), 0, N - 1), 0)).xy; return o.x - o.y * _OndesPart.z; }                              // between two steps, for screens faster than the water
            float4 frag(float4 pos : SV_POSITION) : SV_Target { int2 i = pos.xy; float2 s = float2(H(i.x + 1, i.y) - H(i.x - 1, i.y), H(i.x, i.y + 1) - H(i.x, i.y - 1)) / (2. * _OndesCoin.z); return float4(s / sqrt(1. + dot(s, s) * 110.), 0., 0.); }      // never steeper than .095, or the mirror breaks into shreds at his feet
            ENDHLSL
        }
    }
}
