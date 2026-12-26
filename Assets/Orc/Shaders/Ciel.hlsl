#ifndef ORC_CIEL
#define ORC_CIEL
#include "FxCommun.hlsl"
#include "Acte1.hlsl"
// Shared by the sky and the mist, so that the floor melts into the horizon without a seam. Directions are Unity world directions.
#define HAUT_NUIT float3(.0016, .0024, .0062)
#define BAS_NUIT float3(.0065, .0105, .0230)
#define BRUME_NUIT float3(.0215, .0305, .0500)
#define RAYON_LUNE (_ActeCarteV.w > .5 ? .0868 : .062)      // the disc of Ciel.shader, in radians
/// Colour of the mist bank seen in this direction: brighter under the moon.
float3 Horizon(float3 d)
{
    float2 a = d.xz / max(length(d.xz), 1e-4), l = _MainLightPosition.xz / max(length(_MainLightPosition.xz), 1e-4);
    float n = Bruit(float3(a * 2.2, _Time.y * .015), 1., 3, .55); float bord = (d.y / max(length(d.xz), 1e-4) + .038) / .036;      // over the lake a thin bright line of mist lies on the far edge of the water
    return BRUME_NUIT * TeinteAir() * (.35 + n * 1.3) * (1. + _ActeAir.r * 1.25 * (.45 + n) * exp(-bord * bord)) * (1. + 1.1 * pow(saturate(dot(a, l) * .5 + .5), 5.));
}
/// What stands behind something far away: the low part of Ciel.shader, without its stars, clouds and castle. d: from the eye.
float3 Fond(float3 d)
{
    float h = max(d.y, 0.), m = dot(normalize(d.xz), normalize(_MainLightPosition.xz)) * .5 + .5; float3 c = lerp(lerp(BAS_NUIT, HAUT_NUIT, pow(saturate(h * 1.5), .6)), float3(.0083, .0121, .0218) + BRUME_NUIT * (.15 + .4 * pow(saturate(m), 5.)), 1. - Lis(h, .09, .17));
    return lerp(c, Horizon(d), exp(-h * 9.));
}
/// Scenery takes the colour of what is behind it before the camera stops drawing, at 90 m: nothing is left to see when Fondre drops it. debut: how far away it begins; later for the gate, which takes over from the painted castle.
float3 Partir(float3 c, float3 ws, float debut = 62.) { float3 d = ws - _WorldSpaceCameraPos; float parti = Lis(length(d.xz), debut, 85.); [branch] if (parti > 0.) c = lerp(c, Fond(normalize(d)), parti); return c; }
/// Gaps in the clouds: 0 in their shade, 1 under a moonbeam. The same all along the light, so a pool on the floor sits at the foot of its beam in the mist.
float Trouee(float3 p)
{
    float3 L = _MainLightPosition.xyz, x = normalize(cross(L, float3(0, 1, 0))), y = cross(x, L), q = float3(dot(p, x) * .20 + _Time.y * .018, dot(p, y) * .32, _Time.y * .015);
    return Lis(LIRE(q, 0).x + .35 * LIRE(q * 2.6, 0).y, -.10, .26);
}
#endif
