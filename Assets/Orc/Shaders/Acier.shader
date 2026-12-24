// The giant blade of the orc (key 6): forged steel, reddened from its edge. No flame: ember on the edge, in the cracks, and a wave of heat at each jolt. See Acier.cs; the mesh comes from acier_lame.py.
Shader "Orc/Acier"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Matieres ("Grain des matieres : pente (RG), clarte (B), rugosite (A)", 2DArray) = "" {}
        _Chaleur ("Chaleur, 0 a 1", Float) = 1  _Tete ("Onde de chaleur : place sur la lame", Float) = 9
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        TEXTURE2D_ARRAY(_Matieres); SAMPLER(sampler_Matieres);
        struct A { float4 pos : POSITION; float3 n : NORMAL; float2 u0 : TEXCOORD0; float2 u1 : TEXCOORD1; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float3 obj : TEXCOORD2; float4 mat : TEXCOORD3; };
        V Sommet(A i) { V o; o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.obj = i.pos.xyz; o.mat = float4(i.u0, i.u1); o.cs = TransformWorldToHClip(o.ws); return o; }   // mat: along, across (0 on the edge), worn or hollow, across without the nicks
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            float3 Relief(float3 n, float3 ws, float h) { float3 dx = ddx(ws), dy = ddy(ws), rx = cross(dy, n), ry = cross(n, dx); float det = dot(dx, rx); float3 g = sign(det) * (ddx(h) * rx + ddy(h) * ry); return normalize(abs(det) * n - g); }
            float4 frag(V i) : SV_Target
            {
                float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n); n = dot(n, v) < 0. ? -n : n; float3 p = i.obj + float3(sign(i.obj.x) * 7., 0, 0); float w = i.mat.w, large = lerp(.75, 1.5, saturate(i.mat.x * 1.6));
                // the zigzag of his sword: below it the steel is ground, above it is left black from the forge
                float zig = .40 + .13 * (2. * abs(frac(i.obj.z / 1.05) - .5) - .5) + .02 * LIRE(float3(i.obj.z * 2.3, 1., 5.), 0).x, meule = 1. - Lis(w, zig - .012, zig + .012), listel = Gauss(w - zig - .016, .014);
                float4 g1 = SAMPLE_TEXTURE2D_ARRAY(_Matieres, sampler_Matieres, i.obj.zy * .85, 5) * 2. - 1., g2 = SAMPLE_TEXTURE2D_ARRAY(_Matieres, sampler_Matieres, i.obj.yz * 2.9 + .37, 5) * 2. - 1.;       // scanned steel, twice
                float b = Bruit(p, 1.9, 5, .60), c = Bruit(p, 9., 4, .62), traits = Bruit(float3(p.z * 21., p.y * 1.4, p.x), 1., 4, .62), fin = Bruit(p, 34., 3, .6), calamine = Lis(b * .55 + c * .45, .44, .58);
                float3 noir = lerp(float3(.030, .031, .036), float3(.098, .098, .104), calamine), clair = lerp(float3(.16, .165, .175), float3(.40, .40, .41), traits); float use = saturate(Lis(i.mat.z + (c - .5) * .9, .10, .75) + listel * .8 + (1. - Lis(w, .0, .035)) * .8 + Lis(w + (c - .5) * .10, .955, .985) * .7);
                SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.normalTS = float3(0, 0, 1); s.albedo = lerp(noir, clair, meule * .82); s.albedo = lerp(s.albedo, float3(.52, .51, .50), use * .72) * max(0., 1. + g1.b * .55 + g2.b * .35); s.metallic = lerp(.55, .92, max(meule, use)); s.smoothness = saturate(lerp(.30, .50, max(meule * traits * 1.3, use)) - g1.a * .22 - g2.a * .12);
                float creux = Lis(-i.mat.z, .15, 1.); s.occlusion = 1. - .55 * creux;
                // cracks that start from the edge, thinner as they climb
                float f1 = abs(LIRE(p * float3(1., .32, 1.05) + 3., 0).x + .22 * LIRE(p * 3.7, 0).y), fente = (1. - Lis(f1, .008, .008 + .050 * saturate(1. - w * 1.25))) * (1. - Lis(w, .55, .85)), f2 = abs(LIRE(p * 2.6 + 8., 0).z + .3 * LIRE(p * 7., 0).x), fine = (1. - Lis(f2, .0, .045)) * (1. - Lis(w, .25, .62));
                s.albedo *= 1. - .75 * max(fente, fine * .6);
                // heat: white-orange on the edge, dull red halfway up in tongues, black scale flaking over it
                float langues = Bruit(float3(p.z * 1.5, p.y * .55 - _Time.y * .05, p.x), 1., 4, .6), h = _Chaleur * saturate(1.18 - w * 1.55 + (langues - .5) * 1.5) , souffle = .90 + .16 * LIRE(float3(p.z * .7, p.y, _Time.y * .8), 0).x, vague = exp(-pow((i.mat.x - _Tete) / .075, 2.)) * step(_Tete, 1.3);
                float T = pow(h, 1.75) * lerp(.40, .74, calamine) * (.82 + .36 * c), bord = exp(-w * 17.); T = max(T, _Chaleur * bord * (.88 + .22 * fin)); T = max(T, h * fente * 1.02); T = max(T, h * fine * .78); T += vague * (.30 + .30 * c) * (1. - .5 * w); T *= souffle * (1. - .35 * use * (1. - bord));
                float chaud = Lis(T, .10, .55); s.albedo *= 1. - .70 * chaud; s.metallic *= 1. - .6 * chaud; s.smoothness = lerp(s.smoothness, .22, chaud);
                n = Relief(n, i.ws, (calamine * .010 + c * .014 + fin * .0045) * (1. - .7 * meule) + traits * .0050 * meule - fente * .028 - fine * .010 + (g1.b + .5 * g2.b) * .0022);
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = Ambiance(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.; float ombre;
                float rug = 1. - s.smoothness; float3 f0 = lerp(.04, s.albedo, s.metallic), fr = f0 + (max(s.smoothness, f0) - f0) * pow(1. - saturate(dot(n, v)), 4.), col = Eclairage(k, s, false, 1., ombre);
                col = Doux(col + (Lisere(n, v, ombre) * .8 + Decor(reflect(-v, n), rug) * fr / (1. + rug * rug * rug * rug)) * s.occlusion * (1. - .8 * chaud) + s.albedo * LueurLave(i.ws, n) * .35); return float4(col + Incandescence(T), 1.);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "ShadowCaster" }  ColorMask 0
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;
            V vs(A i)
            {
                V o = Sommet(i);
            #if defined(_CASTING_PUNCTUAL_LIGHT_SHADOW)
                float3 l = normalize(_LightPosition - o.ws);
            #else
                float3 l = _LightDirection;
            #endif
                o.cs = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.ws, o.n, l))); return o;
            }
            float4 fs(V i) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { return i.cs.z; }
            ENDHLSL
        }
    }
}
