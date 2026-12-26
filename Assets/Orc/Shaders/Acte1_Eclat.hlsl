// Cold white light of the shard of the Moon that fell in the ash forest. No real lamp: whoever wants to be lit by it adds LueurEclat(ws, n) times its colour. Set by Acte1_Eclat.cs; zero everywhere else.
#ifndef ACTE1_ECLAT
#define ACTE1_ECLAT
float4 _EclatLune, _EclatAxe;                                                               // the foot of its cleft in the world, how strong it glows now; middle of the rock (x, z) and where the cleft looks (x, z)
float3 LueurEclat(float3 ws, float3 n)
{
    float3 v = _EclatLune.xyz + float3(0., 2.2, 0.) - ws; float d2 = dot(v, v), p = _EclatLune.w * saturate(1. - d2 / 400.); [branch] if (p <= 0.) return 0.;      // nothing beyond 20 m
    float a = atan2(v.z, v.x), t = _Time.y, raie = sin(a * 5. + 1.3 * sin(t * .11)) * sin(a * 11. - t * .09 + 2.) + .5 * sin(a * 23. + 2. * sin(t * .07)); p *= p * (1. + .42 * raie * saturate(d2 * .05));      // it comes out of cracks: rays, that swing slowly
    return float3(.74, .86, 1.) * p * 2.4 / (1. + d2 * .085) * saturate(dot(n, v) / sqrt(d2) * .75 + .25);
}
#endif
