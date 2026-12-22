// Volumetric mist. Pass 0 marches the view ray at half size: banks of mist several metres high around the arena, thin on the fighting ground,
// lit by the moon (with the shadows of the scene in it), by the wisps and by the ground slam. Pass 1 lays it over the picture without spilling over edges.
Shader "Orc/Brume"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
    HLSLINCLUDE
    #pragma target 4.5
    #include "Ciel.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
    #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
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
            #define PAS 32
            #define PLAFOND 9.                                                       // no mist above
            #define NF 6
            float4 _BrumeFeu, _BrumeSouffle, _BrumeTraine, _OrcVue, _Follets[NF], _FolletCoul;     // slam light (place, strength); sparks of the dragged blade (same); slam blast (x, z, radius, strength); chest of the orc; wisps (place, strength)
            float _BrumeForce;
            /// Mist per metre at a point.
            float Densite(float3 p)
            {
                float r = length(p.xz), t = _Time.y; float4 a = LIRE(p * float3(.15, .22, .15) + float3(t * .030, t * .012, -t * .021), 0), b = LIRE(p * float3(.52, .75, .52) + a.xyz * 1.1 + float3(-t * .05, -t * .06, t * .03), 0);
                float loin = Lis(r + a.y * 7., 6., 16.), h = lerp(.55, 3.9, loin) * (1. + 1.3 * a.w), f = 1. - p.y / max(h, .15) + a.x * 1.1 + b.x * .75; float d = Lis(f, .05, 1.25) * lerp(.20, .46, loin);
                float e = distance(p.xz, _BrumeSouffle.xy), s = _BrumeSouffle.w; d *= 1. - s * (1. - Lis(e, _BrumeSouffle.z - 3., _BrumeSouffle.z)); d *= 1. + 3.5 * s * Gauss(e - _BrumeSouffle.z, 1.3);   // the blast sweeps the ground and piles the mist up in a ring
                return d * lerp(.30, 1., Lis(distance(p.xz, _OrcVue.xz), .3, 1.5)) + .017 * saturate(1. - p.y / PLAFOND);   // plus a thin haze that shows the moonbeams
            }
            /// Moonbeams: the light comes through gaps in the clouds, the same all along its direction.
            float Rayons(float3 p, float3 L)
            {
                float3 x = normalize(cross(L, float3(0, 1, 0))), y = cross(x, L); return .12 + 2.9 * Lis(LIRE(float3(dot(p, x) * .42 + _Time.y * .035, dot(p, y) * .42, _Time.y * .03), 0).x, -.02, .42);
            }
            float4 frag(Varyings i) : SV_Target
            {
                if (_BrumeForce < .01) return 0.;
                float2 uv = i.texcoord; float z = SampleSceneDepth(uv); bool ciel = z == UNITY_RAW_FAR_CLIP_VALUE; float3 o = _WorldSpaceCameraPos, v = ComputeWorldSpacePosition(uv, z, UNITY_MATRIX_I_VP) - o; float fin = length(v); v /= fin; if (ciel) fin = 55.;
                float sol = v.y < -1e-4 ? -o.y / v.y : 1e5; bool auSol = sol < fin + .08; fin = min(fin, sol);
                float t0 = 0.; if (o.y > PLAFOND) t0 = v.y < 0. ? (PLAFOND - o.y) / v.y : 1e5; else if (v.y > 1e-4) fin = min(fin, (PLAFOND - o.y) / v.y);
                float3 hz = Horizon(v), L = _MainLightPosition.xyz, c = 0.; float T = 1., g = dot(v, L), ph = .35 + 1.6 * pow(saturate(g * .5 + .5), 6.);
                if (fin > t0)
                {
                    float j = frac(52.9829189 * frac(dot(i.positionCS.xy, float2(.06711056, .00583715)))), av = t0;
                    [loop] for (int k = 0; k < PAS; k++)
                    {
                        float x = (k + 1.) / PAS, ap = t0 + (fin - t0) * x * sqrt(x), ds = ap - av; float3 p = o + v * (av + ds * j); av = ap; float d = Densite(p) * Lis(distance(p, o), .6, 3.5); if (d < .002) continue;
                        float r = length(p.xz), sh = exp(-Densite(p + L * .9) * 5.) * lerp(1., MainLightRealtimeShadow(TransformWorldToShadowCoord(p)), Lis(24. - distance(p, o), 0., 5.)), ry = Rayons(p, L);   // light eaten by the mist above, then by the scene
                        float3 e = hz * lerp(.30 + 1.25 * sh, 1., Lis(r, 20., 42.)) + float3(.066, .086, .122) * ph * sh * ry * (1. - Lis(r, 24., 42.));
                        for (int q = 0; q < NF; q++) { float3 w = _Follets[q].xyz - p; e += _FolletCoul.rgb * _Follets[q].w / (.10 + dot(w, w) * 1.6); }
                        e += Pal(.50) * _BrumeFeu.w * exp(-distance(p, _BrumeFeu.xyz) * .30); { float3 w = _BrumeTraine.xyz - p; e += Pal(.50) * _BrumeTraine.w / (.10 + dot(w, w) * 1.6); } float a = 1. - exp(-d * ds); c += T * a * e; T *= 1. - a; if (T < .02) break;
                    }
                }
                if (auSol) { float3 p = o + v * sol; float n = Bruit(float3(p.xz * .17 + _Time.y * float2(.05, -.035), 0.), 1., 3, .55), a = Lis(length(p.xz) + (n - .5) * 9., 9., 15.); c += T * a * hz; T *= 1. - a; }   // the floor ends under the mist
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
    }
}
