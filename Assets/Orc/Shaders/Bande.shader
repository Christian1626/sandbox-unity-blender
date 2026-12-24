// Strip of red cloth the orc throws. uv = (metres along the strip, side from -1 to 1, 0..1 along). Runes are burnt into it; embers run through them from his hand to the monster, so that it reads at night; _Brulure eats it from the loose end.
Shader "Orc/Bande"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Matieres ("Grain des matieres, comme l'orc", 2DArray) = "" {}  _Brulure ("", Float) = 0  _Force ("Braise", Float) = 1  _Tete ("Partie visible", Float) = 1 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" }
        Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float3 u : TEXCOORD2; };
        V vert(float4 p : POSITION, float3 n : NORMAL, float3 u : TEXCOORD0) { V o; o.ws = TransformObjectToWorld(p.xyz); o.n = TransformObjectToWorldNormal(n); o.u = u; o.cs = TransformWorldToHClip(o.ws); return o; }
        /// Frayed sides, torn end, burnt end.
        float Reste(V i, out float feu)
        {
            float n = LIRE(float3(i.u.x * 9., i.u.y * 1.5, 3.), 0).x, m = LIRE(float3(i.u.x * 2.4, i.u.y * 1.2, 8.), 0).y, bout = (1. - i.u.z) * 14. - .25 + n * .5 - abs(i.u.y) * .3 + m * .5;
            feu = i.u.z * .9 + .1 + (m * .5 + n * .25) * .25 - (1. - _Brulure * 1.35); float d = min(1. - abs(i.u.y) - .06 - max(n, 0.) * .22, bout); return min(min(d, _Tete - i.u.z), _Brulure > 0. ? -feu : 1.);
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            TEXTURE2D_ARRAY(_Matieres); SAMPLER(sampler_Matieres);
            /// Folds that run along the cloth, deeper in its middle.
            float Plis(float2 x) { return LIRE(float3(x.x * 1.9, x.y * 13., 1.), 0).z * .010 + LIRE(float3(x.x * 5.5, x.y * 30., 4.), 0).x * .0035; }
            float Trait(float2 p, float2 a, float2 b) { float2 d = b - a, q = p - a; return length(q - d * saturate(dot(q, d) / (dot(d, d) + 1e-4))); }
            /// One seal every 34 cm: a broken line through a small grid, mirrored both ways, so that it never reads as a letter. Distance to the stroke.
            float Rune(float2 x, out float id)
            {
                x.x /= .34; float c = floor(x.x); float2 p = float2(abs(frac(x.x) * 2. - 1.) * 1.12, abs(x.y) * 1.24); float4 h = frac(sin(c * float4(12.99, 78.23, 37.72, 93.99) + float4(1.7, 4.1, 2.3, 7.7)) * 4375.85); id = h.x; float4 k = floor(h * 3.) * .5;
                float2 a = float2(.30 + k.x * .45, 0.), b = float2(k.y * .62, .42), d = float2(.62 - k.y * .5, .42 + .20 * k.w), e = float2(k.z * .62, .86); return min(min(Trait(p, a, b), Trait(p, b, d)), min(Trait(p, d, e), abs(length(p) - .10 - .10 * k.w) + .03));
            }
            float4 frag(V i) : SV_Target
            {
                float feu, d = Reste(i, feu); clip(d); float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n); if (dot(n, v) < 0.) n = -n;
                // slopes of the folds and of the weave, laid in the plane of the cloth
                float2 m = float2(i.u.x, i.u.y * .15), mx = ddx(m), my = ddy(m); float3 px = ddx(i.ws), py = ddy(i.ws); float dt = mx.x * my.y - my.x * mx.y; dt = abs(dt) < 1e-9 ? 1e-9 : dt; float3 T = normalize((px * my.y - py * mx.y) / dt + 1e-6), B = normalize((py * mx.x - px * my.x) / dt + 1e-6);
                float h = Plis(m); float4 g = SAMPLE_TEXTURE2D_ARRAY(_Matieres, sampler_Matieres, m * 6., 3) * 2. - 1.; float2 pente = float2(Plis(m + float2(.006, 0)) - h, Plis(m + float2(0, .006)) - h) / .006 - g.rg * .9; pente *= min(1., 1.6 / max(length(pente), 1e-4)); n = normalize(n - T * pente.x - B * pente.y);
                float creux = saturate(.62 + h * 42.), usure = LIRE(float3(i.u.x * 6., i.u.y * 4., 5.), 0).w, cote = abs(i.u.y) + usure * .10, ourlet = Lis(cote, .74, .80) * (1. - Lis(cote, .84, .90)); float id, r = Rune(float2(i.u.x, i.u.y), id), encre = 1. - Lis(r + usure * .05, .10, .19);
                float3 alb = float3(.40, .014, .018) * creux * (1. + g.b * .9) * (.85 + .35 * usure); alb = lerp(alb, float3(.022, .010, .010), saturate(encre * .92 + ourlet * .75));
                Light l = GetMainLight(TransformWorldToShadowCoord(i.ws)); float nl = saturate(dot(n, l.direction) * .8 + .2), dos = saturate(-dot(n, l.direction)); nl *= nl; float ombre = lerp(.4, 1., l.shadowAttenuation);
                float3 c = alb * (Ambiance(n) * 2.4 * creux + l.color * nl * ombre * 1.1) + alb * float3(1., .35, .25) * l.color * dos * .55 * ombre + Lisere(n, v, l.shadowAttenuation) * .14 + alb * pow(1. - saturate(dot(n, v)), 3.) * .9;      // the moon through the cloth, then its nap
                // embers: a pulse runs through the signs, their heart is brighter than their rim; the frayed edge smoulders in places
                float onde = .5 + .5 * sin(i.u.x * 5.5 - _Time.y * 15.); onde *= onde; float vif = (.30 + .20 * sin(_Time.y * 3. + id * 6.) + 1.15 * onde) * _Force, coeur = 1. - Lis(r + usure * .05, .02, .12); c += Pal(.34 + .22 * saturate(vif) * coeur) * (coeur * (.35 + 1.5 * vif) + exp(-r * 6.5) * .22 * vif);
                float bord = Lis(cote, .84, 1.) * Lis(LIRE(float3(i.u.x * 3.2, _Time.y * 1.4, 6.), 0).x, -.05, .40); c += Pal(.44) * bord * (.5 + .9 * onde) * _Force;
                if (_Brulure > 0.) c += Pal(.62) * exp(feu * 16.) * 2.4; return float4(Doux(c), 1.);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment fd
            float4 fd(V i) : SV_Target { float f; clip(Reste(i, f)); return i.cs.z; }
            ENDHLSL }
    }
}
