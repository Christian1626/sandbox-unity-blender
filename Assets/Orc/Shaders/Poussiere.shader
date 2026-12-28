// Dust in the air, flakes of ash in the ash wood of act 1. It has no light of its own: it shows in the moonbeams, near the wisps, the eyes of the husks, the blade and the fires. Out of focus next to the camera, like through a lens. _P_BRAISE: embers that keep rising long after the slam. _P_AME: what leaves a husk when it dies, and what puts it together when it is born. _P_REGARD: the smoke of their eyes. All the light is worked out per grain, not per pixel.
Shader "Orc/Poussiere"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+5" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One One  ZWrite Off  Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_local_vertex _ _P_BRAISE _P_AME _P_REGARD
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Ciel.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            #include "Tornade.hlsl"
            #include "Salve.hlsl"
            #include "Rayon.hlsl"
            #include "Vent.hlsl"
            float4 _Centre;                                                               // middle of the box (x, z), its side, its height
            #if defined(_P_BRAISE)
                #define GRAIN_R lerp(.013, .036, h.x * h.x)
            #elif defined(_P_AME)
                #define GRAIN_R ((id / 32u < 22u ? (_Ames[id % 32u].w >= 100. ? lerp(.135, .050, (id / 64u) / 22.) : lerp(.115, .035, (id / 32u) / 22.)) : lerp(.010, .028, h.x)) * _AmesT[id % 32u])
            #elif defined(_P_REGARD)
                #define GRAIN_R (lerp(.030, .062, age) * _HordeTaille[id / 26u])
            #else
                #define GRAIN_R lerp(.0050, .014, g.z * g.z * g.z)
            #endif
            #if defined(_P_REGARD) || defined(_P_AME)
                #define FLOU 0.
            #elif defined(_P_BRAISE)
                #define FLOU (.55 * saturate((5.5 - d) / 5.5))
            #else
                #define FLOU saturate((5.5 - d) / 5.5)
            #endif
            float4 _Foyer;                                                                // foot of the slam, seconds since
            float _AmesT[32]; float4 _Ames[32];                                                             // where a husk died, seconds since
            struct V { float4 cs : SV_POSITION; float3 c : TEXCOORD0; float3 u : TEXCOORD1; };
            V vert(float3 q : POSITION, uint id : SV_InstanceID)
            {
                V o = (V)0; o.cs = float4(0, 0, -10, 1); float3 h = Hash3(id + 7u), g = Hash3(id + 90001u); float t = _Time.y; float3 p; bool flocon = false;
            #if defined(_P_BRAISE)
                float vie = lerp(2.2, 7., g.y * g.y), a = _Foyer.w - h.x * h.x * 1.8; if (a < 0. || a > vie) return o; float s, k0, u = a / vie; sincos(h.y * TWO_PI, s, k0); float r1 = sqrt(h.z) * 5.5 + 1.8 * (1. - exp(-a * 1.6)) * g.x;
                p = _Foyer.xyz + float3(s * r1, .05 + lerp(.5, 1.5, g.z) * (a + 1.2 * (1. - exp(-a * 1.8))), k0 * r1); p.xz += Vent(p) * a * 1.5; p += LIRE(p * .45 + float3(0, -t * .25, g.x * 9.), 0).xyz * float3(1.6, .7, 1.6) * min(a, 1.6);
                float d = distance(p, _WorldSpaceCameraPos), bord = Lis(u, 0., .04) * (1. - u) * (1. - u); float3 c = lerp(float3(1., .34, .055), float3(1., .075, .012), saturate(u * 1.4)) * 10. * (.65 + .35 * sin(t * lerp(5., 13., h.x) + h.y * 60.)); c *= min(1., 2.2 / max(c.r, 1e-3));      // as bright as it gets before the lens spreads it, or a near ember is a flat disc
            #elif defined(_P_AME)
                // the soul: a head and its tail wind upwards, the rest of the light falls apart around it
                float4 A = _Ames[id % 32u]; uint rang = id / 32u; float3 hz = Hash3(id % 32u + (uint)(abs(A.x) * 91.) + 5u); bool nait = A.w >= 100. && A.w < 103.; if (A.w > 6. && !nait) return o; float a, bord, s, k0; float3 c;
                if (nait)
                {
                    // two streams wind down from the air, sparks rise out of the floor: all of it ends in the chest
                    a = A.w - 100. - (rang < 44u ? (rang / 2u) * .0062 : h.x * .55); float u = a / 1.15; if (u < 0. || u > 1.) return o; float serre = 1. - u * u; if (rang < 44u) { sincos(u * 7.5 + (rang & 1u) * PI + hz.z * 6.3, s, k0); p = A.xyz + float3(s, 0, k0) * 1.25 * serre + float3(0, 2.1 * serre * (1. - u), 0); bord = Lis(u, 0., .15) * (1. - (rang / 2u) / 24.); c = lerp(float3(.24, 1., .84), float3(.03, .55, .48), saturate(rang / 14.)) * 1.5; }
                    else { sincos(h.y * TWO_PI, s, k0); p = float3(A.x, .05, A.z) + float3(s, 0, k0) * lerp(.4, 1.5, g.x) * serre + float3(0, (A.y - .05) * u * u, 0) + LIRE(float3(g.x * 9., a * 1.2, g.y * 9.), 0).xyz * .25 * serre; bord = Lis(u, 0., .1); c = float3(.10, .86, .74) * 5.; }
                    bord *= 1. - Lis(u, .90, 1.);
                }
                else
                if (rang < 22u) { a = A.w - .12 - rang * .013; if (a < 0. || a > 4.2) return o; float u = a / 4.2; sincos(a * lerp(2.2, 3.6, hz.x) * (hz.y > .5 ? 1. : -1.) + hz.z * 6.3, s, k0); p = A.xyz + float3(s, 0, k0) * (.12 + .75 * u) * Lis(a, 0., .8) + float3(0, 1.0 * a + .55 * a * a, 0); p.xz += VENT_DIR * a * a * .16; p += LIRE(p * .7 + hz.x * 9., 0).xyz * .35; bord = Lis(u, 0., .05) * (1. - Lis(u, .55, 1.)) * (1. - rang / 22.); c = lerp(float3(.24, 1., .84), float3(.03, .55, .48), saturate(rang / 7.)) * 1.5; }
                else { float vie = lerp(1., 3.2, g.y * g.y); a = A.w - h.x * .35; if (a < 0. || a > vie) return o; float u = a / vie; float3 v = normalize(h * 2. - 1. + 1e-3) * lerp(.5, 1.9, g.x); p = A.xyz + (g - .5) * float3(.7, 1.5, .7) + v * (1. - exp(-a * 2.4)) * .6 + float3(0, .35 * a + .22 * a * a, 0); p += LIRE(p * .6 + float3(0, -t * .3, 0), 0).xyz * a * .8; bord = Lis(u, 0., .05) * (1. - u) * (1. - u); c = float3(.10, .86, .74) * 7. * (.7 + .3 * sin(t * 9. + h.x * 60.)); }
                p = A.xyz + (p - A.xyz) * _AmesT[id % 32u]; p.y = max(p.y, .05); float d = distance(p, _WorldSpaceCameraPos);
            #elif defined(_P_REGARD)
                // it streams from the two eyes, stays behind when the husk walks, thins out as it rises
                uint qui = id / 26u; if ((int)qui >= _HordeN) return o; float4 O = _HordeLueur[qui]; float ta = _HordeTaille[qui], force = abs(O.w) / (ta * ta); float2 fuite = _Horde[qui].zw; float d = distance(O.xyz, _WorldSpaceCameraPos); if (force < .01 || d > 26.) return o; float age = frac(t * .95 + ((id % 26u) / 2u) / 13. + qui * .37), a = age * 1.05; float3 face = normalize(float3(-fuite.y, 0, fuite.x) + float3(1e-3, 0, 0));
                p = O.xyz + face * (id & 1u ? .055 : -.055) * ta + float3(fuite.x, 0, fuite.y) * a * .8 + (float3(0, .30 * a + .30 * a * a, 0) + LIRE(float3(a * 1.6 - t * 1.5, qui * 1.7, (id & 1u) * 2.3), 0).xyz * a * .55) * ta;
                float bord = Lis(age, 0., .06) * (1. - age) * (1. - age) * (1. - Lis(d, 18., 26.)); float3 c = (O.w < 0. ? float3(1., .075, .020) : float3(.06, .80, .68)) * 2.4 * saturate(force * 13.);
            #else
                float acte = _ActeCarteV.w > .5 ? 1. : 0., part = Lis(_ActeAir.g * 1.15 - h.x * .85 - .05, 0., .12); flocon = part > .5;               // act 1, ash wood: one grain after the other turns into a flake that comes down swinging
                p.xz = Replier(h.xy * _Centre.z + VENT_DIR * t * lerp(.10, .34, g.x), _Centre.xy, _Centre.z); p.y = _Centre.w * frac(h.z + t * (flocon ? -.05 - .05 * g.x : lerp(-.006, .012, g.y))); if (flocon) p.xz += float2(sin(t * lerp(.9, 1.7, g.y) + g.z * 6.), cos(t * lerp(.7, 1.5, g.z) + g.x * 6.)) * .22; p += LIRE(p * .5 + float3(0, t * .10, 0), 0).xyz * float3(.8, .5, .8); p.xz += Souffle(p.xz) * 1.8 * exp(-p.y * .5); p.y += dot(Souffle(p.xz), Souffle(p.xz)) * .6;
                float bord = (1. - Lis(max(abs(p.x - _Centre.x), abs(p.z - _Centre.y)), _Centre.z * .36, _Centre.z * .5)) * Lis(p.y, .0, .25) * (1. - Lis(p.y, _Centre.w * .7, _Centre.w)), d = distance(p, _WorldSpaceCameraPos); if (bord * Lis(d, .5, 1.1) < .01) return o;
                bord *= abs(part * 2. - 1.) * (flocon ? Lis(d, 2.5, 5.) : lerp(1., Lis(d, 4., 7.5) * (1. - Lis(g.y * .55 + .45 * h.y + .30 * _ActeAir.a + .16 * _ActeAir.r + .10 * _ActeAir.b, .58, .68)), acte)); if (bord < .01) return o;      // less dust, and none in the way of the lens
                // light
                float3 v = (p - _WorldSpaceCameraPos) / d, L = _MainLightPosition.xyz, c = float3(.60, .76, 1.) * (.12 + 3.0 * Trouee(p) * lerp(1., MainLightRealtimeShadow(TransformWorldToShadowCoord(p)), Lis(24. - d, 0., 5.))) * (.35 + 1.5 * pow(saturate(dot(v, L) * .5 + .5), 5.)); int k; if (flocon) c = float3(.170, .178, .200) + c * .16;
                if (!flocon) bord *= smoothstep(RAYON_LUNE * 1.05, RAYON_LUNE * 1.5, distance(v, normalize(float3(L.x, length(L.xz) * .36, L.z))));      // a bright grain in front of the moon looks like a star nearer than it
                for (k = 0; k < 6; k++) { float3 w = _Follets[k].xyz - p; c += _FolletCoul.rgb * _Follets[k].w * 4.5 / (.12 + dot(w, w) * 1.4); }
                [loop] for (k = 0; k < min(_HordeN, 24); k++) { float3 w = _HordeLueur[k].xyz - p; float f = _HordeLueur[k].w; c += (f < 0. ? float3(1., .10, .03) * _FolletCoul.g : _FolletCoul.rgb) * abs(f) * 4. / (.05 + dot(w, w) * 5.); }
                float3 w = _BrumeTraine.xyz - p; c += Pal(.50) * _BrumeTraine.w * 5. / (.10 + dot(w, w) * 1.6 / (_OrcT * _OrcT)) + Pal(.52) * _BrumeFeu.w * 7. * exp(-distance(p, _BrumeFeu.xyz) * .38 / _OrcT) + (LueurTornade(p, float3(0, 1, 0)) + LueurSalve(p, float3(0, 1, 0))) * .30; if (_RayonA.w > .001) { w = VersRayon(p); c += float3(.50, .49, 1.) * _RayonA.w * .55 / (.12 + dot(w, w) * .9); }
            #endif
                // sharp around the orc, a soft disc close to the lens: the same light, spread wider
                                float px = d * 2. / (abs(UNITY_MATRIX_P._m11) * _ScreenParams.y), r0 = flocon ? lerp(.009, .027, g.z * g.z) : GRAIN_R, flou = FLOU * (flocon ? .4 : 1.), r = max(r0 + .017 * flou * flou * (.4 + g.x), px * 1.3); float e = r0 / r; c *= pow(e, 1.45) * (.75 + .25 * sin(t * lerp(.6, 2.2, g.y) + h.x * 50.)) * bord * Lis(d, .5, 1.1);
                if (dot(c, 1.) < .004) return o; o.c = c * min(1., 1.7 / max(c.r, max(c.g, c.b))); o.u = float3(q.xy, flou); float3 vs = TransformWorldToView(p); float2 k2 = q.xy; if (flocon) { float s, c0; sincos(t * lerp(.8, 2.2, h.y) + g.y * 6., s, c0); k2.y *= .35 + .65 * abs(s); k2 = float2(k2.x * c0 - k2.y * s, k2.x * s + k2.y * c0); } vs.xy += k2 * r; o.cs = TransformWViewToHClip(vs); return o;
            }
            float4 frag(V i) : SV_Target { float r = dot(i.u.xy, i.u.xy), net = exp(-r * 4.5) - .011, disque = (1. - smoothstep(.70, 1., r)) * (.55 + .45 * r); return float4(i.c * max(lerp(net, disque * .8, i.u.z), 0.) * step(r, 1.), 0.); }
            ENDHLSL
        }
    }
}
