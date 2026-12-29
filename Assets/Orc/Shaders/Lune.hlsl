// Moonlight on solid things: shared by the floor, the rocks, the orc and the husks. Needs Lighting.hlsl first.
#ifndef ORC_LUNE
#define ORC_LUNE
#ifdef ORC_FX_COMMUN                                                              // the hair has its own light and no noise
#include "Tornade.hlsl"
#include "Salve.hlsl"
#include "Phare.hlsl"
#endif
#include "Rayon.hlsl"
/// Light left on the ground by the clouds: see Trouee in Ciel.hlsl.
float Clair(float trouee) { return lerp(.50, 1.50, trouee); }
/// Moon behind a body: its outline catches the light and stands out of the mist. ombre: what the scene lets through.
float3 Lisere(float3 n, float3 v, float ombre)
{
    float3 L = _MainLightPosition.xyz; return float3(.50, .70, 1.) * pow(1. - saturate(dot(n, v)), 3.) * saturate(dot(n, L) * .7 + .3) * Lis(-dot(v, L), -.55, .75) * lerp(.25, 1., ombre) * 1.1;
}
/// UniversalFragmentPBR without what this game never uses, so that the clouds can dim the moon alone. spec: the floor, with its own specular colour.
float3 Eclairage(InputData inputData, SurfaceData s, bool spec, float lune, out float ombre)
{
    BRDFData b = InitializeBRDFData(s, spec, false); float3 n = inputData.normalWS, v = inputData.viewDirectionWS, ws = inputData.positionWS;
    Light m = GetMainLight(inputData.shadowCoord, ws, 1.); ombre = m.shadowAttenuation; m.color *= lune;
    float3 c = (inputData.bakedGI + LueurRayon(ws, n)) * b.diffuse * s.occlusion + s.emission + LightingPhysicallyBased(b, m, n, v, true, false);
#ifdef ORC_TORNADE
    c += b.diffuse * s.occlusion * (LueurTornade(ws, n) + LueurSalve(ws, n)); [branch] if (_PhareOu.w > 0.) c += LightingPhysicallyBased(b, LumierePhare(ws), n, v, false, false);
#endif
#if defined(_ADDITIONAL_LIGHTS)
    uint nb = GetAdditionalLightsCount();
    #if USE_CLUSTER_LIGHT_LOOP
    [loop] for (uint j = 0; j < min(URP_FP_DIRECTIONAL_LIGHTS_COUNT, MAX_VISIBLE_LIGHTS); j++) c += LightingPhysicallyBased(b, GetAdditionalLight(j, ws, 1.), n, v, !spec, false);   // the studio lamps are there for the orc: wet stone must not mirror them
    #endif
    LIGHT_LOOP_BEGIN(nb)
        // Each husk carries a light: in a crowd this list names many that are out of reach or behind the surface. Unity works them out in full to add zero: a tenth of the picture time with a hundred husks
        float4 lp = _AdditionalLightsPosition[lightIndex]; float3 vers = lp.xyz - ws * lp.w; [branch] if (dot(vers, vers) * _AdditionalLightsAttenuation[lightIndex].x >= 1. || dot(vers, n) <= 0.) continue;
        c += LightingPhysicallyBased(b, GetAdditionalLight(lightIndex, ws, 1.), n, v, true, false);
    LIGHT_LOOP_END
#endif
    return c;
}
#endif
