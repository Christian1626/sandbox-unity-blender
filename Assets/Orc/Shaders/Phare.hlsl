// The cold light that comes out of the mask of the guardian, spell Cage: cut by the bars he bends and by his two blocks; at the end it goes out all around, and only the blocks stop it. The same tests as Gardien.Eclaire, which decides who is hurt. Set by GardienSorts.cs, dark the rest of the time.
#ifndef ORC_PHARE
#define ORC_PHARE
float _PhareTout; float4 _PhareOu; float4x4 _PhareTete, _PhareBloc0, _PhareBloc1;                      // where it is born, strength; to the space of his head, looking along -y; to each block, a cube from -1 to 1
TEXTURE2D(_PhareGrille);
#define PHARE float3(.035, .78, .80)
/// What a block lets through between a and a + d, with a soft edge. flou: one over the metres of it.
float PhareBloc(float4x4 m, float3 o, float3 e, float flou)
{
    float3 a = mul(m, float4(o, 1.)).xyz, d = mul((float3x3)m, e); d = abs(d) < 1e-5 ? 1e-5 : d; float3 x = (-1. - a) / d, y = (1. - a) / d, p = min(x, y), q = max(x, y); float n = max(max(p.x, p.y), p.z), f = min(min(q.x, q.y), q.z);
    return f < 0. || n > .99 ? 1. : saturate(.5 + (n - f) * flou);
}
/// Share of the light that reaches p.
float PhareVu(float3 p)
{
    float3 q = mul(_PhareTete, float4(p, 1.)).xyz, e = p - _PhareOu.xyz; float l = length(e), loin = 30. + 18. * _PhareTout, g = 1.; if (l > loin) return 0.; if (_PhareTout < .5) { if (q.y > -.3) return 0.; g = SAMPLE_TEXTURE2D_LOD(_PhareGrille, sampler_LinearClamp, q.xz / (-q.y * 3.) + .5, 0.).r; if (g < .004) return 0.; }
    return g * (1. - smoothstep(.57 * loin, loin, l)) * PhareBloc(_PhareBloc0, _PhareOu.xyz, e, l * 3.) * PhareBloc(_PhareBloc1, _PhareOu.xyz, e, l * 3.);
}
Light LumierePhare(float3 p)
{
    Light l = (Light)0; float3 e = _PhareOu.xyz - p; float d = dot(e, e); l.direction = e * rsqrt(max(d, 1e-4)); l.color = PHARE * 34.; l.distanceAttenuation = _PhareOu.w / (1. + d * .022); l.shadowAttenuation = PhareVu(p); l.layerMask = 0xFFFFFFFF; return l;
}
#endif
