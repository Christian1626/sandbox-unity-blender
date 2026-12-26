// Ground of act 1, painted once at launch by Acte1.cs and read by the floor, the grass and the mist. Outside the map, and in the old arena, everything is zero.
#ifndef ACTE1_HLSL
#define ACTE1_HLSL
TEXTURE2D(_ActeCarte); SAMPLER(sampler_ActeCarte);      // R black water of the lake, G ash, B bare earth and bone dust, A paved way
TEXTURE2D(_ActeBord);                                    // R distance to the edge of the walkable ground: .5 on the edge, 1 sixteen metres inside, 0 sixteen metres outside
float4 _ActeCarteV;                                      // corner of the map in the world (x, z), one over its side, 1 when act 1 is on
float4 _ActeAir;                                         // the same four weights for the air, all over the picture: they follow the camera along the road, a little after the ground
float4 _ActeAxe;                                         // way to the gate (x, z), then the place of the gate across it and along it: the paving runs that way
float4 _ActeChateau;                                     // way to the castle seen from the camera (x, z), its angular size (tangent of its half height), how much the sky still draws it (0: the real one is there)
/// Tint of the air of the place: ash greys it, bone dust warms it a little. One where act 1 is off.
float3 TeinteAir() { return 1. + _ActeAir.g * float3(.34, .10, -.16) + _ActeAir.b * float3(.10, .07, -.04); }
float4 ActeSol(float2 p)
{
    float2 u = (p - _ActeCarteV.xy) * _ActeCarteV.z; float4 a = _ActeCarteV.w * SAMPLE_TEXTURE2D_LOD(_ActeCarte, sampler_ActeCarte, u, 0) * step(0., min(u.x, u.y)) * step(max(u.x, u.y), 1.);
    a.r = max(a.r, _ActeAir.r * smoothstep(30., 44., distance(p, _WorldSpaceCameraPos.xz)) * (1. - smoothstep(0., .2, dot(a.gba, 1.)))); return a;      // the map is painted 45 m around the road: the lake goes on to the haze
}
/// 1 over the void under the bridge, 0 on the ground: painted ash and paving both at once, which exists nowhere else.
float ActeVide(float4 a) { return saturate((a.g + a.a - 1.1) * 1.25); }
/// Metres inside the walkable ground, negative outside, within 16.
float ActeBord(float2 p) { float2 u = (p - _ActeCarteV.xy) * _ActeCarteV.z; return _ActeCarteV.w > .5 ? (SAMPLE_TEXTURE2D_LOD(_ActeBord, sampler_ActeCarte, saturate(u), 0).r * 2. - 1.) * 16. : 16.; }
#if defined(ORC_FX_COMMUN)
/// Added to the level of the puddles of Sol.shader: the lake first shows as larger puddles, then as sheets with slabs that stand out, then covers all. Along the edge of the walkable ground flat stones come out of the lake by groups. Ash drinks everything.
float ActeEau(float2 p, float4 a) { float b = 0.; [branch] if (a.r > .5) { b = ActeBord(p); b = smoothstep(-13., -5., b) * (1. - smoothstep(.5, 4., b)) * (1. - smoothstep(26., 42., distance(p, _WorldSpaceCameraPos.xz))) * smoothstep(.02, .30, LIRE(float3(p * .10, 17.), 0).x + .35 * LIRE(float3(p * .31, 6.), 0).y); } return (1.42 - 1.75 * b) * smoothstep(0., .95, a.r) - .9 * smoothstep(0., .5, a.g) - .12 * a.b - .09 * a.a; }
float3 ActeHash(float2 c) { float3 q = frac(float3(c.xyx) * float3(.1031, .1030, .0973)); q += dot(q, q.yxz + 33.33); return frac((q.xxy + q.yzz) * q.zyx); }
/// The paving stone under p: rows laid across the way, stones of uneven width. x: place from its heart, across and along the way; m: its heart in the world; d: metres to its edge; h: its numbers; axe: metres from the middle of the way
struct Pave { float2 x, m; float3 h; float d, axe; };
Pave Paver(float2 p)
{
    Pave o; float2 A = _ActeAxe.xy, q = float2(p.x * A.y - p.y * A.x, dot(p, A)) - _ActeAxe.zw; o.axe = q.x; q += LIRE(float3(p * .45, 11.), 0).xy * .16 + LIRE(float3(p * 2.3, 4.), 0).zw * .025;
    float y = q.y / .86, k = floor(y); if (y < k + (ActeHash(float2(k, 5.)).x - .5) * .34) k -= 1.; else if (y >= k + 1. + (ActeHash(float2(k + 1., 5.)).x - .5) * .34) k += 1.; float3 r = ActeHash(float2(k, 5.)); float y0 = k + (r.x - .5) * .34, y1 = k + 1. + (ActeHash(float2(k + 1., 5.)).x - .5) * .34, l = lerp(1.05, 1.55, r.z);
    float x = q.x / l + r.y * 9., i = floor(x); if (x < i + (ActeHash(float2(i, k)).x - .5) * .5) i -= 1.; else if (x >= i + 1. + (ActeHash(float2(i + 1., k)).x - .5) * .5) i += 1.; float x0 = i + (ActeHash(float2(i, k)).x - .5) * .5, x1 = i + 1. + (ActeHash(float2(i + 1., k)).x - .5) * .5;
    float2 c = float2(((x0 + x1) * .5 - r.y * 9.) * l, (y0 + y1) * .43), d = float2((x1 - x0) * l * .5, (y1 - y0) * .43); o.h = ActeHash(float2(i * 3. + 7., k * 5. + 2.)); o.x = q - c; float2 e = abs(o.x) - d + .10; o.d = .10 - length(max(e, 0.)) - min(max(e.x, e.y), 0.); c += _ActeAxe.zw; o.m = c.x * float2(A.y, -A.x) + c.y * A; return o;
}
/// Paving stones appear one by one: is this one there? The map is read at its heart.
float Pose(Pave o) { return step(.10 + .80 * o.h.z, ActeSol(o.m).a); }
#endif
#endif
