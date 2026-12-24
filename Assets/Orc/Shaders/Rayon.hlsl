// The moon beam as a line of light: what it sends to a surface, to the mist and to still water. Set by Rayon.cs, dark the rest of the time.
#ifndef ORC_RAYON
#define ORC_RAYON
float4 _RayonA, _RayonB;                                                             // start and strength; end
/// From p to the closest point of the beam.
float3 VersRayon(float3 p) { float3 d = _RayonB.xyz - _RayonA.xyz, w = p - _RayonA.xyz; return d * saturate(dot(w, d) / max(dot(d, d), 1e-4)) - w; }
float3 LueurRayon(float3 p, float3 n)
{
    [branch] if (_RayonA.w < .001) return 0.; float3 w = VersRayon(p); float d2 = dot(w, w); return float3(.60, .60, 1.) * _RayonA.w * saturate(dot(n, w) / sqrt(max(d2, 1e-4)) * .75 + .25) * 2.4 / (.95 + d2) * saturate(1. - d2 / 64.);
}
/// Glow of the beam seen along a ray: d is the closest they come.
float3 RefletRayon(float3 p, float3 r)
{
    [branch] if (_RayonA.w < .001) return 0.; float3 u = _RayonB.xyz - _RayonA.xyz, w = p - _RayonA.xyz; float b = dot(r, u), c = dot(u, u), e = dot(u, w), f = dot(r, w), k = c - b * b, s = saturate((e - b * f) / max(k, 1e-3)), t = max(s * b - f, 0.); float d = length(w + r * t - u * s);
    return float3(.62, .61, 1.) * _RayonA.w * (.75 * (1. - Lis(d, .30, .60)) + .12 / (.08 + d * d));
}
#endif
