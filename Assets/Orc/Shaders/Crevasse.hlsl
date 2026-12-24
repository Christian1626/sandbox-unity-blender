// The broken floor: a height map of the rift, in metres, in the frame of the effect. Shared by the floor, which is dug, and by the stones, which its lava lights.
#ifndef ORC_CREVASSE
#define ORC_CREVASSE
TEXTURE2D(_FailleCarte); TEXTURE2D(_FailleChamps); TEXTURE2D(_EntailleCarte); TEXTURE2D(_EntailleChamps);                                  // height; how far along the rift, signed distance to its edge
float4x4 _FailleM[2]; float4 _FailleV[2];                                           // world to effect; front of the opening, heat, how open, 1 when alive, 2 for the gash of the giant steel: same thing, narrow, with no lava
#define FAILLE_COTE 19.
#define FAILLE_ORIG float2(-9.5, -1.5)
#define HAUT_MAX .075
#define FAILLE_TEXEL (FAILLE_COTE / 2048.)
float Carte(float2 q, float l, float w) { q = (q - FAILLE_ORIG) / FAILLE_COTE; [branch] if (w > 1.5) return SAMPLE_TEXTURE2D_LOD(_EntailleCarte, sampler_LinearClamp, q, l).r; return SAMPLE_TEXTURE2D_LOD(_FailleCarte, sampler_LinearClamp, q, l).r; }
float2 Champs(float2 q, float l, float w) { q = (q - FAILLE_ORIG) / FAILLE_COTE; [branch] if (w > 1.5) return SAMPLE_TEXTURE2D_LOD(_EntailleChamps, sampler_LinearClamp, q, l).rg; return SAMPLE_TEXTURE2D_LOD(_FailleChamps, sampler_LinearClamp, q, l).rg; }
bool Dedans(float2 q) { float2 u = (q - FAILLE_ORIG) / FAILLE_COTE; return all(u > .004) && all(u < .996); }
float Ouvert(float4 v, float loin) { return Lis(v.x - loin, 0., .07) * v.z; }
float Chaud(float4 v, float loin) { return v.y * (1.12 - .14 * loin); }
float Niveau0(float4 v) { return v.w > 1.5 ? lerp(-.62, -.34, saturate(v.y)) : lerp(-.40, -.17, saturate(v.y)); }                  // the lava sinks as it cools
/// Glow of hot rock. Written as seen on screen, so that yellow never turns to lemon.
float3 Incandescence(float t)
{
    const float3 K[6] = { float3(0, 0, 0), float3(.030, .0012, .0004), float3(.26, .010, .0015), float3(1.05, .095, .006), float3(1.75, .40, .030), float3(2.10, .92, .17) };
    t = saturate(t / 1.2) * 5.; int i = min((int)t, 4); return lerp(K[i], K[i + 1], t - i);
}
/// Light that the lava sends to a surface at p.
float3 LueurLave(float3 p, float3 n)
{
    float3 c = 0.;
    [unroll] for (int k = 0; k < 2; k++)
    {
        float4 v = _FailleV[k]; [branch] if (v.w < .5) continue; float3 q = mul(_FailleM[k], float4(p, 1.)).xyz; [branch] if (!Dedans(q.xz)) continue;
        const float E = .14; float2 m = Champs(q.xz, 1., v.w), g = float2(Champs(q.xz + float2(E, 0), 1., v.w).y - Champs(q.xz - float2(E, 0), 1., v.w).y, Champs(q.xz + float2(0, E), 1., v.w).y - Champs(q.xz - float2(0, E), 1., v.w).y) / (2. * E);
        float o = Ouvert(v, m.x), h = saturate(Chaud(v, m.x)), y = q.y - Niveau0(v), s = max(m.y, 0.); float3 d = float3(-g.x * (s + .08), -max(y, .02) * .7, -g.y * (s + .08)), w = mul(d, (float3x3)_FailleM[k]); float r = s * s + y * y * .6;
        c += float3(1., .155, .018) * o * pow(h, 1.3) * saturate(dot(n, normalize(w)) * .62 + .38) * 2.9 / (.055 + r * 6.);
    }
    return c;
}
#endif
