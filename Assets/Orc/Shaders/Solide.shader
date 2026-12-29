// Lit stone and wood of the effects (slabs, debris, rocks, cut faces), the orc and the husks. Same source as FX.shader.
Shader "Orc/Solide"
{
    Properties
    {
        [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}
        [NoScaleOffset] _Couleur ("Couleur cuite", 2D) = "white" {}  [NoScaleOffset] _Metal ("Metal (R), creux (G), hauteur (B), lissage (A)", 2D) = "black" {}  [NoScaleOffset] _Matieres ("Grain des matieres : pente (RG), clarte (B), rugosite (A)", 2DArray) = "" {}
        [NoScaleOffset][Normal] _Normale ("Relief cuit (ecorce)", 2D) = "bump" {}  _Coeur ("Lueur du coeur et des yeux", Float) = 1  _Rage ("Provoque : rouge", Float) = 0  _Vise ("Sous la souris", Float) = 0  _Ardent ("En feu, vivant", Float) = 0  _Eclat ("Secondes depuis la deflagration", Float) = 0  _EclatSens ("", Vector) = (0,0,0,1)  [NoScaleOffset] _Collier ("Perles du collier, sur l'atlas", 2D) = "black" {}
        [NoScaleOffset] _Grain ("Grain de roche : pente (RG), clarte (B), rugosite (A)", 2D) = "grey" {}  _Scan ("Force du grain", Float) = 0
        _C1 ("Couleur 1", Vector) = (0,0,0,0)  _C2 ("Couleur 2", Vector) = (1,1,1,1)  _Etire ("Etirement du bruit", Vector) = (4,4,4,0)
        _Chaude ("0 rien, 1 cratere, 2 age", Float) = 0  _Coupe ("", Float) = 0  _Chaleur ("", Float) = 0  _Brulure ("", Float) = 0  _Flash ("", Float) = 0  _Lueur ("", Float) = 0  _Imp ("", Vector) = (0,0,0,0)
        _T ("", Float) = 0  _Gravite ("", Float) = 0  _Frein ("", Float) = 1  _Etirement ("", Float) = 0  _Grossit ("", Float) = 0  _SolY ("", Float) = 0  _Turbulence ("", Float) = 0  _Panneau ("", Float) = 0  _Suivre ("", Float) = 0  _Boucle ("", Float) = 0
        [HideInInspector] _ZTest ("", Float) = 4  [HideInInspector] _ZWrite ("", Float) = 1
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" }
        Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #pragma shader_feature_local _ _V_GRAIN
        #pragma shader_feature_local _ _S_BOIS _S_ORC _S_ECORCE _S_ROCHE _S_COLOSSE
        #pragma shader_feature_local _ _ECLATE                                          // torn into flakes by the shout. MAT_Ecorce_Eclat only exists for this version to be in the game
        #pragma shader_feature_local_fragment _ _PERCE                                    // so large that it hides the orc: what stands between him and the camera opens. The guardian
        #pragma shader_feature_local_fragment _ _ENTIER _DEVANT                          // cannot burn: a living husk, the roots and skulls of the floor
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        #include "Lune.hlsl"
        #include "Crevasse.hlsl"
        #include "Embrase.hlsl"
        float _ColChaud[128]; float4 _ColTour[128];                              // heat and rotation of each block of the armour, see Colosse.cs
        float4 _OrcVue;                                                          // chest of the orc
        struct A { float4 pos : POSITION; float3 n : NORMAL; float4 u0 : TEXCOORD0; float4 u1 : TEXCOORD1; float4 u2 : TEXCOORD2; float4 u3 : TEXCOORD3; float4 tan : TANGENT; };
        struct V { float4 cs : SV_POSITION; float3 obj : TEXCOORD0; float3 ws : TEXCOORD1; float3 n : TEXCOORD2; float age : TEXCOORD3; float3 mat : TEXCOORD4; float4 tan : TEXCOORD5;
        #if defined(_S_COLOSSE)
            nointerpolation float ton : TEXCOORD6;                               // no two stones have the same shade
        #endif
        #if defined(_ECLATE)
            nointerpolation float seule : TEXCOORD6; float mele : TEXCOORD7;     // its flake: a triangle between two of them is not drawn
        #endif
        };
        #if defined(_ECLATE)
        float _Eclat; float4 _EclatSens; static const float ECAILLES = 3.;       // seconds since the blast; where it pushes, in metres per second, w: root of the size of the body; flakes per metre of a full-size one
        /// Which flake p belongs to, and how deep in it. Bent by the noise, or they would be cubes.
        float3 Ecaille(float3 p) { return p * ECAILLES + LIRE(p * 5., 0).yzw * .9; }
        /// Each flake leaves on its own way and turns about its own centre. Works on any body: only the place of its points is used.
        float Arracher(float3 p, inout float3 ws, inout float3 n, inout float3 tan)
        {
            float3 c = floor(Ecaille(p)), h = frac(sin(float3(dot(c, float3(127.1, 311.7, 74.7)), dot(c, float3(269.5, 183.3, 246.1)), dot(c, float3(113.5, 271.9, 124.6)))) * 43758.55), o = TransformObjectToWorld(EnUnity((c + .5) / ECAILLES)), a = normalize(h.yzx - .5);
            float T = max(0., _Eclat - .07 * h.x), l = (1. - exp(-2.4 * T)) / 2.4, s, k; float3 d = (_EclatSens.xyz * (.45 + 1.1 * h.y * h.y) + ((h - .5) * 5. + float3(0., 1.2 + 3.2 * h.z, 0.)) * _EclatSens.w) * l; d.y -= 4.2 * T * T; sincos((5. + 9. * h.z) * l * 1.6, s, k);
            #define TOUR(x) ((x) * k + cross(a, x) * s + a * (dot(a, x) * (1. - k)))
            ws = o + TOUR(ws - o) * (1. + 2.2 * l) + d; n = TOUR(n); tan = TOUR(tan); return dot(c, float3(1., 37., 1009.));
        }
        #endif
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
        #elif defined(_S_COLOSSE)
            int bloc = (int)round(i.u0.z); o.obj = i.u1.xyz; o.mat = float3(i.u0.xy, _ColChaud[bloc]); o.age = i.u1.w; o.tan = _ColTour[bloc]; o.ton = lerp(.72, 1.45, i.u0.w);      // place in the pose the blocks were cut on, atlas, heat, way out of the body
        #elif defined(_S_ECORCE)
            o.mat = float3(i.u0.xy, 0.); o.tan = float4(TransformObjectToWorldDir(i.tan.xyz), i.tan.w * GetOddNegativeScale());
        #if defined(_ECLATE)
            o.seule = o.mele = Arracher(o.obj, o.ws, o.n, o.tan.xyz);
        #endif
        #endif
        #endif
            o.cs = TransformWorldToHClip(o.ws); return o;
        }
        TEXTURE2D(_Couleur); TEXTURE2D(_Metal); TEXTURE2D(_Normale); SAMPLER(sampler_Couleur); float4 _Metal_TexelSize; TEXTURE2D_ARRAY(_Matieres); SAMPLER(sampler_Matieres); TEXTURE2D(_Grain); SAMPLER(sampler_Grain); float _Scan;
        float _PlaieN; float4 _PlaieOu[16], _PlaieSens[16];                           // gashes of a husk that is hurt, or of the guardian: place, age in seconds; across the cut, size of the husk. See Ecorce.Saigner
        float _Ardent;                                                                // 1: on fire and still running, see Ecorce.Embraser
        float _Lune;                                                                  // 1: the strong one of act 1, dead white wood and bones of moonstone
        float _Cendre;                                                                // set piece by piece: 1, killed by the moon beam, burns silver instead of red
        float3 Feu(float t) { return lerp(Pal(t), float3(.30, .29, .60) * (.55 + t), _Cendre); }
        float Brule(float3 p) { return lerp(.02, 1., Lin(Bruit(p, 7., 4, .55), .25, .75)) - _Brulure; }
        /// How far the fire still is from p; cuts out what it has eaten. A pixel that may be cut hides nothing on Apple graphics cards: every layer behind it is lit for nothing, half the picture time with fifty husks.
        /// _DEVANT, the pieces of the dead: their depth is drawn first, cut by the fire (see ProfondeurHorde.cs). The colour then only lights the pixels of that depth and has nothing left to cut: couleur.
        /// As the heart in Acte1_Bois.shader: a soft window in front of him, and nothing in the first third of the way.
        void Percer(float4 cs, float3 ws)
        {
        #if defined(_PERCE)
            float3 r = ws - _WorldSpaceCameraPos, o = _OrcVue.xyz - _WorldSpaceCameraPos; float d = length(r), loin = dot(o, r / d); o -= r / d * loin; o.y *= .62; clip(Lis(d / length(_OrcVue.xyz - _WorldSpaceCameraPos), .30, .46) * (1. - .94 * (1. - Lis(length(o) / _OrcT, 1., 2.1)) * Lis(loin - d, .4, .9)) - frac(52.9829189 * frac(dot(floor(cs.xy), float2(.06711056, .00583715)))));
        #endif
        }
        float Ronger(float3 p, bool couleur = false)
        {
        #if defined(_ENTIER)
            return 1.;
        #else
            float d = Brule(p);
        #if defined(_DEVANT)
            if (!couleur) clip(d);
        #else
            clip(d);
        #endif
            return d;
        #endif
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }  ZTest [_ZTest]  ZWrite [_ZWrite]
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
            /// Scanned rock laid from the three sides. xyz: slope to take off the normal, w: lightness.
            float4 Roche(float3 p, float3 n)
            {
                float3 w = pow(abs(n), 4.); w /= w.x + w.y + w.z; float4 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.zy) * 2. - 1., b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xz) * 2. - 1., c = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, p.xy) * 2. - 1.;
                return float4(float3(0, a.g, a.r) * w.x + float3(b.r, 0, b.g) * w.y + float3(c.r, c.g, 0) * w.z, a.b * w.x + b.b * w.y + c.b * w.z);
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
        #if defined(_S_COLOSSE)
            float3 Bord(float3 lisse, float3 n) { return n; }                             // the outline light follows the sculpted relief
        #else
            float3 Bord(float3 lisse, float3 n) { return normalize(lisse); }
        #endif
            float4 frag(V i, bool face : SV_IsFrontFace) : SV_Target
            {
                Percer(i.cs, i.ws);
            #if defined(_ECLATE)
                clip(.01 - abs(i.mele - i.seule));
            #endif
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
                s.albedo *= max(0., 1. + d.b * gr.z); s.smoothness = saturate(s.smoothness - d.a * gr.w); bool tissu = couche == 4 || couche == 5; float em = couche > 0 && couche < 4 ? Embrasement(i.ws) : 0.; float3 braise = 0.; float2 pente = -d.rg * gr.y;
                [branch] if (em > 0.) { braise = Croute(float3(i.mat.xy, couche * .37), 1. - saturate(dot(n, v)), em, s.albedo, s.metallic, pente); s.smoothness = lerp(s.smoothness, .34, em); } n = Bosses(n, i.ws, p.xy, i.mat.xy, pente);
                [branch] if (_Chaleur + _Coupe > 0.) { float l = distance(i.ws.xz, _OrcVue.xz) / _OrcT, front = lerp(.7, 3.6, _Coupe), lame = step(.001, _Coupe) * Lis(l, .95, 1.35) * (1. - Lis(l, front - .30, front)), noir = max(_Chaleur * (1. - Lis(i.ws.y / _OrcT, .04, .62)), lame), h = noir * saturate(.40 + .34 * lame + (1.25 - .70 * lame) * LIRE(float3(i.mat.xy * 5., _Time.y * .8), 0).x + .55 * LIRE(float3(i.mat.xy * 17., 3.), 0).y); braise += Pal(.24 + .40 * h) * h * h * (1.5 + .9 * lame) + Pal(.72) * Gauss(l - front + .15, .13) * step(.001, _Coupe) * step(.95, l) * 1.5; s.albedo *= 1. - .88 * noir; s.metallic *= 1. - noir; em = max(em, noir); }        // the blade reddened by the floor under his feet, or by the whirlwind (_Coupe): the fire runs from the hilt to the tip
            #elif defined(_S_ECORCE)
                float d = Ronger(p, true); float4 m = SAMPLE_TEXTURE2D(_Metal, sampler_Couleur, i.mat.xy); m.g = SAMPLE_TEXTURE2D_LOD(_Metal, sampler_Couleur, i.mat.xy, 1.).g; s.albedo = saturate(SAMPLE_TEXTURE2D(_Couleur, sampler_Couleur, i.mat.xy).rgb * 1.35); s.smoothness = m.r;      // the eyes must not fade away with distance
                float3 r = UnpackNormal(SAMPLE_TEXTURE2D(_Normale, sampler_Couleur, i.mat.xy)), tg = normalize(i.tan.xyz); n = normalize(tg * r.x + cross(n, tg) * i.tan.w * r.y + n * r.z);
                float3 pierre = 0.; [branch] if (_Lune > 0.) { float l = dot(s.albedo, float3(.30, .55, .15)), os = Lis(l, .10, .26); pierre = lerp(0., float3(.80, .87, 1.) * (.05 + .22 * pow(1. - saturate(dot(n, v)), 2.5)), os) * _Lune; s.albedo = lerp(s.albedo, lerp(lerp(float3(.034, .031, .030), float3(.66, .63, .58), Lis(sqrt(l * 7.), .16, .92)), float3(.86, .84, .80) * saturate(l * 1.35), os), _Lune); s.smoothness = lerp(s.smoothness, .46, os * _Lune); }
                float lis = (1. - Lis(d, 0., .16)) * step(.001, _Brulure), fl = _Flash * (.25 + Facing(n, v, .4)) * lerp(1., .25, _Cendre);
                s.emission = lerp(float3(.10, .95, .78), float3(.62, .022, .006), _Rage) * m.g * m.g * lerp(12., 40., Lis(distance(i.ws, _WorldSpaceCameraPos), 6., 16.)) * _Coeur + Feu(saturate(.50 + fl * .28)) * (lis * 2.4 + fl * .8) + Pal(.50) * pow(1. - saturate(dot(n, v)), 2.2) * _Vise * (.8 + .3 * sin(_Time.y * 9.)) + pierre;      // the one the red strip will catch
            #if defined(_ECLATE)
                float3 f = frac(Ecaille(p)), b3 = min(f, 1. - f); float vif = exp(-_Eclat * 2.2); s.albedo = saturate(s.albedo * (face ? 1.3 : .7)); s.emission += Incandescence(vif * ((1. - Lis(min(b3.x, min(b3.y, b3.z)), .0, .11)) * .80 + (face ? 0. : .34 * vif)));      // torn edges, and what was inside, glow for an instant
            #else
                [branch] if (_Ardent > 0.) { float3 q = p * float3(6., 6., 4.) - float3(0., 0., _Time.y * 2.6); float g = LIRE(q, 0).x + .4 * LIRE(q * 3.1, 0).y, f = Lis(LIRE(p * 1.7 - float3(0., 0., _Time.y * .8), 0).z, -.30, .40); s.albedo *= 1. - .82 * _Ardent; s.emission += Incandescence(_Ardent * (exp(-abs(g) * lerp(26., 9., f)) * (.42 + .50 * f) + .20 * f + .34 * pow(1. - saturate(dot(n, v)), 3.))); }      // set ablaze: charred black, embers run up its cracks
            #endif
                [branch] if (_PlaieN > .5) { float g = LIRE(p * 30., 0).x + .5 * LIRE(p * 90., 0).y; [loop] for (int k = 0; k < (int)_PlaieN; k++)
                {
                    // a deep cut: burnt lips, the fire of the heart shows between them, white when it is fresh, then a red ember that breathes
                    float3 x = (i.ws - _PlaieOu[k].xyz) / _PlaieSens[k].w; float y = abs(dot(x, _PlaieSens[k].xyz) + g * .010), r = length(x - _PlaieSens[k].xyz * dot(x, _PlaieSens[k].xyz)), l = 1. - Lis(r + g * .05, .10, .34), vif = exp(-_PlaieOu[k].w * 2.2); [branch] if (l < .01 || y > .12) continue;
                    s.albedo *= 1. - .85 * l * (1. - Lis(y, .015, .07)); s.emission += Pal(lerp(.36, .70, vif)) * (l * (1. - Lis(y, 0., .006 + .020 * l)) * lerp(2.2 + .6 * sin(_Time.y * 3.1 + k), 5., vif)) + Pal(.30) * (l * Gauss(y, .026) * (.30 + 1.3 * vif));
                } }
            #elif defined(_S_BOIS)
                float d = Ronger(p, true); float b = Bruit(p * _Etire.xyz, 1., 4, .6); s.albedo = lerp(_C1.rgb, _C2.rgb, Lis(b, .32, .68)); s.smoothness = .15;
                float lis = (1. - Lis(d, 0., .16)) * step(.001, _Brulure), fl = _Flash * (.35 + Facing(n, v, .4) * 1.3), ch = _Chaleur * _Coupe;
                s.emission = Feu(saturate(.50 + ch * .3 + fl * .28)) * (lis * 2.4 + fl * 1.1 + step(.15, ch) * ch * Lis(b, .38, .62) * 1.8); n = Relief(n, i.ws, b * .02 * .8);
            #elif defined(_S_ROCHE)
                // a torn slab: the walked face as the floor, layered broken sides, worn pale edges, scorched foot
                float3 g = p + frac(sin(dot(UNITY_MATRIX_M._m03_m13_m23, float3(12.9, 7.2, 4.1))) * 43.) * 9.; float b = Bruit(g, 5., 6, .62), c1 = Bruit(g * float3(1, 1, 4.2), 4., 4, .6), f = Bruit(g, 26., 5, .72), plat = Lis(i.mat.y, .72, .93), use = Lis(i.mat.x + (f - .5) * .6, .10, .55);
                s.albedo = lerp(lerp(float3(.028, .029, .034), float3(.125, .122, .126), Lis(c1 * .40 + f * .60, .36, .64)), lerp(float3(.022, .026, .034), float3(.082, .092, .110), Lis(b, .3, .7)), plat); s.albedo = lerp(s.albedo, float3(.19, .19, .195), use * .55) * lerp(.45, 1., Lis(i.ws.y, -.05, .30)); s.smoothness = lerp(.14, .34, plat); s.occlusion = saturate(1. + min(i.mat.x, 0.) * .7) * lerp(.4, 1., Lis(i.ws.y, -.05, .22));
                n = Relief(n, i.ws, (lerp(c1, b, plat) * .030 + f * .0085) * lerp(1., .45, plat));
                [branch] if (_Scan > 0.) { float3 no = TransformWorldToObjectDir(n), pu = EnUnity(p); float4 r1 = Roche(pu * 1.3, no), r2 = Roche(pu * 4.1 + .37, no); no = normalize(no + (r1.xyz * .9 + r2.xyz * .5) * _Scan * lerp(1., .6, plat)); n = TransformObjectToWorldDir(no); float k1 = r1.w * .75 + r2.w * .45; s.albedo *= max(.25, 1. + k1 * 1.3 * _Scan); s.occlusion *= saturate(1. + min(k1, 0.) * .8); s.smoothness = saturate(s.smoothness - .15 * k1); }      // the slabs of the spells: scanned rock at two scales
                s.emission = s.albedo * LueurLave(i.ws, n) * .42 * lerp(1., .35, plat);
            #elif defined(_S_COLOSSE)
                // basalt sculpted and baked by colosse.py: colour and hot cracks, then normal in the axes of the block and hollows. The scanned grain is for the close-ups
                float4 c = SAMPLE_TEXTURE2D(_Couleur, sampler_Couleur, i.mat.xy), m = SAMPLE_TEXTURE2D(_Metal, sampler_Couleur, i.mat.xy); float3 no = normalize(m.rgb * 2. - 1.); float4 g = Roche(p * 2.6, no); no = normalize(no + g.xyz * .55); float4 q = i.tan; n = no + 2. * cross(q.xyz, cross(q.xyz, no) + q.w * no);
                s.albedo = c.rgb * (i.ton * max(.2, 1. + g.w * .9)); s.occlusion = lerp(.42, 1., m.a); s.smoothness = saturate(.30 - .22 * g.w - .12 * m.a);
                // the lava is behind the stone: it fills the joints, climbs in the hollows and the cracks, and dark scabs float on it
                float vif = Lis(LIRE(p * 1.1 - float3(0, 0, _Time.y * .35), 0).z, -.35, .45), croute = LIRE(p * 4.5 + float3(0, _Time.y * .10, 0), 0).x + .35 * LIRE(p * 15., 0).y, prof = i.age + (m.a - .55) * .34 + g.w * .08, fond = 1. - Lis(prof, .0, .40);
                float T = _OrcBraise * max(fond * (.64 + .40 * vif) - Lis(croute, .08, .34) * .30 * (1. - .7 * vif), c.a * (.16 + .70 * vif)) + i.mat.z * (.12 + .55 * (1. - m.a) + .30 * fond + .35 * c.a - .20 * Lis(croute, -.1, .3));
                T = min(T, .92) - .52 * fond * Lis(croute + g.w * .9, -.02, .30) * (1. - .35 * vif); s.emission = Incandescence(clamp(T * 1.05, 0., .90)) + s.albedo * float3(5.6, 1.0, .12) * (_OrcBraise * (.5 + .5 * vif) * exp(-max(i.age, 0.) * 4.6) + i.mat.z * i.mat.z * .32 * (1. - .6 * Lis(i.age, .2, .9)));                  // and warms the stone next to it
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
            #elif defined(_S_ECORCE) || defined(_S_COLOSSE)
            #if defined(_S_COLOSSE)
                const float LIS = .62;                                                        // at full strength the stone looks like ice
            #else
                const float LIS = .8;
            #endif
                k.bakedGI = Ambiance(n); float3 e = s.emission; s.emission = 0.;
            #if defined(_S_COLOSSE)
                e += Decor(reflect(-v, n), .62) * (.035 + .16 * pow(1. - saturate(dot(n, v)), 4.)) * s.occlusion;      // the sky on the broken faces
            #endif
                return float4(e + Doux(Eclairage(k, s, false, 1., ombre) + Lisere(Bord(face ? i.n : -i.n, n), v, ombre) * LIS * s.occlusion), 1.);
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
            #if defined(_ECLATE)
                clip(.01 - abs(i.mele - i.seule));
            #endif
            #if defined(_S_BOIS) || defined(_S_ECORCE)
                Ronger(i.obj);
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
                Percer(i.cs, i.ws);
            #if defined(_ECLATE)
                clip(.01 - abs(i.mele - i.seule));
            #endif
            #if defined(_S_BOIS) || defined(_S_ECORCE)
                Ronger(i.obj);
            #endif
                return i.cs.z;
            }
            ENDHLSL
        }
    }
}
