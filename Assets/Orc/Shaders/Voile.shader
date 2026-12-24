// Band of ghostly lace of the quick heal. uv = (metres along, side from -1 to 1, 0..1 along, how far this part has come apart). _Dentelle: R lace, G tulle, B relief, A moons and stars.
Shader "Orc/Voile"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Dentelle ("Dentelle", 2D) = "black" {}  _Tete ("", Float) = 1  _Onde ("", Float) = 0  _Force ("", Float) = 1 }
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
            #include "Ciel.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "OrcLumiere.hlsl"
            TEXTURE2D(_Dentelle); SAMPLER(sampler_Dentelle); float _Onde;
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 u : TEXCOORD2; };
            V vert(float4 p : POSITION, float3 n : NORMAL, float4 u : TEXCOORD0) { V o; o.ws = TransformObjectToWorld(p.xyz); o.n = TransformObjectToWorldNormal(n); o.u = u; o.cs = TransformWorldToHClip(o.ws); return o; }
            float4 frag(V i) : SV_Target
            {
                float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n); if (dot(n, v) < 0.) n = -n;
                float2 q = float2(i.u.x, i.u.y * .165); float x = i.u.w, brin = LIRE(float3(q.x * 2.4, q.y * 60., 2.), 0).x, gros = LIRE(float3(q * 9., 6.), 0).y;
                float4 d = SAMPLE_TEXTURE2D(_Dentelle, sampler_Dentelle, float2(i.u.x / (.165 * 8.) + brin * .05 * x, i.u.y * .5 + .5 + (gros * .10 + brin * .05) * x * x));      // the threads drift out of the pattern
                float2 qp = float2(q.x * 7. + q.y * 5., q.y * 2.); float pli = LIRE(float3(qp, 5.), 0).x + .5 * LIRE(float3(qp * float2(2.6, 1.5), 7.), 0).y, creux = saturate(.5 + pli * .9);      // creases across the band, slanted
                n = normalize(n + normalize(ddx(i.ws) * ddx(i.u.x) + ddy(i.ws) * ddy(i.u.x) + 1e-6) * (LIRE(float3(qp + float2(.12, 0.), 5.), 0).x - LIRE(float3(qp - float2(.12, 0.), 5.), 0).x) * 2.2);
                // coming apart: the tulle goes first, then the lace frays along its threads
                float usT = 1. - Lis(x + gros * .30, .02, .34), seuil = x * 1.10 - .12 + brin * .42 + gros * .14, usL = 1. - Lis(seuil, .34, .64), bord = usL * Lis(seuil, .16, .46) * step(.001, x);
                float tete = Lis((_Tete - i.u.z) * 14. + brin * .8, 0., .9), arrive = exp(-(_Tete - i.u.z) * 16.) * step(_Tete, .999);
                float nv = abs(dot(n, v)), rase = pow(1. - nv, 2.5), lace = d.r * usL, tulle = d.g * usT, trame = (.07 + .20 * creux * creux + .18 * rase) * usT;                            // trame: what the threads too thin to see add up to
                float a = saturate(lace * .80 + tulle * .30 + trame) * tete;
                float dz = LinearEyeDepth(LoadSceneDepth(uint2(i.cs.xy)), _ZBufferParams) - i.cs.w, touche = exp(-max(dz, 0.) * 9.), pres = saturate(dz / .035) * saturate((i.cs.w - .8) / .8); a *= pres;     // no hard cut where the cloth meets the body
                // moon in front, moon through the cloth, cold sky; then its own light
                Light l = GetMainLight(); float nl = dot(n, l.direction); float3 fil = lerp(float3(.40, .36, .72), float3(.86, .85, 1.), saturate(d.b * 1.15 + d.r * .25)), c = fil * (Ambiance(n) * 1.5 + l.color * (.30 * saturate(nl) + .24 * saturate(-nl)) + float3(.16, .15, .26));
                float onde = exp(-pow((i.u.z - _Onde) / .17, 2.)), vie = .85 + .15 * sin(i.u.x * 9. - _Time.y * 11.);
                float3 e = float3(.62, .60, 1.) * (lace * (.16 + .50 * d.b) * (.45 + .85 * creux) + tulle * .06 + trame * .22) * vie + float3(.95, .93, 1.) * d.a * usL * .55 + float3(.80, .78, 1.) * lace * onde * 1.5 + float3(1., .74, .42) * (lace * .55 + trame * .5) * touche * .75;
                e += float3(.90, .86, 1.) * (bord * d.r * .32 + arrive * (lace + trame) * 1.2) + float3(.55, .52, .95) * rase * (lace + trame) * .5; e *= _Force * tete * pres;
                return float4(Doux(c * a + e), a * .92);
            }
            ENDHLSL
        }
    }
}
