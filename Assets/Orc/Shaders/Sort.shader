// Spells of the orc and of the husks. _M_EMBRASE: tongues of fire that lick the body, on a copy of the skinned mesh. _M_FLAMME: one tuft of fire, a particle whose alpha goes from 1 to 0 with its age. _M_ORBE: the ball of cold light a husk breathes between its claws. _M_MUR: a standing curtain of fire, see Rideau.cs. _M_FAUX: the trail of the whirling blade, bent from a flat grid, see Tornade.cs.
Shader "Orc/Sort"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  _Froid ("Palette froide", Float) = 0  _Force ("Force", Float) = 1  _Tete ("Charge", Float) = 1  _Graine ("", Float) = 0  _Vie ("Duree du rideau, 0 : sans age", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha  ZWrite Off  Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local _M_EMBRASE _M_FLAMME _M_ORBE _M_MUR _M_FAUX
            #include "FxCommun.hlsl"
            #include "Embrase.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            /// Melts into what stands behind it over l metres: no hard line where fire meets the floor or a body.
            float Fondre(float4 cs, float l) { return saturate((LinearEyeDepth(LoadSceneDepth(uint2(cs.xy)), _ZBufferParams) - cs.w) / l); }
            float4 _OrcVit;                                                                          // speed of the orc: the fire lags behind him
            struct A { float4 pos : POSITION; float3 n : NORMAL; float4 c : COLOR; float4 u : TEXCOORD0; };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : COLOR; float2 u : TEXCOORD2; float h : TEXCOORD3; };
            V vert(A i)
            {
                V o = (V)0; o.c = i.c; o.u = i.u.xy * 2. - 1.; o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n);
            #if defined(_M_EMBRASE)
                float3 q = o.ws * float3(4.2, 2.1, 4.2) - float3(0, _Time.y * 5.5, 0); float b = LIRE(q, 0).x * .65 + LIRE(q * 2.1 + 5., 0).y * .45, e = Embrasement(o.ws);
                o.h = saturate(b * 1.25 + .12) * e; o.ws += o.n * (.012 + .05 * o.h) + (float3(0, 1, 0) * (.26 + .20 * saturate(o.n.y)) - _OrcVit.xyz * .040) * o.h * o.h; o.c.a = e;
            #elif defined(_M_MUR)
                float R = length(mul((float3x3)UNITY_MATRIX_M, float3(1, 0, 0))); if (_Vie <= 0.) { float3 c = UNITY_MATRIX_M._m03_m13_m23, d = o.ws - c; d.y = 0.; o.ws += normalize(d + 1e-5) * (LIRE(o.ws * float3(.62, 0., .62) + float3(0, _Time.y * .8, 0), 0).x + .45 * LIRE(o.ws * float3(1.9, 0., 1.9), 0).y) * min(R * .13, .75); }     // never a compass circle
                o.h = i.u.x; o.c = float4(_Vie > 0. ? (_Time.y - i.u.y) / _Vie : 0., i.u.z, i.u.w > 5. ? 0. : i.u.w, i.u.w > 5. ? i.u.w - 10. : 0.);       // height, age, strength, which curtain, side on a slice
            #elif defined(_M_FAUX)
                // _C1: radius and height at the hilt, then at the tip. _C2: how far the hilt is behind the tip, length of the trail, angle of the blade, how much the tail climbs
                float x = i.u.x, der = i.u.y, an = _C2.x * (1. - x) + der * _C2.y, r = lerp(_C1.x, _C1.z, x), y = lerp(_C1.y, _C1.w, lerp(x, lerp(.62, x, Lis(der, -.03, .34)), step(.01, _C2.w))); float3 g = LIRE(float3(an * 1.3 + _C2.z * 1.3, _Graine, _Time.y * 1.4), 0).xyz; r *= 1. + der * (.05 + .16 * g.x); y += der * (_C2.w + .12 + .42 * g.y);
                o.ws = mul(UNITY_MATRIX_M, float4(sin(an) * r, y, cos(an) * r, 1.)).xyz; o.u = float2(x, der); o.h = r;
            #endif
                o.cs = TransformWorldToHClip(o.ws); return o;
            }
            float4 frag(V i) : SV_Target
            {
                float3 v = normalize(_WorldSpaceCameraPos - i.ws); float t = _Time.y;
            #if defined(_M_EMBRASE)
                // eaten by a fine noise that rises, and never up to the outline: the facets of the mesh do not show
                float3 q = i.ws * float3(5.2, 2.0, 5.2) - float3(0, t * 7.5, 0); q += LIRE(q * .8, 0).yzw * .60; float face = abs(dot(normalize(i.n), v)), n = Lin(Bruit(q, 1.2, 4, .62), .28, .72);
                float d = (n * 1.25 + i.h * .55 - .87 - .75 * i.h * (1. - Lis(face, .10, .55))) * i.c.a, T = saturate(.16 + d * 1.15), a = Lis(d, 0., .22); return float4(Pal(T) * (.40 + T * T * 1.9) * a, a * .55);   // only the tongues: the crust stays black between them
            #elif defined(_M_FLAMME)
                float age = 1. - i.c.a, r = length(i.u * float2(1.25, .9) + float2(0, .15)); float3 q = float3(i.u * float2(1.0, .72) - float2(0, age * 1.3 + t * .25), i.c.r * 40.);
                q += LIRE(q * 1.3, 0).xyz * .60; float n = Bruit(q, 1.9, 3, .58), fil = Lin(Bruit(q * float3(3.4, 1.15, 1.), 1.9, 3, .62), .30, .70), d = Lin(n, .30, .72) - (r * 1.18 + age * .62 - .42) - .20 * (1. - fil) + .07, sol = Lis(i.ws.y, 0., .18) * Fondre(i.cs, .08);   // threads inside the tuft, not a yellow blob
                d -= .9 * Lis(max(abs(i.u.x), abs(i.u.y)), .55, 1.);                                  // never up to the edge of the card
                float T = saturate(.15 + d * (1.30 - age * 1.1)), a = Lis(d, 0., .26) * (1. - Lis(age, .65, 1.)) * sol; float3 c = Pal(T); if (_Froid > .5) c = PalFroid(T);
                return float4(c * (.45 + T * T * 1.7) * a, a * .65);
            #elif defined(_M_MUR)
                float3 q = i.ws * float3(1.55, .80, 1.55) + i.c.z * 7. - float3(0, t * 2.7, 0); q += LIRE(q * .9, 0).xyz * .55; float n = Lin(Bruit(q, 1.3, 4, .60), .28, .72), fil = Lin(Bruit(q * float3(3.6, 1.1, 3.6), 1.5, 3, .62), .30, .70);
                float d = n * .95 + fil * .45 + .22 - i.h * 1.45 - max(i.c.x, 0.) * 1.15 - .55 * (1. - Lis(i.h + (fil - .5) * .10, 0., .13)) - (_Vie > 0. ? 1.5 * i.h * (1. - Lis(i.c.x, 0., .17)) : 0.) - 1.35 * i.c.w * i.c.w - (1. - i.c.y * _Force) * 1.25, T = saturate(.14 + d * .74), a = Lis(d, 0., .24) * Fondre(i.cs, .30) * Lis(i.cs.w, 1.4, 4.) * step(0., i.c.x) * step(i.c.x, 1.);
                return float4(Pal(T) * (.42 + T * T * 1.7) * a, a * .72);
            #elif defined(_M_FAUX)
                // threads stretched along the turn, bitten away with age; the edge of the blade is the last to go out. Cold, it is only dust and steel
                float x = i.u.x, der = i.u.y, arc = (_C2.z + der * _C2.y) * 2.4; float3 q = float3(arc * .55, x * 3.2 + _Graine, t * .7); q.y += LIRE(q * .7, 0).x * .7; float n = Lin(Bruit(q, 1.2, 4, .60), .28, .72), fil = Lin(Bruit(float3(arc * .75, x * 13., _Graine + der * 2.), 1., 3, .60), .28, .72);
                float fil2 = Gauss(x - .94 + .05 * n * der, .035 + .05 * der), d = n * .70 + fil * .62 + .35 * Lis(x, .15, .9) - .42 - der * 1.12 - .9 * (1. - Lis(x, 0., .22)) - 1.1 * Lis(x, .955, 1.) - (1. - saturate(_Force)) * 1.1 + fil2 * .30 * (1. - der) - step(.01, _C2.w) * 1.1 * (1. - Lis(der - (1. - fil) * .16 - (1. - n) * .10, .01, .16));      // a band on the funnel starts in a point, the blade starts sharp
                float a = Lis(d, 0., .34) * Fondre(i.cs, .30) * Lis(i.cs.w, 1.4, 4.) * Lis(der, 0., .015), T = saturate(.18 + d * .62 + fil2 * .22 * (1. - der)); float3 feu = Pal(T) * (.42 + T * T * 1.75), fer = lerp(float3(.10, .115, .14), float3(.62, .60, .58), saturate(d * .7 + fil2 * .5)) * (.35 + .55 * fil);
                return float4(lerp(fer, feu, _Chaleur) * a * lerp(.62, 1., _Chaleur), a * lerp(.34, .62, _Chaleur));
            #else
                float r = length(i.u), an = atan2(i.u.y, i.u.x), g = _Graine, R = .16 + .34 * _Tete; float2 s; sincos(an + 2.2 * R / (r + .12) - t * 4.2 + g, s.x, s.y);
                float3 q = float3(s * (r * 2.1 + .35), t * .5 + g); q += LIRE(q * 1.3, 0).xyz * .55; float n = Lin(Bruit(q, 2.1, 4, .62), .28, .72), n2 = Lin(Bruit(float3(i.u * float2(3., 1.7) - float2(0, t * 1.9), g), 2., 3, .6), .28, .72);      // coils that turn, tongues that rise
                float d = 1.02 - r / R + (n - .5) * 1.15, langue = 1.15 - r / (R * 1.55) - .35 * Lis(-i.u.y, 0., .6) + (n2 - .5) * 1.7, noyau = Gauss(r, R * .30), c = saturate(d) * Lis(n, .22, .70) * .80 + saturate(langue) * n2 * .34 + noyau * .95;
                return float4(PalFroid(saturate(.16 + c * .62)) * c * (.55 + c * .75) * _Force * (1. - Lis(r, .82, 1.)) + PalFroid(.45) * exp(-r * r * 6.) * .10 * _Force * (1. - Lis(r, .6, 1.)), saturate(d * .8) * .45);
            #endif
            }
            ENDHLSL
        }
    }
}
