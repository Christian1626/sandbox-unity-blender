#ifndef ORC_FX_COMMUN
#define ORC_FX_COMMUN
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Palette.hlsl"
// Every shader works in Blender coordinates (Z up, orc looking along -Y). Unity = (-x, z, -y).
TEXTURE3D(_Bruit); SAMPLER(sampler_Bruit);
CBUFFER_START(UnityPerMaterial)
    float _T, _Graine, _Longueur, _Vie, _Force, _Opacite, _Trou, _Trait, _T0, _Rayon, _Chaleur, _Teinte, _Tete, _Lueur, _Fondu, _Avance;
    float _Gravite, _Frein, _Etirement, _Grossit, _SolY, _Turbulence, _Panneau, _Suivre, _Boucle;
    float _Brulure, _Flash, _Coeur, _OpFum, _LueurFum;
    float4 _Imp, _FumC, _FumS, _C1, _C2, _Etire;
    float _Chaude, _Coupe, _Froid, _Rage, _Vise;
CBUFFER_END
float _OrcT, _SortT;                                                                // size of the orc, 1 at 2.18 m; the same, held from the start of a spell to its end
float3 EnBlender(float3 p) { return float3(-p.x, -p.z, p.y); }
float3 EnUnity(float3 p) { return float3(-p.x, p.z, -p.y); }

// ---- Blender node equivalents. _Bruit holds four independent Perlin fields, 16 cells per tile, 8 texels per cell. Mip levels average what a pixel cannot show.
#define LIRE(p, l) SAMPLE_TEXTURE3D_LOD(_Bruit, sampler_Bruit, (p) / 16., l)
/// Mip level of the noise for p, found once for all octaves. From FIN on, a cell is smaller than a pixel and averages to nothing: not worth reading.
#define FIN 3.7
float Niveau(float3 p)
{
#if defined(SHADER_STAGE_FRAGMENT)
    float3 x = ddx(p), y = ddy(p); return .5 * log2(max(dot(x, x), dot(y, y)) * 64. + 1e-9);
#else
    return 0.;
#endif
}
float BruitN(float3 p, int det, float rug, float l)
{
    float s = 0., a = 1., m = 0.;
    [unroll(8)] for (int i = 0; i <= det; i++) { if (l < FIN) s += a * LIRE(p, l).x; m += a; a *= rug; p *= 2.; l += 1.; }
    return .5 * s / m + .5;
}
float Bruit(float3 p, float ech, int det, float rug) { p *= ech; return BruitN(p, det, rug, Niveau(p)); }
float3 BruitCoul(float3 p, float ech, int det, float rug)
{
    float3 s = 0.; float a = 1., m = 0.; p *= ech; float l = Niveau(p);
    [unroll(8)] for (int i = 0; i <= det; i++) { if (l < FIN) s += a * LIRE(p, l).xyz; m += a; a *= rug; p *= 2.; l += 1.; }
    return .5 * s / m + .5;
}
float Lin(float x, float a, float b) { return saturate((x - a) / (b - a)); }
float Lis(float x, float a, float b) { x = Lin(x, a, b); return x * x * (3. - 2. * x); }
float Gauss(float x, float l) { x /= l; return exp(-x * x); }
float Facing(float3 n, float3 v, float melange) { return 1. - pow(max(abs(dot(n, v)), 1e-5), melange < .5 ? 2. * melange : .5 / (1. - melange)); }

// ---- GN_FX_Balistique: position is a function of time, so nothing is simulated
struct Grain { float3 pos; float age; float vis; };
Grain Balistique(float3 p0, float3 forme, float4 vit, float4 vie, float3 axe, out float3 normale, float3 nForme)
{
    Grain g; float im = _T - vit.w; if (_Boucle > .5) im = fmod(im + vie.x * 3000., vie.x * 30.);
    float t = max(im, 0.) / 30.; g.age = t / vie.x; float ex = exp(-t * _Frein), f = (1. - ex) / _Frein;
    float3 p = p0 + vit.xyz * f; p.z -= .5 * _Gravite * t * t; float3 v = vit.xyz * ex; v.z -= _Gravite * t;
    if (_Turbulence > 0.) p += (BruitCoul(p + vit.xyz * .13, 1.3, 2, .5) - .5) * t * _Turbulence * 6.;
    p.z = max(p.z, _SolY); g.vis = step(-.01, im) * step(g.age, .9999);
    float ta = vie.y * lerp(pow(max(1. - g.age, 0.), .6), pow(max(g.age, 1e-4), .4), _Grossit) * g.vis;
    if (_Panneau > .5)
    {
        float3x3 m = (float3x3)UNITY_MATRIX_M; float3 dr = EnBlender(mul(UNITY_MATRIX_V[0].xyz, m)), ht = EnBlender(mul(UNITY_MATRIX_V[1].xyz, m));   // camera right and up, in the frame of the effect
        float an = vie.z + axe.z * t; if (_Suivre > .5) an = vie.z + atan2(dot(axe, dr), -dot(axe, ht));
        float2 q = float2(forme.x * cos(an) - forme.y * sin(an), forme.x * sin(an) + forme.y * cos(an)) * ta;
        g.pos = p + dr * q.x + ht * q.y; normale = float3(0, 0, 1); return g;
    }
    if (_Trait > .5) ta *= saturate((distance(_WorldSpaceCameraPos, TransformObjectToWorld(EnUnity(p))) / _OrcT - 4.) / 5.);   // a spark next to the camera was a big white lozenge
    float3 z = normalize(v + axe * t * 6. + float3(0, 0, 1e-5)), x = normalize(cross(abs(z.z) < .99 ? float3(0, 0, 1) : float3(1, 0, 0), z)), y = cross(z, x);
    float3 e = forme * float3(ta, ta, ta * (1. + length(v) * _Etirement)); g.pos = p + x * e.x + y * e.y + z * e.z;
    normale = x * nForme.x + y * nForme.y + z * nForme.z; return g;
}
#endif
