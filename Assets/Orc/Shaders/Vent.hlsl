// What moves the living things of the arena: wind, blast of the slam, bodies. Shared by the trees, the grass, the leaves and the dust. Needs Ciel.hlsl first.
#ifndef ORC_VENT
#define ORC_VENT
float4 _BrumeSouffle, _BrumeFeu, _BrumeTraine, _OrcVue, _Follets[6], _FolletCoul, _Horde[100], _HordeLueur[100]; float _HordeTaille[100]; int _HordeN;   // same values as in Brume.shader
#define VENT_DIR float2(.86, .51)
/// Gusts that cross the arena: slow and wide, with a quick shiver on top. Metres of push for something one metre long.
float2 Vent(float3 p)
{
    float g = LIRE(float3(p.xz * .11 - VENT_DIR * _Time.y * .42, _Time.y * .05), 0).x, f = LIRE(float3(p.xz * .8 - VENT_DIR * _Time.y * 1.5, 4.), 0).y; return VENT_DIR * (.10 + .34 * saturate(g + .35)) + float2(-VENT_DIR.y, VENT_DIR.x) * f * .09 + VENT_DIR * f * .08;
}
/// Push of the blast that runs over the ground, outwards.
float2 Souffle(float2 p) { float2 d = p - _BrumeSouffle.xy; float r = max(length(d), .01), e = r - _BrumeSouffle.z; return d / r * _BrumeSouffle.w * (Gauss(e, 2.2) * 1.3 + .35 * step(e, 0.) * exp(min(e, 0.) * .25)); }
float3 Hash3(uint n) { n = n * 747796405u + 2891336453u; uint3 k = uint3(n, n * 1664525u + 1013904223u, n * 22695477u + 1u); k ^= k >> 16; k *= 0x45d9f3bu; k ^= k >> 16; k *= 0x45d9f3bu; k ^= k >> 16; return (k & 0xffffffu) / 16777216.; }
/// The copy of p closest to c, in a world that repeats every m metres.
float2 Replier(float2 p, float2 c, float m) { return p + m * round((c - p) / m); }
#if defined(ORC_CREVASSE)
/// 0 where a spell has opened the floor.
float Intact(float2 p)
{
    float r = 1.; [unroll] for (int k = 0; k < 2; k++) { float4 G = _FailleV[k]; [branch] if (G.w < .5) continue; float2 q = mul(_FailleM[k], float4(p.x, 0., p.y, 1.)).xz; if (!Dedans(q)) continue; float2 c = Champs(q, 0., G.w); r *= 1. - Ouvert(G, c.x) * (1. - Lis(c.y, .30, .75)); }
    [branch] if (_SillonV.w > .001) { float2 u = SillonUV(p); if (all(u > .01) && all(u < .99)) r *= lerp(1., Lis(SillonS(p).x, .8, 1.15), saturate(_SillonV.w)); } return r;
}
#endif
#endif
