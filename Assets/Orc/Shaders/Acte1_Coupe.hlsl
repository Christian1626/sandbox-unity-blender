// The roots that close the way out of the lake, and their seal: already cut by the plane of the blade in blender/acte1_bois/scripts/barrage.py, whole to the eye until _CoupeT, the seconds since the blow, leaves 0. See Racines.cs.
// uv3, uv4: pivot of the piece (x, z) and (y, kind). Kind above 0: it falls; below: it lies down around its foot; its size is a number of its own, from .1 to 1.
#ifndef ACTE1_COUPE
#define ACTE1_COUPE
float _CoupeT, _CoupeBas;                                                                                           // _CoupeBas: how much lower than in the wall the blade passes, for what is not the wall
static const float3 COUPE_N = float3(-.292372, .956305, 0.); 
#define COUPE_K (1.864794 - .956305 * _CoupeBas)                                                                    // same numbers as there
float3 Tourne(float3 p, float3 k, float a) { float s, c; sincos(a, s, c); return p * c + cross(k, p) * s + k * dot(k, p) * (1. - c); }
void Choir(inout float3 p, inout float3 n, float2 u3, float2 u4)
{
    [branch] if (_CoupeT <= 0.) return; float h = abs(u4.y), a; float3 o = float3(u3.x, u4.x, u3.y), k;
    if (u4.y > 0.) { float t = max(_CoupeT - .10 - .22 * h, 0.), y = min(3.4 * t * t, max(o.y - .25, 0.)); k = normalize(float3(h - .5, .4 * sin(h * 40.), cos(h * 23.))); a = (frac(h * 7.7) - .3) * 1.7 * t; p = Tourne(p - o, k, a) + o; p.y -= y; p.z += t * (.35 + .9 * frac(h * 3.1)); }
    else { float t = max(_CoupeT - .08 - .18 * h, 0.), f = Lis(t, 0., 1.5); k = normalize(float3(1., 0., (o.x > 0. ? -.8 : .8) * frac(h * 5.3))); a = (.45 + .85 * h) * f * f; p = Tourne(p - o, k, a) + o; p.y -= .30 * t * t; }
    n = Tourne(n, k, a);
}
/// How far the silver fire still is: it starts from the cut and eats both ways. p: place in the whole wall. Below 0: gone.
float Reste(float3 p) { float t = max(_CoupeT - .42, 0.); return .35 * abs(dot(p, COUPE_N) - COUPE_K) + 1.25 * Lin(Bruit(p * float3(1., .45, 1.), 1.7, 4, .62), .22, .78) - .95 * t - .75 * t * t; }
#endif
