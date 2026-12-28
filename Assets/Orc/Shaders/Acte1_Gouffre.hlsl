// The void under the bridge of act 1: a sea of clouds far below, that the sky draws wherever nothing else is, and that swallows the stone that goes down into it. The moon silvers its crests, its hollows are black. Far away it is the haze of the horizon: no line shows where it ends.
#ifndef ACTE1_GOUFFRE
#define ACTE1_GOUFFRE
#define NAPPE -28.                                          // height of the highest crests
#define CREUX 16.                                           // from there to the bottom of the hollows
/// Height of the clouds under q, 0 to 1: heaps with round heads and folds between them, on a slow swell. l: level of detail.
float Houle(float2 q, float l) { float t = _Time.y; float4 a = LIRE(float3(q * .021 + t * float2(.0045, -.003), t * .006), l - 1.), b = LIRE(float3(q * .052 + a.xy * .35 - t * float2(.004, .007), 3. + t * .013), l); return saturate(.85 * saturate(a.x + .45) + .95 * abs(b.x) - .06 + .34 * LIRE(float3(q * .15 + b.xy * .5, 6. + t * .02), l + 1.).y); }
/// What the ray v from the eye o, that goes down, finds there: soft heaps, seen through down to the dark at the bottom.
float3 Nappe(float3 o, float3 v)
{
    float bas = max(-v.y, 1e-3), t = (o.y - NAPPE) / bas; float3 fond = Horizon(v); float parti = exp(-bas * 22.); [branch] if (parti > .99) return fond; float niv = log2(max(t * .025, 1.)), reste = 1., haut = 0.; float2 m = 0.;
    [loop] for (int k = 0; k < 8; k++) { float y = 1. - k / 7.; float2 p = o.xz + v.xz * (t + CREUX * k / 7. / bas); float d = saturate((Houle(p, niv) - y) * 2.2) * reste; haut += d * y; m += d * p; reste -= d; }
    float2 l = normalize(_MainLightPosition.xz); m += reste * (o.xz + v.xz * (t + CREUX / bas)); float lit = saturate((Houle(m, niv) - Houle(m + l * 7., niv)) * 1.6 + .32);
    return lerp(fond * lerp(.02, .09, haut) + BRUME_NUIT * .2 * lit * haut * haut, fond, parti);
}
/// The horizon of the sky: the same, but where the road comes to the bridge the clouds below it are there.
float3 Dessous(float3 d) { [branch] if (d.y < 0. && _ActeCarteV.w * (_ActeAir.a + _ActeAir.g) > .01) return Nappe(_WorldSpaceCameraPos, d); return Horizon(d); }
/// Stone goes down into the clouds: they stand around it as high as they are there, and it is already dim above them.
float3 Sombrer(float3 c, float3 ws) { [branch] if (ws.y > -1.) return c; float k = Lis(ws.y - NAPPE + CREUX * (1. - Houle(ws.xz, 0.)), 7., -2.); float3 v = normalize(ws - _WorldSpaceCameraPos); return lerp(lerp(c, Horizon(v) * .06, .94 * Lis(ws.y, -2., -20.)), Nappe(_WorldSpaceCameraPos, v), k); }
/// Partir of Ciel.hlsl, for what stands lower than the deck: what is behind it is not the horizon.
float3 PartirBas(float3 c, float3 ws) { float3 d = ws - _WorldSpaceCameraPos; float parti = Lis(length(d.xz), 58., 84.); [branch] if (parti > 0.) c = lerp(c, Dessous(normalize(d)), parti); return c; }
#endif
