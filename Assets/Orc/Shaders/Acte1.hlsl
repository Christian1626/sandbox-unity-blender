// Ground of act 1, painted once at launch by Acte1.cs and read by the floor, the grass and the mist. Outside the map, and in the old arena, everything is zero.
#ifndef ACTE1_HLSL
#define ACTE1_HLSL
TEXTURE2D(_ActeCarte); SAMPLER(sampler_ActeCarte);      // R black water of the lake, G ash, B bare earth and bone dust, A paved way
TEXTURE2D(_ActeBord);                                    // R distance to the edge of the walkable ground: .5 on the edge, 1 sixteen metres inside, 0 sixteen metres outside
float4 _ActeCarteV;                                      // corner of the map in the world (x, z), one over its side, 1 when act 1 is on
float4 _ActeChateau;                                     // way to the castle seen from the camera (x, z), its angular size (tangent of its half height), how much the sky still draws it (0: the real one is there)
float4 ActeSol(float2 p) { float2 u = (p - _ActeCarteV.xy) * _ActeCarteV.z; return _ActeCarteV.w * SAMPLE_TEXTURE2D_LOD(_ActeCarte, sampler_ActeCarte, u, 0) * step(0., min(u.x, u.y)) * step(max(u.x, u.y), 1.); }
/// Metres inside the walkable ground, negative outside, within 16.
float ActeBord(float2 p) { float2 u = (p - _ActeCarteV.xy) * _ActeCarteV.z; return _ActeCarteV.w > .5 ? (SAMPLE_TEXTURE2D_LOD(_ActeBord, sampler_ActeCarte, saturate(u), 0).r * 2. - 1.) * 16. : 16.; }
#endif
