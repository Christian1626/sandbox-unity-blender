#include "Acte1_Eclat.hlsl"
// Its aura, for the mist, with no step: a glow that shows only beside the stone, and a thin veil that winds up round it and turns, found where the ray goes in and out of a wavy cylinder. It climbs like a breath, never twice the same. Comes back: light, and how much it hides.
float4 AuraEclat(float3 o, float3 v, float fin)
{
    float2 c = o.xz - _EclatAxe.xy; float a = max(dot(v.xz, v.xz), 1e-4), b = dot(c, v.xz), cc = dot(c, c), q = b * b - a * (cc - 100.), t = _Time.y; [branch] if (q <= 0. || cc > 7056.) return 0.;      // the camera draws nothing beyond 90 m and the rock melts into the mist before: its glow goes out with it, from 60 to 84 m
    float tm = -b / a; float3 m = o + v * tm; float loin = max(length(m.xz - _EclatAxe.xy) - 3.1 + max(m.y - 5.5, 0.) * .8, 0.), souffle = .80 + .26 * sin(m.y * .5 - t * .7) + .14 * sin(t * .31 + 1.);
    float e = .62 * exp(-loin * .66) * (1. - Lis(loin, 4., 6.6)) * Lis(m.y, -1.5, 1.5) * (1. - Lis(m.y, 6., 11.)) * souffle * Lis(fin - tm, -1.5, 2.) * Lis(tm, -1.5, 3.) * (.75 + .9 * LIRE(float3(m.x, m.y - t * .35, m.z) * .5, 0).x);
    [unroll] for (int k = 0; k < 2; k++)
    {
        float R = 5.5, w = 0., ti = 0.; float3 p = 0.; [unroll] for (int i = 0; i < 3; i++) { w = b * b - a * (cc - R * R); ti = (-b + (k ? 1. : -1.) * sqrt(max(w, 0.))) / a; p = o + v * ti; if (i < 2) R = 5.5 + 1.5 * LIRE(float3(p.x, p.y * .5 - t * .25, p.z) * .42, 0).x + .10 * p.y; }
        float2 x = p.xz - _EclatAxe.xy; float4 n = LIRE(float3(p.x * 1.0, p.y * .5 - t * .5, p.z * 1.0), 0), f = LIRE(float3(p.x, p.y * .10 - t * .10, p.z) * 3.4, 0); float d = frac(p.y / 4.6 - atan2(x.y, x.x) * .159155 - t * .030 + n.x * .10) * 4.6;      // metres above the lower edge of the veil
        float voile = Lis(d, .0, .22) * (.30 * exp(-d * .55) + .95 * exp(-d * 2.4)) * saturate(.66 + n.y * 1.5) * (.70 + f.z * 1.2) * Lis(p.y, .1, 1.3) * (1. - Lis(p.y, 5.5, 10.));
        e += voile * (k ? 1. : .26) * step(0., ti) * Lis(w, 0., 13.) * saturate((fin - ti) * 1.2) / (.55 + .45 * sqrt(max(w, 0.)) / R) * souffle * 1.9;
    }
    e = 1. - exp(-e * _EclatLune.w * (1. - Lis(sqrt(cc), 60., 84.))); return float4(lerp(float3(.42, .55, .82), float3(.84, .91, 1.), e) * e * .80, e * .30);
}
