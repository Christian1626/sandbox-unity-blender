// Moonstone of act 1. Default: the seal in the roots that close the way out of the lake. It is the real Moon (NASA, CGI Moon Kit, same picture as LunePierre.shader) and its phase is how much he has grown: _Phase, 0 new, 1 full. _S_ANNEAU: the broken ring behind the head of an elite.
// Meshes: blender/acte1_bois/scripts/barrage.py. The cut: Acte1_Coupe.hlsl. For the ring, _CoupeT is the time since its bearer died, and _SolY the floor in its own space.
Shader "Orc/Sceau"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Globe ("Globe", 2D) = "grey" {}  [NoScaleOffset] _Grain ("Grain : pente (RG), clarte (B), rugosite (A)", 2D) = "grey" {}  _Phase ("Phase", Range(0, 1)) = 0 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" "RenderType" = "Opaque" }
        HLSLINCLUDE
        #pragma target 4.5
        #pragma shader_feature_local _ _S_ANNEAU
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Acte1_Coupe.hlsl"
        TEXTURE2D(_Globe); SAMPLER(sampler_Globe); TEXTURE2D(_Grain); SAMPLER(sampler_Grain); float _Phase, _SceauPlein, _SolPied; float4 _Appoint;
        struct A { float3 pos : POSITION; float3 n : NORMAL; float4 c : COLOR; float2 uv : TEXCOORD0; float2 w : TEXCOORD1; float2 u3 : TEXCOORD2; float2 u4 : TEXCOORD3; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 uv : TEXCOORD2; float3 obj : TEXCOORD3; float2 id : TEXCOORD4; };
        V Sommet(A i)
        {
            V o; o.obj = i.pos; o.uv = float4(i.uv, i.w); o.id = float2(i.c.b, abs(i.n.z));
        #if defined(_S_ANNEAU)
            // each piece floats on its own; when it dies they fall one after the other, bounce once and sink
            float h = abs(i.u4.y), t = _Time.y; float3 c = float3(i.u3.x, i.u4.x, i.u3.y), r = normalize(c), k = normalize(float3(h - .5, .3, cos(h * 40.))); float a = .10 * sin(t * (.7 + h) + h * 40.), u = max(_CoupeT - .10 - .5 * h, 0.), e = 1.;
            float3 p = c + r * (.022 * sin(t * (.9 + .5 * h) + h * 70.)) + float3(0., .02 * sin(t * 1.1 + h * 20.), .03 * sin(t * .8 + h * 50.));
            if (u > 0.) { float y0 = p.y - _SolPied, th = sqrt(max(y0, .01) / 4.9), b = max(u - th, 0.); p.y = _SolPied + (b > 0. ? max(0., 1.5 * b - 4.9 * b * b) : y0 - 4.9 * u * u); p.xz += r.xz * min(u, th + .3) * .9; a += min(u, th + .2) * (4. + 5. * h); e = 1. - Lis(u, 1.1, 1.8); }
            i.pos = p + Tourne((i.pos - c) * e, k, a); i.n = Tourne(i.n, k, a);
        #else
            Choir(i.pos, i.n, i.u3, i.u4);
        #endif
            o.ws = TransformObjectToWorld(i.pos); o.n = TransformObjectToWorldNormal(i.n); o.cs = TransformWorldToHClip(o.ws); return o;
        }
        void Manger(float3 p)
        {
        #if !defined(_S_ANNEAU)
            if (_CoupeT > 0.) clip(Reste(p) + .5);
        #endif
        }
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
            float4 Roche(float3 p, float3 n)                                      // same as in Nature.shader
            {
                float3 w = pow(abs(n), 4.); w /= w.x + w.y + w.z; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.zy) * 2. - 1., b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xz) * 2. - 1., c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xy) * 2. - 1.;
                return float4(float3(0, a.g, a.r) * w.x + float3(b.r, 0, b.g) * w.y + float3(c.r, c.g, 0) * w.z, a.b * w.x + b.b * w.y + c.b * w.z);
            }
            float4 Tour(float4 q, float3 v) { float3 t = 2. * cross(q.xyz, v); return float4(v + q.w * t + cross(q.xyz, t), 0.); }
            static const float3 ARGENT = float3(.84, .89, 1.);
            float4 frag(V i) : SV_Target
            {
                Manger(i.obj); float3 v = normalize(_WorldSpaceCameraPos - i.ws), n0 = normalize(i.n), n; SurfaceData s = (SurfaceData)0; s.alpha = 1.; s.occlusion = 1.; s.normalTS = float3(0, 0, 1); float3 no = normalize(TransformWorldToObjectDir(n0)), propre = 0.;
            #if defined(_S_ANNEAU)
                float4 g = Roche(i.obj * 2.6 + i.id.x * 7., no), f = Roche(i.obj * 8. + i.id.x * 3., no); n = TransformObjectToWorldNormal(normalize(no + g.xyz * 1.3 + f.xyz * .9)); float k = g.w * .6 + f.w * .4; s.albedo = lerp(float3(.07, .075, .09), float3(.40, .42, .47), saturate(.42 + k * 1.6)); s.smoothness = .38;
                // light held inside, seen through the thin edges and in a few veins; the breath of the whole ring
                float veine = 1. - Lis(abs(LIRE(i.obj * 9. + i.id.x * 30., 0).y + .3 * LIRE(i.obj * 26., 1.).x), .01, .09), bord = 1. - Lis(i.id.y + f.w * .10, .45, .93), vie = exp(-max(_CoupeT - .2, 0.) * 2.6); propre = ARGENT * s.albedo * (.20 + .05 * sin(_Time.y * 1.7 + i.id.x * 9.) + .30 * saturate(dot(n, normalize(_Appoint.xyz)))) * vie + ARGENT * (bord * (.62 + .25 * k) + veine * .13) * vie;
            #else
                float2 q = i.uv.xy * 2. - 1.; float r = length(q); bool face = i.uv.z > .5;
                if (face)
                {
                    // the disc seen as the ball it stands for: same face as in the sky
                    float3 d = float3(q, -sqrt(saturate(1. - r * r * .97))), dT = Tour(float4(-.1650, .0868, .0147, .9824), normalize(d)).xyz, est = normalize(cross(dT, float3(0, 1, 0))), nord = cross(est, dT); float4 g = SAMPLE_TEXTURE2D(_Globe, sampler_Globe, float2(atan2(dT.x, -dT.z) / TWO_PI + .5, asin(clamp(dT.y, -1., 1.)) / PI + .5));
                    float2 sl = clamp(g.gb * 2. - 1., -.96, .96); sl = .5 * log((1. + sl) / (1. - sl)) / 2.; float4 fin = Roche(i.obj * 2.2, no); float3 rel = normalize(Tour(float4(.1650, -.0868, -.0147, .9824), dT - (est * sl.x + nord * sl.y) * 1.7).xyz + fin.xyz * .16); float roc = pow(g.r, 1.5) * 1.42 * (1. + .35 * fin.w);
                    // two rings cut in the stone, and the notches of a dial between them; a crack on the right, like the one of the sky
                    float px = fwidth(r) + 1e-4, sillon = max(1. - Lis(abs(r - .690), .004, .010 + px), 1. - Lis(abs(r - .775), .005, .012 + px)), an = atan2(q.y, q.x) / TWO_PI * 28., cran = (1. - Lis(abs(frac(an) - .5) / 28. * TWO_PI * r, .006, .014 + px)) * step(.707, r) * step(r, .758), grave = max(sillon, cran);
                    float fe = q.x - .44 - .10 * sin(q.y * 5. + 1.) - .05 * sin(q.y * 13.) - .03 * LIRE(float3(q * 9., 1.), 0).x, fente = (1. - Lis(abs(fe), .004, .012 + px)) * Lis(q.y, -.62, -.40) * (1. - Lis(q.y, .50, .74));
                    float a = acos(clamp(2. * _Phase - 1., -1., 1.)); float3 L = float3(-sin(a), 0., -cos(a)); float jour = saturate(dot(rel, L) * 1.25 + .05) * Lis(dot(normalize(d), L), -.05, .16) * step(.002, _Phase); float3 teinte = lerp(float3(.50, .54, .66), float3(1., .99, .97), saturate(roc * 1.15)) * roc;
                    n = TransformObjectToWorldNormal(normalize(no + (rel - normalize(d)) * .9 + fin.xyz * .3)); s.albedo = lerp(float3(.020, .020, .022), float3(.085, .084, .086), saturate(roc)) * (1. - .75 * max(grave, fente)) * (1. + 1.2 * jour); s.smoothness = .34;
                    float plein = _SceauPlein * (.80 + .20 * sin(_Time.y * 3.4)); propre = ARGENT * teinte * jour * (1. - .80 * max(grave, fente)) * (1.05 + .35 * plein) + ARGENT * (max(grave * .9, fente * 2.2) * plein);
                }
                else { float4 g = Roche(i.obj * 1.7, no), f = Roche(i.obj * 5., no); n = TransformObjectToWorldNormal(normalize(no + g.xyz * .8 + f.xyz * .5)); s.albedo = lerp(float3(.10, .105, .125), float3(.42, .44, .50), saturate(.45 + g.w * .6 + f.w * .4)); s.smoothness = .25; }
                if (i.uv.z < -.5) { s.albedo = s.albedo * 1.3 + .12; propre += ARGENT * .5 * exp(-_CoupeT * 1.2) + Pal(.62) * exp(-_CoupeT * 5.) * 3.; }      // the faces of the cut
                [branch] if (_CoupeT > 0.) { float re = Reste(i.obj) + .5; propre = propre * exp(-_CoupeT * 1.1) + float3(.80, .85, 1.) * (1. - Lis(re, 0., .06)) * 3.; }
            #endif
                InputData kd = (InputData)0; kd.positionWS = i.ws; kd.positionCS = i.cs; kd.normalWS = n; kd.viewDirectionWS = v; kd.shadowCoord = TransformWorldToShadowCoord(i.ws); kd.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); kd.bakedGI = Ambiance(n); kd.shadowMask = 1.; kd.preExposureMultiplier = 1.; float ombre;
                return float4(Doux(Eclairage(kd, s, false, Clair(Trouee(i.ws)), ombre) + propre + Lisere(n, v, ombre) * .45), 1.);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "ShadowCaster" }  ColorMask 0  Cull Off
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            V vs(A i) { V o = Sommet(i); o.cs = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.ws, o.n, _LightDirection))); return o; }
            float4 fs(V i) : SV_Target { Manger(i.obj); return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { Manger(i.obj); return i.cs.z; }
            ENDHLSL
        }
    }
}
