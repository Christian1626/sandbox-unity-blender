// The orc under the basalt: how far the heat has spread on him, and what it does to his skin. His face, his hair and his cloths stay as they are. Needs FxCommun.hlsl first.
#ifndef ORC_EMBRASE
#define ORC_EMBRASE
float4 _OrcFeu;                                                                // where the fire starts, and the radius it has reached
float4 _OrcTete;                                                               // his head: centre and radius
float _OrcBraise;                                                              // 1 on fire, down to 0 when it dies out
float Embrasement(float3 ws)
{
    if (_OrcBraise <= 0.) return 0.; float b = LIRE(ws * 2.3 - float3(0, _Time.y * .5, 0), 0).x;
    return (1. - Lis(distance(ws, _OrcFeu.xyz) / _OrcT + b * .30, _OrcFeu.w - .30, _OrcFeu.w)) * Lis(_OrcBraise * 1.5 + b * .5, .25, .75) * Lis(distance(ws, _OrcTete.xyz) + b * .04, _OrcTete.w * .92, _OrcTete.w * 1.15);
}
/// Distance to the edge of the plate, which plate, and the way to that edge.
float Plaque(float2 x, out float id, out float2 vers)
{
    float2 c = floor(x), f = x - c, mr = 0.; float m = 8.; vers = 0.; id = 0.; int i, j;
    #define ALEA(q) frac(sin(float3(dot(q, float2(127.1, 311.7)), dot(q, float2(269.5, 183.3)), dot(q, float2(419.2, 371.9)))) * 43758.55)
    for (j = -1; j <= 1; j++) for (i = -1; i <= 1; i++) { float2 g = float2(i, j); float3 a = ALEA((c + g)); float2 r = g + a.xy - f; float d = dot(r, r); if (d < m) { m = d; mr = r; id = a.z; } }
    m = 8.; for (j = -1; j <= 1; j++) for (i = -1; i <= 1; i++) { float2 g = float2(i, j), r = g + ALEA((c + g)).xy - f, e = r - mr; if (dot(e, e) > 1e-5) { e = normalize(e); float d = dot((mr + r) * .5, e); if (d < m) { m = d; vers = e; } } } return m;
}
/// Black crust cut into plates by glowing cracks, and an outline of embers. m: metres on the surface, then which surface. pente: slope of the relief along m, the plates are bevelled and pitted.
float3 Croute(float3 m, float fresnel, float e, inout float3 albedo, inout float metal, inout float2 pente)
{
    float3 w = LIRE(m * 4., 0).yzw, w2 = LIRE(m * 13., 0).yzw; float id, i2; float2 b1, b2; float d = Plaque(m.xy * 5.2 + w.xy * .75 + w2.xy * .16 + m.z * 31., id, b1), d2 = Plaque(m.xy * 15. + w.xy + m.z * 17., i2, b2);
    float vif = Lis(LIRE(m * .9 - float3(0, _Time.y * .55, 0), 0).z + .35 * w.z, -.22, .42), grain = LIRE(m * 22., 0).x;                       // heat that wanders: some cracks go out while others flare up
    float fente = exp(-d * lerp(30., 13., vif)), fine = exp(-d2 * 26.) * Lis(id, .35, .8) * vif * .6, halo = exp(-d * 5.) * vif;
    pente = lerp(pente, -b1 * 1.05 * exp(-d * 7.) - b2 * .42 * exp(-d2 * 6.) + (id - .5) * float2(.34, -.26) + LIRE(m * 60., 0).xy * .30, e);                // each plate leans its own way
    albedo = lerp(albedo, float3(.040, .031, .027) * (.7 + 1.1 * grain + .7 * id) * (1. - .75 * exp(-d * 11.)), e * .95); metal *= 1. - .95 * e;
    return e * (Pal(.36 + .42 * fente * vif) * fente * (.35 + 1.75 * vif) + Pal(.46) * fine + Pal(.34) * halo * .34 + Pal(.47) * pow(fresnel, 3.8) * (.25 + 1.1 * vif));
}
#endif
