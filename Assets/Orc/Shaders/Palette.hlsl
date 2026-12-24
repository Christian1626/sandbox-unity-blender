// The single place that sets the colour of every effect (NG_FX_Palette in Blender). Linear values.
#ifndef ORC_PALETTE
#define ORC_PALETTE
static const float3 PAL[5] = {
    float3(0.010330, 0.002125, 0.003677) /* #1A070C */,
    float3(0.434154, 0.005182, 0.023153) /* #B0102A */,
    float3(1.000000, 0.068478, 0.006995) /* #FF4A14 */,
    float3(1.000000, 0.462077, 0.027321) /* #FFB52E */,
    float3(1.000000, 0.921582, 0.715694) /* #FFF6DC */
};
float3 Pal(float x) { x = saturate(x) * 4.; int i = min((int)x, 3); return lerp(PAL[i], PAL[i + 1], x - i); }
/// The husks and their magic: the same ramp in cold light.
static const float3 PALF[5] = { float3(.002, .008, .012), float3(.004, .095, .150), float3(.035, .560, .500), float3(.300, 1., .820), float3(.860, 1., .940) };
float3 PalFroid(float x) { x = saturate(x) * 4.; int i = min((int)x, 3); return lerp(PALF[i], PALF[i + 1], x - i); }
/// The beads of the orc: gold, never orange, that one is for the sword.
static const float3 PALO[5] = { float3(.012, .005, .001), float3(.200, .078, .008), float3(.900, .385, .045), float3(1., .600, .160), float3(1., .880, .600) };
float3 PalOr(float x) { x = saturate(x) * 4.; int i = min((int)x, 3); return lerp(PALO[i], PALO[i + 1], x - i); }
#define FROID float3(0.099899, 0.745404, 1.000000) // #59E0FF
#define FUM_C float3(0.144128, 0.127438, 0.138432) // #6A6468
#define FUM_S float3(0.002732, 0.002428, 0.003347) // #09080B
#define POU_C float3(0.201556, 0.212231, 0.246201) // #7C7F88
#define POU_S float3(0.024158, 0.027321, 0.036889) // #2B2E36
#define BRU_C float3(0.068478, 0.102242, 0.168269) // #4A5A72
#define BRU_S float3(0.010330, 0.015996, 0.027321) // #1A222E
#define DAL_1 float3(0.023153, 0.025187, 0.031896) // #2A2C32
#define DAL_2 float3(0.122139, 0.130136, 0.149960) // #62656C
#define PIE_1 float3(0.023153, 0.023153, 0.029557) // #2A2A30
#define PIE_2 float3(0.102242, 0.107023, 0.127438) // #5A5C64
#define ROC_1 float3(0.015996, 0.019382, 0.025187) // #22262C
#define ROC_2 float3(0.093059, 0.104616, 0.122139) // #565B62
#define PAI_1 float3(0.194618, 0.090842, 0.015996) // #7A5522
#define PAI_2 float3(0.745404, 0.502886, 0.168269) // #E0BC72
#define BOI_1 float3(0.042311, 0.018500, 0.008023) // #3A2516
#define BOI_2 float3(0.194618, 0.093059, 0.036889) // #7A5636
#define COU_1 float3(0.048172, 0.020289, 0.006049) // #3E2712
#define COU_2 float3(0.254152, 0.122139, 0.031896) // #8A6232
#endif
