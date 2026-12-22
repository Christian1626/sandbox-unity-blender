// Lit stone, straw and wood of the effects: slabs, debris, rocks and training dummies. Same source as FX.shader.
Shader "Orc/Solide"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}
        [NoScaleOffset] _Couleur ("Couleur cuite", 2D) = "white" {}  [NoScaleOffset] _Metal ("Metal (R), creux (G), hauteur (B), lissage (A)", 2D) = "black" {}
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)  _Etire ("Etirement du bruit", Vector) = (4,4,4,0)
        _Chaude ("0 rien, 1 cratere, 2 age", Float) = 0  _Coupe ("", Float) = 0  _Chaleur ("", Float) = 0  _Brulure ("", Float) = 0  _Flash ("", Float) = 0  _Lueur ("", Float) = 0  _Imp ("", Vector) = (0,0,0,0)
        _T ("", Float) = 0  _Gravite ("", Float) = 0  _Frein ("", Float) = 1  _Etirement ("", Float) = 0  _Grossit ("", Float) = 0  _SolY ("", Float) = 0  _Turbulence ("", Float) = 0  _Panneau ("", Float) = 0  _Suivre ("", Float) = 0  _Boucle ("", Float) = 0
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" }
        Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #pragma shader_feature_local _ _V_GRAIN
        #pragma shader_feature_local _ _S_BOIS _S_ORC
        #include "FxCommun.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 u0 : TEXCOORD0; float4 u1 : TEXCOORD1; float4 u2 : TEXCOORD2; float4 u3 : TEXCOORD3; };
        struct V { float4 cs : SV_POSITION; float3 obj : TEXCOORD0; float3 ws : TEXCOORD1; float3 n : TEXCOORD2; float age : TEXCOORD3; };
        V Sommet(A i)
        {
            V o; o.age = 0.;
        #if defined(_V_GRAIN)
            float3 n; Grain g = Balistique(EnBlender(i.pos.xyz), i.u0.xyz, i.u1, i.u2, i.u3.xyz, n, i.n); o.ws = TransformObjectToWorld(EnUnity(g.pos)); o.n = TransformObjectToWorldNormal(EnUnity(n)); o.obj = i.u0.xyz + i.pos.xyz; o.age = g.age;
        #else
            o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.obj = EnBlender(i.pos.xyz);
        #if defined(_S_ORC)
            o.obj = i.u0.xyz;
        #endif
        #endif
            o.cs = TransformWorldToHClip(o.ws); return o;
        }
        TEXTURE2D(_Couleur); TEXTURE2D(_Metal); SAMPLER(sampler_Couleur); float4 _Metal_TexelSize;
        float Brule(float3 p) { return lerp(.02, 1., Lin(Bruit(p, 7., 4, .55), .25, .75)) - _Brulure; }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _CLUSTER_LIGHT_LOOP
            float3 Relief(float3 n, float3 ws, float h)                                   // Bump node: tilts the normal along the screen-space slope of the height
            {
                float3 dx = ddx(ws), dy = ddy(ws), rx = cross(dy, n), ry = cross(n, dx); float det = dot(dx, rx); float3 g = sign(det) * (ddx(h) * rx + ddy(h) * ry); return normalize(abs(det) * n - g);
            }
        #if defined(_S_ORC)
            // The arena stays a dark night: these lights only exist for the orc.
            float3 Bosses(float3 n, float3 ws, float2 uv)                                 // same as Relief, but the slope is read in the texture: no pixel blocks
            {
                float2 t = _Metal_TexelSize.xy, dx = ddx(uv), dy = ddy(uv); float lod = max(0., .5 * log2(max(dot(dx, dx), dot(dy, dy)) * _Metal_TexelSize.z * _Metal_TexelSize.z)); t *= exp2(lod);
                #define H(o) SAMPLE_TEXTURE2D_LOD(_Metal, sampler_Couleur, uv + o, lod).b
                float2 g = float2(H(float2(t.x, 0)) - H(float2(-t.x, 0)), H(float2(0, t.y)) - H(float2(0, -t.y))) / (2. * t) * .0045;
                float3 px = ddx(ws), py = ddy(ws), rx = cross(py, n), ry = cross(n, px); float det = dot(px, rx); float3 s = sign(det) * (dot(g, dx) * rx + dot(g, dy) * ry); float l = length(s) / max(abs(det), 1e-12); return normalize(abs(det) * n - s * min(1., .8 / max(l, 1e-5)));
            }
            float3 Ambiance(float3 n) { return lerp(float3(.105, .088, .082), float3(.150, .178, .250), smoothstep(-.7, .8, n.y)); }                 // warm stone below, cold sky above
            float3 Decor(float3 r, float rug)                                             // what metal and lacquer reflect: horizon line and two soft boxes that turn with the camera, like the lamps
            {
                float3 q = mul((float3x3)UNITY_MATRIX_V, r); float w = .10 + rug * .55;
                float3 c = lerp(float3(.125, .108, .105), float3(.26, .31, .42), smoothstep(-w, w, r.y + .05));
                c += float3(.62, .56, .49) * smoothstep(.86 - w, .90 + w * .30, dot(q, normalize(float3(.60, .62, .50)))) / (1. + rug * 2.2);
                return c + float3(.42, .55, .80) * smoothstep(.80 - w, .92 + w * .30, dot(q, normalize(float3(-.88, .22, .20)))) / (1. + rug * 2.2);
            }
            float3 Doux(float3 c) { float m = max(c.r, max(c.g, c.b)), a = .44, b = .44, x = m - a; return m <= a ? c : c * ((a + b * x / (x + b)) / m); }     // highlights roll off before pure white
        #endif
            float4 frag(V i, bool face : SV_IsFrontFace) : SV_Target
            {
                float3 p = i.obj, v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n);
            #if defined(_S_ORC)
                n = face ? n : -n;                                                            // some plates and the hair are modelled inside out: Blender lights both sides
            #else
                n = dot(n, v) < 0. ? -n : n;
            #endif
                SurfaceData s = (SurfaceData)0; s.occlusion = 1.; s.alpha = 1.; s.normalTS = float3(0, 0, 1);
            #if defined(_S_ORC)
                float4 m = SAMPLE_TEXTURE2D(_Metal, sampler_Couleur, p.xy); s.albedo = SAMPLE_TEXTURE2D(_Couleur, sampler_Couleur, p.xy).rgb; s.metallic = m.r; s.smoothness = m.a; s.occlusion = smoothstep(.05, .85, m.g); n = Bosses(n, i.ws, p.xy);
            #elif defined(_S_BOIS)
                float d = Brule(p); clip(d); float b = Bruit(p * _Etire.xyz, 1., 4, .6); s.albedo = lerp(_C1.rgb, _C2.rgb, Lis(b, .32, .68)); s.smoothness = .15;
                float lis = (1. - Lis(d, 0., .16)) * step(.001, _Brulure), fl = _Flash * (.35 + Facing(n, v, .4) * 1.3), ch = _Chaleur * _Coupe;
                s.emission = Pal(saturate(.50 + ch * .3 + fl * .28)) * (lis * 2.4 + fl * 1.1 + step(.15, ch) * ch * Lis(b, .38, .62) * 1.8); n = Relief(n, i.ws, b * .02 * .8);
            #else
                float b = Bruit(p, 4., 7, .65); s.albedo = lerp(_C1.rgb, _C2.rgb, Lis(b, .3, .7)); s.smoothness = .28; float h = 0.;
                if (_Chaude > 1.5) h = (1. - Lis(i.age, 0., .45)) * Lis(b, .42, .6); else if (_Chaude > .5) h = _Lueur * (1. - Lis(p.z, -.13, -.02)) * Lis(b, .3, .6) * (1. - Lis(distance(i.ws, _Imp.xyz), .3, 1.9));
                s.emission = Pal(.5) * h * 1.8; n = Relief(n, i.ws, b * .03 * .5);
            #endif
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.;
            #if defined(_S_ORC)
                k.bakedGI = Ambiance(n); float rug = 1. - s.smoothness; float3 f0 = lerp(.04, s.albedo, s.metallic), fr = f0 + (max(s.smoothness, f0) - f0) * pow(1. - saturate(dot(n, v)), 4.);
                float4 c = UniversalFragmentPBR(k, s); c.rgb = Doux(c.rgb + Decor(reflect(-v, n), rug) * fr * s.occlusion / (1. + rug * rug * rug * rug)); return c;
            #else
                return UniversalFragmentPBR(k, s);
            #endif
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
            float4 fs(V i) : SV_Target
            {
            #if defined(_S_BOIS)
                clip(Brule(i.obj));
            #endif
                return 0;
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target
            {
            #if defined(_S_BOIS)
                clip(Brule(i.obj));
            #endif
                return i.cs.z;
            }
            ENDHLSL
        }
    }
}
