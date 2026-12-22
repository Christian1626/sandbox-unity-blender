#ifndef ORC_CIEL
#define ORC_CIEL
#include "FxCommun.hlsl"
// Shared by the sky and the mist, so that the floor melts into the horizon without a seam. Directions are Unity world directions.
#define HAUT_NUIT float3(.0016, .0024, .0062)
#define BAS_NUIT float3(.0065, .0105, .0230)
#define BRUME_NUIT float3(.0215, .0305, .0500)
/// Colour of the mist bank seen in this direction: brighter under the moon.
float3 Horizon(float3 d)
{
    float2 a = d.xz / max(length(d.xz), 1e-4), l = _MainLightPosition.xz / max(length(_MainLightPosition.xz), 1e-4);
    float n = Bruit(float3(a * 2.2, _Time.y * .015), 1., 3, .55); return BRUME_NUIT * (.35 + n * 1.3) * (1. + 1.1 * pow(saturate(dot(a, l) * .5 + .5), 5.));
}
#endif
