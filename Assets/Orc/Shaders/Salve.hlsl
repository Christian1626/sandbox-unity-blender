// The three crescents of the salvo as every shader sees them: their shape, same laws as in Salve.cs, and what they do to the arena. Needs FxCommun.hlsl first.
#ifndef ORC_SALVE
#define ORC_SALVE
// All in metres of an orc of full size, foot included: world metres / _SortT. The light, the reflection and the wake take world positions.
// foot: x, z of the middle of the edge, strength, metres flown. heading: x, z, how far it is torn apart, heat of its wake. shape: half width, depth, height above the floor, breadth of the blade
float4 _SalPied[3], _SalCap[3], _SalForme[3];
#define FEU_SAL float3(1., .205, .032)
/// Half opening of the arc: more than a quarter turn, the tips come back towards him.
#define ARC_SAL 1.92
/// s: -1 at the left tip, 1 at the right one. Height and breadth, nothing at the tips.
float Galbe(float s) { return pow(saturate(1. - s * s), 1.05); }
/// Metres to the right of the crescent, metres ahead of the middle of its edge.
float2 Local(int i, float2 p) { float2 d = p - _SalPied[i].xy, f = _SalCap[i].xy; return float2(d.x * f.y - d.y * f.x, dot(d, f)); }
float2 Monde(int i, float2 l) { float2 f = _SalCap[i].xy; return _SalPied[i].xy + float2(f.y, -f.x) * l.x + f * l.y; }
/// Point of the edge at s, r: part of the radius.
float2 ArcSal(int i, float s, float r) { float4 F = _SalForme[i]; float2 a; sincos(s * ARC_SAL, a.x, a.y); return float2(a.x * r * F.x, (a.y * r - 1.) * F.y); }
/// The other way round: x, place along the arc; y, metres inside the edge.
float2 PlaceSal(int i, float2 l) { float4 F = _SalForme[i]; float2 a = float2(l.x / F.x, l.y / F.y + 1.); return float2(atan2(a.x, a.y) / ARC_SAL, (1. - length(a)) * .5 * (F.x + F.y)); }
/// Light of the fire on a surface, from the closest part of each arc.
float3 LueurSalve(float3 p, float3 n)
{
    p /= _SortT; float s = 0.; [unroll] for (int i = 0; i < 3; i++)
    {
        float f = _SalPied[i].z * (1. - _SalCap[i].z); [branch] if (f < .01) continue; float4 F = _SalForme[i]; float a = clamp(PlaceSal(i, Local(i, p.xz)).x, -.72, .72); float2 q = Monde(i, ArcSal(i, a, 1. - .45 * F.w / F.x)) - p.xz; float3 v = float3(q.x, F.z - p.y, q.y); float d2 = dot(v, v);
        s += f * (.6 + 1.2 * F.w) * (.78 + .5 * LIRE(float3(_Time.y * 6., a * 3., i), 0).x) * saturate(dot(n, v) / sqrt(d2 + .01) * .75 + .25) / (1. + d2 * .20);
    }
    return FEU_SAL * s * 3.4;
}
/// The arcs in still water: where the mirrored ray leaves the ring that carries each.
float3 RefletSalve(float3 p, float3 r)
{
    p /= _SortT; float s = 0.; [unroll] for (int i = 0; i < 3; i++)
    {
        float f = _SalPied[i].z * (1. - _SalCap[i].z); [branch] if (f < .01) continue; float4 F = _SalForme[i]; float2 a = Local(i, p.xz) / F.xy + float2(0., 1.), d = Local(i, r.xz + _SalPied[i].xy) / F.xy; float A = max(dot(d, d), 1e-5), b = dot(a, d), D = b * b - A * (dot(a, a) - .94); if (D <= 0.) continue; float t = (-b + sqrt(D)) / A; float2 q = a + d * t; float u = atan2(q.x, q.y) / ARC_SAL, y = p.y + r.y * t;
        s += f * step(0., t) * step(abs(u), 1.) * Gauss(y - F.z, .16) * (.55 + .8 * LIRE(float3(u * 5., y * .9 - _Time.y * 3., i), 0).x);
    }
    return FEU_SAL * s;
}
/// What a crescent leaves on the floor. x: heat between the slabs; y: scorched stone, ragged on its sides; z: glare right behind the blade.
float3 SillageSalve(float2 p)
{
    p /= _SortT; float3 h = 0.; float n = LIRE(float3(p * .55, 3.), 0).x * .6 + LIRE(float3(p * 1.9, 1.), 0).y * .4; [unroll] for (int i = 0; i < 3; i++) { [branch] if (_SalCap[i].w < .01) continue; float2 l = Local(i, p); float u = saturate(1. - pow(l.x / _SalForme[i].x, 2.)), b = (sqrt(u) - 1.) * _SalForme[i].y - l.y; float passe = _SalCap[i].w * step(b, _SalPied[i].w), dedans = Lis(u + n * .45, .06, .34); h = max(h, passe * dedans * float3(step(0., b) * exp(-b * .060), Lis(b, 0., 1.2), step(0., b) * exp(-b * .34) * (1. - _SalCap[i].z) * _SalPied[i].z)); } return h;
}
#endif
