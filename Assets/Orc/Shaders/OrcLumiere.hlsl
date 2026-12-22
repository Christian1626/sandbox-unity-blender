// Light of the orc, shared by Solide.shader and Cheveux.shader. The arena stays a dark night: this only exists for the orc.
#ifndef ORC_LUMIERE
#define ORC_LUMIERE
float3 Ambiance(float3 n) { return lerp(float3(.105, .088, .082), float3(.150, .178, .250), smoothstep(-.7, .8, n.y)); }                 // warm stone below, cold sky above
float3 Decor(float3 r, float rug)                                             // what metal and lacquer reflect: horizon line and two soft boxes that turn with the camera, like the lamps
{
    float3 q = mul((float3x3)UNITY_MATRIX_V, r); float w = .10 + rug * .55;
    float3 c = lerp(float3(.125, .108, .105), float3(.26, .31, .42), smoothstep(-w, w, r.y + .05));
    c += float3(.62, .56, .49) * smoothstep(.86 - w, .90 + w * .30, dot(q, normalize(float3(.60, .62, .50)))) / (1. + rug * 2.2);
    return c + float3(.42, .55, .80) * smoothstep(.80 - w, .92 + w * .30, dot(q, normalize(float3(-.88, .22, .20)))) / (1. + rug * 2.2);
}
float3 Doux(float3 c) { float m = max(c.r, max(c.g, c.b)), a = .44, b = .44, x = m - a; return m <= a ? c : c * ((a + b * x / (x + b)) / m); }     // highlights roll off before pure white
#endif
