// Lit stone and wood of the effects (slabs, debris, rocks, cut faces), the orc and the husks. Same source as FX.shader.
Shader "Orc/Solide"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}
        [NoScaleOffset] _Couleur ("Couleur cuite", 2D) = "white" {}  [NoScaleOffset] _Metal ("Metal (R), creux (G), hauteur (B), lissage (A)", 2D) = "black" {}  [NoScaleOffset] _Matieres ("Grain des matieres : pente (RG), clarte (B), rugosite (A)", 2DArray) = "" {}
        [NoScaleOffset][Normal] _Normale ("Relief cuit (ecorce)", 2D) = "bump" {}  _Coeur ("Lueur du coeur et des yeux", Float) = 1  _Rage ("Provoque : rouge", Float) = 0  _Vise ("Sous la souris", Float) = 0  [NoScaleOffset] _Collier ("Perles du collier, sur l'atlas", 2D) = "black" {}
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
        #pragma shader_feature_local _ _S_BOIS _S_ORC _S_ECORCE _S_ROCHE
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Embrase.hlsl"
        float4 _OrcVue;                                                          // chest of the orc
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 u0 : TEXCOORD0; float4 u1 : TEXCOORD1; float4 u2 : TEXCOORD2; float4 u3 : TEXCOORD3; float4 tan : TANGENT; };
        struct V { float4 cs : SV_POSITION; float3 obj : TEXCOORD0; float3 ws : TEXCOORD1; float3 n : TEXCOORD2; float age : TEXCOORD3; float3 mat : TEXCOORD4; float4 tan : TEXCOORD5; };
        TEXTURE2D(_Collier); float4 _Collier_TexelSize; float _SansCollier;           // the necklace leaves his neck while he uses it as a whip, see Lien.cs
        V Sommet(A i)
        {
            V o; o.age = 0.; o.mat = 0.; o.tan = 0.;
        #if defined(_V_GRAIN)
            float3 n; Grain g = Balistique(EnBlender(i.pos.xyz), i.u0.xyz, i.u1, i.u2, i.u3.xyz, n, i.n); o.ws = TransformObjectToWorld(EnUnity(g.pos)); o.n = TransformObjectToWorldNormal(EnUnity(n)); o.obj = i.u0.xyz + i.pos.xyz; o.age = g.age;
        #else
            o.ws = TransformObjectToWorld(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.n); o.obj = EnBlender(i.pos.xyz);
        #if defined(_S_ORC)
            o.obj = i.u0.xyz; o.mat = float3(i.u1.xy, i.u2.x);                            // atlas, metres, which surface
            if (_SansCollier > .5 && LOAD_TEXTURE2D_LOD(_Collier, uint2(i.u0.xy * _Collier_TexelSize.zw), 0).r > .5) o.ws = float3(0, -50, 0);
        #elif defined(_S_ROCHE)
            o.mat = float3(i.u0.xy, 0.);
        #elif defined(_S_ECORCE)
            o.mat = float3(i.u0.xy, 0.); o.tan = float4(TransformObjectToWorldDir(i.tan.xyz), i.tan.w * GetOddNegativeScale());
        #endif
        #endif
            o.cs = TransformWorldToHClip(o.ws); return o;
        }
        TEXTURE2D(_Couleur); TEXTURE2D(_Metal); TEXTURE2D(_Normale); SAMPLER(sampler_Couleur); float4 _Metal_TexelSize; TEXTURE2D_ARRAY(_Matieres); SAMPLER(sampler_Matieres);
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
            // repeats per metre, relief, lightness, roughness: none, skin, leather, hide, coarse cloth, fine cloth, steel, gold, lacquer
            static const float4 GRAIN[9] = { float4(1, 0, 0, 0), float4(5, .75, .35, .5), float4(3.4, 1.3, .9, 1.), float4(3., 1.2, .9, .9), float4(8, 1.9, 1.5, 1.), float4(7, 1., 1.1, 1.), float4(2.4, .7, .6, .6), float4(3.2, 1., .7, .7), float4(2.4, .9, .7, .8) };
            float3 Bosses(float3 n, float3 ws, float2 uv, float2 m, float2 pente)                                 // same as Relief, but the slope is read in the texture: no pixel blocks
            {
                float2 t = _Metal_TexelSize.xy, dx = ddx(uv), dy = ddy(uv); float lod = max(0., .5 * log2(max(dot(dx, dx), dot(dy, dy)) * _Metal_TexelSize.z * _Metal_TexelSize.z)); t *= exp2(lod);
                #define H(o) SAMPLE_TEXTURE2D_LOD(_Metal, sampler_Couleur, uv + o, lod).b
                float2 g = float2(H(float2(t.x, 0)) - H(float2(-t.x, 0)), H(float2(0, t.y)) - H(float2(0, -t.y))) / (2. * t) * .0045;
                float3 px = ddx(ws), py = ddy(ws), rx = cross(py, n), ry = cross(n, px); float det = dot(px, rx); float3 s = sign(det) * ((dot(g, dx) + dot(pente, ddx(m))) * rx + (dot(g, dy) + dot(pente, ddy(m))) * ry); float l = length(s) / max(abs(det), 1e-12); return normalize(abs(det) * n - s * min(1., .8 / max(l, 1e-5)));
            }
        #endif
            float4 frag(V i, bool face : SV_IsFrontFace) : SV_Target
            {
                float3 p = i.obj, v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n);
            #if defined(_S_ORC) || defined(_S_ECORCE)
                n = face ? n : -n;                                                            // some plates and the hair are modelled inside out: Blender lights both sides
            #else
                n = dot(n, v) < 0. ? -n : n;
            #endif
                SurfaceData s = (SurfaceData)0; s.occlusion = 1.; s.alpha = 1.; s.normalTS = float3(0, 0, 1);
            #if defined(_S_ORC)
                float4 m = SAMPLE_TEXTURE2D(_Metal, sampler_Couleur, p.xy); s.albedo = SAMPLE_TEXTURE2D(_Couleur, sampler_Couleur, p.xy).rgb; s.metallic = m.r; s.smoothness = m.a; s.occlusion = smoothstep(.05, .85, m.g);
                int couche = (int)round(i.mat.z); float4 gr = GRAIN[couche], d = couche > 0 ? SAMPLE_TEXTURE2D_ARRAY(_Matieres, sampler_Matieres, i.mat.xy * gr.x, couche - 1) * 2. - 1. : 0.;
                s.albedo *= max(0., 1. + d.b * gr.z); s.smoothness = saturate(s.smoothness - d.a * gr.w); bool tissu = couche == 4 || couche == 5; float em = Embrasement(i.ws); float3 braise = 0.; float2 pente = -d.rg * gr.y;
                [branch] if (em > 0.) { braise = Croute(float3(i.mat.xy, couche * .37), 1. - saturate(dot(n, v)), em, s.albedo, s.metallic, pente); s.smoothness = lerp(s.smoothness, .34, em); } n = Bosses(n, i.ws, p.xy, i.mat.xy, pente);
                [branch] if (_Chaleur + _Coupe > 0.) { float l = distance(i.ws.xz, _OrcVue.xz), front = lerp(.7, 3.6, _Coupe), lame = step(.001, _Coupe) * Lis(l, .95, 1.35) * (1. - Lis(l, front - .30, front)), noir = max(_Chaleur * (1. - Lis(i.ws.y, .04, .62)), lame), h = noir * saturate(.40 + .34 * lame + (1.25 - .70 * lame) * LIRE(float3(i.mat.xy * 5., _Time.y * .8), 0).x + .55 * LIRE(float3(i.mat.xy * 17., 3.), 0).y); braise += Pal(.24 + .40 * h) * h * h * (1.5 + .9 * lame) + Pal(.72) * Gauss(l - front + .15, .13) * step(.001, _Coupe) * step(.95, l) * 1.5; s.albedo *= 1. - .88 * noir; s.metallic *= 1. - noir; em = max(em, noir); }        // the blade reddened by the floor under his feet, or by the whirlwind (_Coupe): the fire runs from the hilt to the tip
            #elif defined(_S_ECORCE)
                float d = Brule(p); clip(d); float4 m = SAMPLE_TEXTURE2D(_Metal, sampler_Couleur, i.mat.xy); m.g = SAMPLE_TEXTURE2D_LOD(_Metal, sampler_Couleur, i.mat.xy, 1.).g; s.albedo = saturate(SAMPLE_TEXTURE2D(_Couleur, sampler_Couleur, i.mat.xy).rgb * 1.35); s.smoothness = m.r;      // the eyes must not fade away with distance
                float3 r = UnpackNormal(SAMPLE_TEXTURE2D(_Normale, sampler_Couleur, i.mat.xy)), tg = normalize(i.tan.xyz); n = normalize(tg * r.x + cross(n, tg) * i.tan.w * r.y + n * r.z);
                float lis = (1. - Lis(d, 0., .16)) * step(.001, _Brulure), fl = _Flash * (.25 + Facing(n, v, .4));
                s.emission = lerp(float3(.10, .95, .78), float3(.62, .022, .006), _Rage) * m.g * m.g * lerp(12., 40., Lis(distance(i.ws, _WorldSpaceCameraPos), 6., 16.)) * _Coeur + Pal(saturate(.50 + fl * .28)) * (lis * 2.4 + fl * .8) + Pal(.50) * pow(1. - saturate(dot(n, v)), 2.2) * _Vise * (.8 + .3 * sin(_Time.y * 9.));      // the one the red strip will catch
            #elif defined(_S_BOIS)
                float d = Brule(p); clip(d); float b = Bruit(p * _Etire.xyz, 1., 4, .6); s.albedo = lerp(_C1.rgb, _C2.rgb, Lis(b, .32, .68)); s.smoothness = .15;
                float lis = (1. - Lis(d, 0., .16)) * step(.001, _Brulure), fl = _Flash * (.35 + Facing(n, v, .4) * 1.3), ch = _Chaleur * _Coupe;
                s.emission = Pal(saturate(.50 + ch * .3 + fl * .28)) * (lis * 2.4 + fl * 1.1 + step(.15, ch) * ch * Lis(b, .38, .62) * 1.8); n = Relief(n, i.ws, b * .02 * .8);
            #elif defined(_S_ROCHE)
                // a torn slab: the walked face as the floor, layered broken sides, worn pale edges, scorched foot
                float3 g = p + frac(sin(dot(UNITY_MATRIX_M._m03_m13_m23, float3(12.9, 7.2, 4.1))) * 43.) * 9.; float b = Bruit(g, 5., 6, .62), c1 = Bruit(g * float3(1, 1, 4.2), 4., 4, .6), f = Bruit(g, 26., 5, .72), plat = Lis(i.mat.y, .72, .93), use = Lis(i.mat.x + (f - .5) * .6, .10, .55);
                s.albedo = lerp(lerp(float3(.028, .029, .034), float3(.125, .122, .126), Lis(c1 * .40 + f * .60, .36, .64)), lerp(float3(.022, .026, .034), float3(.082, .092, .110), Lis(b, .3, .7)), plat); s.albedo = lerp(s.albedo, float3(.19, .19, .195), use * .55) * lerp(.45, 1., Lis(i.ws.y, -.05, .30)); s.smoothness = lerp(.14, .34, plat); s.occlusion = saturate(1. + min(i.mat.x, 0.) * .7) * lerp(.4, 1., Lis(i.ws.y, -.05, .22));
                n = Relief(n, i.ws, (lerp(c1, b, plat) * .030 + f * .0085) * lerp(1., .45, plat)); s.emission = s.albedo * LueurLave(i.ws, n) * .42 * lerp(1., .35, plat);
            #else
                float b = Bruit(p, 4., 7, .65); s.albedo = lerp(_C1.rgb, _C2.rgb, Lis(b, .3, .7)); s.smoothness = .28; float h = 0.;
                if (_Chaude > 1.5) h = (1. - Lis(i.age, 0., .45)) * Lis(b, .42, .6); else if (_Chaude > .5) h = _Lueur * (1. - Lis(p.z, -.13, -.02)) * Lis(b, .3, .6) * (1. - Lis(distance(i.ws, _Imp.xyz), .3, 1.9));
                s.emission = Pal(.5) * h * 1.8 + s.albedo * LueurLave(i.ws, n);
            #if defined(_V_GRAIN)
                n = Relief(n, i.ws, b * .0022);                                               // a pebble has its relief at its own scale
            #else
                n = Relief(n, i.ws, b * .03 * .5);
            #endif
            #endif
                InputData k = (InputData)0; k.positionWS = i.ws; k.positionCS = i.cs; k.normalWS = n; k.viewDirectionWS = v; k.shadowCoord = TransformWorldToShadowCoord(i.ws); k.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); k.bakedGI = SampleSH(n); k.shadowMask = 1.; k.preExposureMultiplier = 1.; float ombre;
            #if defined(_S_ORC)
                k.bakedGI = Ambiance(n); float rug = 1. - s.smoothness; float3 f0 = lerp(.04, s.albedo, s.metallic), fr = f0 + (max(s.smoothness, f0) - f0) * pow(1. - saturate(dot(n, v)), 4.);
                float4 c = float4(Eclairage(k, s, false, 1., ombre), 1.); if (tissu) c.rgb += s.albedo * pow(1. - saturate(dot(n, v)), 3.) * .55 * s.occlusion;      // fibres catch the light at grazing angles
                c.rgb = Doux(c.rgb + (1. - .88 * em) * Lisere(n, v, ombre) * s.occlusion + (1. - .92 * em) * Decor(reflect(-v, n), rug) * fr * s.occlusion / (1. + rug * rug * rug * rug)); c.rgb += braise + (PalOr(.55) * pow(1. - saturate(dot(n, v)), 3.) * .8 + s.albedo * 1.6) * _Lueur; return c;
            #elif defined(_S_ECORCE)
                k.bakedGI = Ambiance(n); float3 e = s.emission; s.emission = 0.; return float4(e + Doux(Eclairage(k, s, false, 1., ombre) + Lisere(normalize(face ? i.n : -i.n), v, ombre) * .8), 1.);
            #else
                float3 c = Eclairage(k, s, false, Clair(Trouee(i.ws)), ombre); return float4(c + Lisere(n, v, ombre) * .22, 1.);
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
            #if defined(_S_BOIS) || defined(_S_ECORCE)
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
            #if defined(_S_BOIS) || defined(_S_ECORCE)
                clip(Brule(i.obj));
            #endif
                return i.cs.z;
            }
            ENDHLSL
        }
    }
}
