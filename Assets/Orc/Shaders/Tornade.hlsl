// The tornado of the orc as every shader sees it: its shape, same laws as in Tornade.cs, and the light it throws on the arena. Needs FxCommun.hlsl first.
// Everything here is in the metres of an orc of full size, foot included: world metres / _SortT. The light and the reflection take world positions.
#ifndef ORC_TORNADE
#define ORC_TORNADE
float4 _TorPied, _TorForme, _TorVent;      // foot (x, z), height, strength (0: none); radius at the floor, at the chest, at the top, angle turned; lag of the top (x, z), heat, age of the end
#define FEU_TOR float3(1., .205, .032)
float2 AxeTor(float y) { float h = y / _TorPied.z; return _TorPied.xy + _TorVent.xy * h * h + .75 * h * float2(sin(y * .42 - _Time.y * 2.3), cos(y * .35 - _Time.y * 1.9)); }
float RayonTor(float h) { h = saturate(h); float x = saturate(h / .16); return lerp(_TorForme.x, _TorForme.y, x * x * (3. - 2. * x)) + (_TorForme.z - _TorForme.y) * pow(h, 1.4); }
/// How close the ray passes to the orc: so, how far along it he stands; ouvert, how clear the fire must be in front of him; ombre, how much colder behind.
void Ouvrir(float3 o, float3 v, float jeu, out float so, out float ouvert, out float ombre)
{
    float3 cible = float3(_TorPied.x, lerp(1.7, 2.3, _TorPied.w), _TorPied.y); so = dot(cible - o, v); float3 w = o + v * so - cible; w.y = max(abs(w.y) - .7, 0.); float w2 = dot(w, w); ouvert = min(1.45 * exp(-w2 * .19), .98) * jeu; ombre = min(1.05 * exp(-w2 * .17), .85) * jeu;
}
/// Light of the column on a surface: it comes from the axis, a little above, and the ropes sweep it round. Not on the orc himself, who has his own lamp.
float3 LueurTornade(float3 p, float3 n)
{
    float f = _TorPied.w * _TorVent.z * (1. - _TorVent.w); [branch] if (f < .01) return 0.; p /= _SortT; float2 d = p.xz - _TorPied.xy; float r = length(d), a = 16. * (atan2(d.y, d.x) - _TorForme.w) * .1591549; float3 l = normalize(float3(-d.x, 1.2 + _TorPied.z * .16, -d.y));
    float rais = saturate(.80 + 1.5 * LIRE(float3(a * .5, r * .10, _Time.y * .8), 0).x) * (.85 + .5 * LIRE(float3(_Time.y * 7., 0., 3.), 0).y); return FEU_TOR * f * rais * saturate(dot(n, l) * .65 + .35) * Lis(r, 1.3, 2.8) * 8. / (1. + r * r * .018);
}
/// The column in still water: closest approach of the mirrored ray to the axis.
float3 RefletTornade(float3 p, float3 r)
{
    float f = _TorPied.w * _TorVent.z * (1. - _TorVent.w); [branch] if (f < .01) return 0.; p /= _SortT; float2 x = _TorPied.xy - p.xz; float t = dot(x, r.xz) / max(dot(r.xz, r.xz), 1e-4), y = p.y + r.y * t; return FEU_TOR * f * step(0., t) * Gauss(length(x - r.xz * t), RayonTor(y / _TorPied.z)) * (1. - Lis(y, _TorPied.z * .3, _TorPied.z)) * (.55 + .8 * LIRE(float3(0., y * .9 - _Time.y * 3., 2.), 0).x);
}
#endif
