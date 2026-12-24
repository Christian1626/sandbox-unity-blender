// Furrow dug by the moon beam: two maps of the floor around the caster, in world metres. See Sillon.shader and Rayon.cs. Needs FxCommun.hlsl.
#ifndef ORC_SILLON
#define ORC_SILLON
TEXTURE2D(_SillonHaut); TEXTURE2D(_SillonChamp); float4 _SillonV, _SillonT;            // height; minus the distance to the edge, last time the beam was there. corner x, z, one over the side, how open. now
#define SILLON_FOND -.62
#define SILLON_HAUT .16
#define SILLON_TEXEL (40. / 2048.)
float2 SillonUV(float2 p) { return (p - _SillonV.xy) * _SillonV.z; }
float SillonY(float2 p, float l) { return SAMPLE_TEXTURE2D_LOD(_SillonHaut, sampler_LinearClamp, SillonUV(p), l).r * _SillonV.w; }
float2 SillonS(float2 p) { float2 c = SAMPLE_TEXTURE2D_LOD(_SillonChamp, sampler_LinearClamp, SillonUV(p), 0.).rg; return float2(-c.x, c.y); }
#endif
