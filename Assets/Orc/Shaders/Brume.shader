// Volumetric mist. Pass 0 marches the view ray at half size: banks several metres high around the arena and knee-high wisps on the fighting ground,
// lit by the moon (with the shadows of the scene in it), by the wisps and by the ground slam. Pass 1 lays it over the picture without spilling over edges, pass 2, run before it, erases the pattern of the steps.
Shader "Orc/Brume"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
    HLSLINCLUDE
    #pragma target 4.5
    #include "Ciel.hlsl"
    #include "Tornade.hlsl"
    #include "Rayon.hlsl"
    #include "Sillon.hlsl"
    #include "Acte1_Aura.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
    #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
    // ---- light of the eyes of the husks, .03 + 5 d2 below each one. A hundred of them, at each of the 22 steps of each pixel, took a fifth of the picture time. Cut in two parts whose sum is the exact light:
    // near an eye, sharp: worked out at each step, but only for the eyes this ray passes by; further away, smooth: worked out once per frame in a small table of the space around the orc (pass 3), then read
    #define NB 100
    #define PORTEE2 2.25                                                              // where the two parts meet: 1.5 m, squared
    #define TL 128.                                                                   // table: TL x TL places, TE storeys laid side by side from the floor up to PLAFOND
    #define TE 16.
    #define PLAFOND 9.                                                                // no mist above
    float4 _HordeLueur[NB], _HordeVue; int _HordeN;                                   // eyes (place, strength; below zero: provoked, red); corner of the table (x, z), one over its side
    float Vive(float d2) { return 1. / (.03 + d2 * 5.); }
    float Douce(float d2) { return d2 < PORTEE2 ? (2. - d2 / PORTEE2) / (.03 + PORTEE2 * 5.) : Vive(d2); }      // goes on from Vive without a step nor a kink, and stays flat under the eye
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off  ZTest Always  Cull Off
        Pass
        {
            Name "Marche"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            #pragma multi_compile_fragment _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #define PAS 22                                                           // enough: Lissage averages sixteen offsets of these steps
            #define NF 6
            float4 _BrumeFeu, _BrumeSouffle, _BrumeTraine, _OrcVue, _Follets[NF], _FolletCoul;     // slam light (place, strength); sparks of the dragged blade (same); slam blast (x, z, radius, strength); chest of the orc; wisps (place, strength)
            float4 _Horde[NB], _HordeCases[961], _HordeCoin; float _HordeTaille[NB];                          // husks: place (x, z) and how far their wake reaches (x, z); grid of 31 x 31 cells: see Ecorce.Brumer
            TEXTURE2D(_HordeLoin);
            float _BrumeForce; float4 _Tornade;                                       // tornado of the orc: x, z, reach (0: none), angle turned
            static const float TRAME[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
            float2 Large(float3 p) { return _OrcVue.w > .5 ? p.xz - _OrcVue.xz : p.xz; }   // the clearing in the mist follows the orc
            float4 _Sillage[5];   // x, z, speed at quarter-second intervals, newest first

            // Find the closest part of the path, then roll the displaced mist up along its edges.
            float Sillage(float3 p, float4 a, float4 b, inout float d)
            {
                float dist2 = 49., age = 1., force = 0.;
                [unroll] for (int k = 0; k < 4; k++)
                {
                    float3 u = _Sillage[k].xyz, v = _Sillage[k + 1].xyz;
                    float2 dir = v.xy - u.xy, x = p.xz - u.xy;
                    float l2 = dot(dir, dir), q = saturate(dot(x, dir) / max(l2, 1e-5));
                    x = (x - q * dir) / _OrcT;
                    if (l2 > 1e-5 && dot(x, x) < dist2)
                    {
                        dist2 = dot(x, x); age = (k + q) * .25; force = lerp(u.z, v.z, q);
                    }
                }
                p.y /= _OrcT; float s = force * (1. - Lis(age, .28, 1.)) * (1. - Lis(p.y, .8, 1.65));
                float curl = sin(8. * p.y + age * 7. + b.x * 4. + _Time.y * 1.9);
                float cote = sqrt(dist2) - (.34 + age * .70 + b.z * .27 + a.z * .24) + .12 * curl;
                d *= 1. - .94 * s * (1. - Lis(cote, -.22, .02));
                float remous = s * Gauss(cote, .25 + .16 * age) * (.25 + .75 * Lis(.98 - p.y + b.y * .90 + curl * .26, 0., .85)) * (1. - Lis(p.y, .56, 1.28));
                d += remous * 1.15;
                return remous;
            }

            /// Smooth part of the light of the eyes: x cold, y red. Beyond the table it fades like that of one far group.
            float2 Lointaine(float3 p)
            {
                float2 q = (p.xz - _HordeVue.xy) * _HordeVue.z, m = abs(q * 2. - 1.); float hors = max(max(m.x, m.y), 1.), y = clamp(p.y / PLAFOND, 0., .9999) * (TE - 1.), k = floor(y); q = clamp(q, .5 / TL, 1. - .5 / TL);
                return lerp(SAMPLE_TEXTURE2D_LOD(_HordeLoin, sampler_LinearClamp, float2((q.x + k) / TE, q.y), 0).xy, SAMPLE_TEXTURE2D_LOD(_HordeLoin, sampler_LinearClamp, float2((q.x + k + 1.) / TE, q.y), 0).xy, y - k) / (hors * hors);
            }
            /// Mist per metre at a point.
            float Densite(float3 p, out float remous)
            {
                float r = length(Large(p)), t = _Time.y, vent = 0., oeil = 0.; float3 z = p; [branch] if (_Tornade.z > 0.) { float2 x = p.xz - _Tornade.xy; oeil = length(x); vent = exp(-2. * oeil * oeil / (_Tornade.z * _Tornade.z)); float s, c; sincos(_Tornade.w * vent, s, c); z.xz = _Tornade.xy + float2(x.x * c + x.y * s, x.y * c - x.x * s); }      // the mist is wound around him: its noise is read where it came from
                float4 a = LIRE(z * float3(.15, .22, .15) + float3(t * .030, t * .012, -t * .021), 0), b = 0.; float3 zb = z * float3(.52, .75, .52) + a.xyz * 1.1 + float3(-t * .05, -t * .06, t * .03);
                bool jeu = _OrcVue.w > .5;
                float lac = _ActeAir.r, voie = _ActeAir.a, terre = saturate(_ActeAir.b * 1.5), axe = 0., seuil = 0.; [branch] if (voie > .01) { b = LIRE(zb, 0); float2 g = float2(p.x * _ActeAxe.y - p.z * _ActeAxe.x, dot(p.xz, _ActeAxe.xy)) - _ActeAxe.zw; axe = voie * (1. - Lis(abs(g.x) + b.x * 5., 5., 17.)); seuil = voie * Lis(g.y + a.x * 6., -30., -9.); }      // act 1: a sheet a hand deep over the lake, a clear lane down the avenue, almost nothing at the foot of the gate
                float loin = Lis(r + a.y * 7., 6. + 9. * lac + 5. * axe + 4. * terre, 16. + 24. * lac + 14. * axe + 12. * terre), orc = distance(p.xz, _OrcVue.xz);
                float centre = jeu ? 1.14 * (1. + .66 * a.w) : .55 * (1. + 1.3 * a.w);
                centre *= 1. - .66 * lac; float h = lerp(centre, 3.9 * (1. + 1.3 * a.w) * (1. - .66 * lac - .48 * axe - .20 * _ActeAir.g - .50 * terre), loin), f = 1. - p.y / max(h, .15) + a.x * 1.1, brume = .017 * (1. - .62 * lac - .45 * seuil) * saturate(1. - p.y / PLAFOND);      // brume: a thin haze that shows the moonbeams
                remous = 0.; [branch] if (f <= -.70 && p.y > 2.6 && vent <= .01) return brume;      // above the banks: the second noise, 1 at most, cannot bring f back over .05, and everything that follows stays below 2.6 m. Same picture
                [branch] if (voie <= .01) b = LIRE(zb, 0); f += b.x * .75;
                float d = Lis(f, .05, 1.25) * lerp(jeu ? .44 : .20, .46, loin) * (1. - .86 * lac - .70 * axe - .62 * _ActeAir.g - .64 * terre) * (1. - .80 * seuil);
                if (jeu)
                {
                    d = max(d, (1. - loin) * .22 * (1. - .72 * lac - .7 * seuil - .45 * terre - .35 * _ActeAir.g) * (1. - Lis(p.y, .08, .76)));
                    d *= lerp(.52, 1., Lis(orc / _OrcT, .15, 1.85));
                    [branch] if (p.y < 1.65 * _OrcT && orc < 7. && _Sillage[0].z + _Sillage[1].z + _Sillage[2].z + _Sillage[3].z + _Sillage[4].z > 0.)
                        remous = Sillage(p, a, b, d);
                }
                else d *= lerp(.30, 1., Lis(orc, .3, 1.5));
                [branch] if (voie + _ActeAir.g > .01) { float2 w = float2(_ActeAxe.y, -_ActeAxe.x); w *= sign(dot(p.xz, w) - _ActeAxe.z); float vide = 1. - .96 * ActeVide(ActeSol(p.xz + w * 2.5 + a.xy * 2.)); d *= vide; brume *= vide; }      // no carpet over the void, and no haze that would whiten it: its mist is far below. It stops before the edge, so that the edge is sharp
                [branch] if (vent > .01) { d *= lerp(1., saturate(.25 + 1.5 * (b.x + a.y + .35)), min(vent * 1.6, 1.) * .85); d += .30 * Gauss(oeil - _Tornade.z * .36, _Tornade.z * .16) * (1. - Lis(p.y / _SortT + b.y * .6, .3, 1.5)) * saturate(.5 + b.x * 1.4); }
                float roulis = 0.; int2 ca = floor((p.xz - _HordeCoin.xy) * _HordeCoin.z); if (p.y < 2.5 && all(ca >= 0) && all(ca < 31)) { float4 qui = _HordeCases[ca.y * 31 + ca.x]; [loop] for (int m = 0; m < 4; m++) for (uint u = (uint)qui[m]; u; u >>= 7)                                  // a husk hollows the mist, rolls it up at its edges and drags a wake
                {
                    int k = (u & 127) - 1; float ta = 1. / _HordeTaille[k], y = p.y * ta; float2 x = (p.xz - _Horde[k].xy) * ta, w = _Horde[k].zw * ta;
                    float q = saturate(dot(x, w) / max(dot(w, w), 1e-4)); float cote = length(x - q * w) - (.34 + .34 * q + b.x * .30 + .10 * sin(6. * y + b.z * 4. + _Time.y * 2.1)), s = (1. - .75 * q) * (1. - Lis(y, 1.5, 2.5));
                    float roule = s * Gauss(cote - .12, .24) * (1. - Lis(y, .7, 1.8)) * saturate(d * 4.); roule = min(roule, 1.6 - roulis); roulis += roule; d = d * (1. - .82 * s * (1. - Lis(cote, -.25, .10))) + roule * .42; remous += roule * .55;      // a pack of them piles up no more mist than two
                } }
                float e = distance(p.xz, _BrumeSouffle.xy), s = _BrumeSouffle.w; d *= 1. - s * (1. - Lis(e, _BrumeSouffle.z - 3. * _OrcT, _BrumeSouffle.z)); d *= 1. + 3.5 * s * Gauss(e - _BrumeSouffle.z, 1.3 * _OrcT);   // the blast sweeps the ground and piles the mist up in a ring
                [branch] if (_SillonT.y > .001 && p.y < 2.6)                              // the moon beam cuts a trench wherever it has swept and rolls the mist up on both sides
                {
                    float x = SillonS(p.xz).x + a.z * .9 + b.y * .45, bas = _SillonT.y * (1. - Lis(p.y + a.x * .8, 1.2, 2.6)), bourre = bas * Gauss(x - 1., .55) * Lis(b.z * .7 + a.w * .8, -.12, .45) * (1. - Lis(p.y + b.x * .7, .35, 1.25)); d = d * (1. - .93 * bas * (1. - Lis(x, .1, .9))) + bourre * .55; remous += bourre * .40;
                }
                return d + brume;
            }
            float4 frag(Varyings i) : SV_Target
            {
                if (_BrumeForce < .01) return 0.;
                float2 uv = i.texcoord; float z = SampleSceneDepth(uv); bool ciel = z == UNITY_RAW_FAR_CLIP_VALUE; float3 o = _WorldSpaceCameraPos, v = ComputeWorldSpacePosition(uv, z, UNITY_MATRIX_I_VP) - o; float fin = length(v); v /= fin; if (ciel) fin = 55.; float bout = ciel ? 1e4 : fin;
                float sol = v.y < -1e-4 ? -o.y / v.y : 1e5; bool auSol = sol < (ciel && _ActeCarteV.w > .5 ? 1e4 : fin + .08); if (_ActeCarteV.w > .5) fin = min(fin, 55.); fin = min(fin, sol);      // act 1 is seen from further: past the far plane the sky takes over from the floor, and the line must not show
                [branch] if (auSol && _ActeAir.a + _ActeAir.g > .01) { float2 q = o.xz + v.xz * sol; auSol = ActeVide(ActeSol(q)) < .5 && (!ciel || dot(q, _ActeAxe.xy) < _ActeAxe.w); }      // seen through the void, what lies below keeps its own mist: see Acte1_Gouffre.hlsl
                float t0 = 0.; if (o.y > PLAFOND) t0 = v.y < 0. ? (PLAFOND - o.y) / v.y : 1e5; else if (v.y > 1e-4) fin = min(fin, (PLAFOND - o.y) / v.y);
                float3 hz = Horizon(v), L = _MainLightPosition.xyz, c = 0.; float T = 1., g = dot(v, L), ph = .35 + 1.6 * pow(saturate(g * .5 + .5), 6.);
                if (fin > t0)
                {
                    uint2 q4 = (uint2)i.positionCS.xy & 3; float j = (TRAME[q4.y * 4 + q4.x] + .5) / 16., av = t0;   // sixteen offsets, all found in any 4 x 4 square: see Lissage
                    uint pres[4]; { for (int m = 0; m < 4; m++) { uint u = 0; for (int h = m * 32; h < min(_HordeN, m * 32 + 32); h++) { float3 w = _HordeLueur[h].xyz - o; w -= v * clamp(dot(w, v), t0, fin); if (dot(w, w) < PORTEE2) u |= 1u << (uint)(h & 31); } pres[m] = u; } }      // the eyes this ray passes by, one bit each
                    [loop] for (int k = 0; k < PAS; k++)
                    {
                        float x = (k + 1.) / PAS, ap = t0 + (fin - t0) * x * sqrt(x), ds = ap - av; float3 p = o + v * (av + ds * j); av = ap;
                        float remous, dessus; float d = Densite(p, remous) * Lis(distance(p, o), .6, 3.5); if (d < .002) continue;
                        float r = length(Large(p)), sh = exp(-Densite(p + L * .9, dessus) * 5.), tr = Trouee(p), portee = Lis(24. - distance(p, o), 0., 5.); [branch] if (portee > 0.) sh *= lerp(1., MainLightRealtimeShadow(TransformWorldToShadowCoord(p)), portee); sh *= lerp(.42, 1.22, tr);   // light eaten by the mist above, then by the scene
                        float3 e = hz * lerp(.30 + 1.25 * sh, 1., Lis(r, 20., 42.)) + float3(.066, .086, .122) * ph * sh * (.10 + 3.2 * tr) * (1. - Lis(r, 24., 42.));
                        e += (float3(.047, .064, .088) * _OrcVue.w * (1. - Lis(r, 5., 14.)) * (1. - Lis(p.y, .32, 1.25)) + float3(.20, .26, .34) * remous) * (.42 + .58 * sh);
                        for (int q = 0; q < NF; q++) { float3 w = _Follets[q].xyz - p; e += _FolletCoul.rgb * _Follets[q].w / (.10 + dot(w, w) * 1.6); }
                        float2 yeux = Lointaine(p); [loop] for (int m = 0; m < 4; m++) for (uint u = pres[m]; u; u &= u - 1) { float4 l = _HordeLueur[m * 32 + firstbitlow(u)]; float3 w = l.xyz - p; float d2 = dot(w, w); if (d2 < PORTEE2) yeux += (l.w < 0. ? float2(0., -l.w) : float2(l.w, 0.)) * (Vive(d2) - Douce(d2)); }
                        e += _FolletCoul.rgb * yeux.x + float3(1., .10, .03) * _FolletCoul.g * yeux.y;
                        [branch] if (_EclatLune.w > 0.) e += LueurEclat(p, 0.) * .45;                                  // act 1: the shard of the Moon lights the mist at its foot, the same from all sides
                        e += Pal(.50) * _BrumeFeu.w * exp(-distance(p, _BrumeFeu.xyz) * .30 / _OrcT); { float3 w = _BrumeTraine.xyz - p; e += Pal(.50) * _BrumeTraine.w / (.10 + dot(w, w) * 1.6 / (_OrcT * _OrcT)); } [branch] if (_TorPied.w > .01) { float2 w = p.xz / _SortT - _TorPied.xy; float f = _TorPied.w * _TorVent.z * (1. - _TorVent.w) * exp(-dot(w, w) * .012); e *= lerp(1., float3(1.75, .60, .20), f); } if (_RayonA.w > .001) { float3 w = VersRayon(p); e += float3(.50, .49, 1.) * _RayonA.w * .085 / (.12 + dot(w, w) * .9); } float a = 1. - exp(-d * ds); c += T * a * e;       // near the tornado the mist is warmed, not lit: fire added to blue turns purple
                        T *= 1. - a; if (T < .02) break;
                    }
                }
                if (auSol) { float3 p = o + v * sol; float n = Bruit(float3(p.xz * .17 + _Time.y * float2(.05, -.035), 0.), 1., 3, .55), a = Lis(length(Large(p)) + (n - .5) * 9., lerp(9., 44., max(_ActeAir.r, .5 * max(_ActeAir.a, _ActeAir.b))), lerp(15., 82., max(_ActeAir.r, .5 * max(_ActeAir.a, _ActeAir.b)))); c += T * a * hz; T *= 1. - a; }   // the floor ends under the mist
                [branch] if (_EclatLune.w > 0.) { float4 a = AuraEclat(o, v, bout); c = c * (1. - a.a) + a.rgb * lerp(1., T, .12); T *= 1. - a.a; }      // act 1: the aura of the shard of the Moon
                return float4(c, 1. - T);
            }
            ENDHLSL
        }
        Pass
        {
            Name "Pose"
            Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            float4 frag(Varyings i) : SV_Target
            {
                float2 px = _BlitTexture_TexelSize.xy, b = (floor(i.texcoord / px) + .5) * px; float z = LinearEyeDepth(SampleSceneDepth(i.texcoord), _ZBufferParams), m = 0.; float4 s = 0.;
                for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { float2 u = b + float2(x, y) * px, e = (i.texcoord - u) / px; float w = exp(-dot(e, e) * .7) / (.02 + abs(LinearEyeDepth(SampleSceneDepth(u), _ZBufferParams) - z) / z); s += w * SAMPLE_TEXTURE2D_X_LOD(_BlitTexture, sampler_PointClamp, u, 0); m += w; }
                return s / m;
            }
            ENDHLSL
        }
        Pass
        {
            Name "Lissage"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            // Mean of a 4 x 4 square, centred: the two edges of the five taps count for half. It holds each of the sixteen offsets once, so the pattern of the steps cancels out. Neighbours at another depth are left out.
            float4 frag(Varyings i) : SV_Target
            {
                float2 px = _BlitTexture_TexelSize.xy; float z = LinearEyeDepth(SampleSceneDepth(i.texcoord), _ZBufferParams), m = 0.; float4 s = 0.;
                for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { float2 u = i.texcoord + float2(x, y) * px; float w = (abs(x) == 2 ? .5 : 1.) * (abs(y) == 2 ? .5 : 1.) * (1.001 - Lis(abs(LinearEyeDepth(SampleSceneDepth(u), _ZBufferParams) - z) / z, .06, .18)); s += w * SAMPLE_TEXTURE2D_X_LOD(_BlitTexture, sampler_PointClamp, u, 0); m += w; }
                return s / m;
            }
            ENDHLSL
        }
        Pass
        {
            Name "Lueurs"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            float4 frag(Varyings i) : SV_Target
            {
                float x = i.texcoord.x * TE, k = floor(x); float3 p = float3(_HordeVue.xy + float2(x - k, i.texcoord.y) / _HordeVue.z, 0.).xzy; p.y = k / (TE - 1.) * PLAFOND; float2 s = 0.;
                for (int h = 0; h < _HordeN; h++) { float4 l = _HordeLueur[h]; float3 w = l.xyz - p; s += (l.w < 0. ? float2(0., -l.w) : float2(l.w, 0.)) * Douce(dot(w, w)); }
                return float4(s, 0., 0.);
            }
            ENDHLSL
        }
    }
}
