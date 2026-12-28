// Fire of the tornado at full definition: the volume behind it, Tornade.shader, is half size and only holds the smoke. One flat grid, bent two ways.
// _Tete 0, a shell: the wall of the funnel, covered with thin glowing threads that climb as they turn. _Tete 1, a crown: the flames that the burning blade leaves standing behind it.
Shader "Orc/TornadeCoque"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} }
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
            #include "FxCommun.hlsl"
            #include "Tornade.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            float4 _OrcVue;
            float Fondre(float4 cs, float l) { return saturate((LinearEyeDepth(LoadSceneDepth(uint2(cs.xy)), _ZBufferParams) - cs.w) / l); }
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float4 u : TEXCOORD1; };              // ws: world / _SortT, like all the shape. height 0 to 1, angle in cells of the noise or age behind the blade, metres above the floor
            // shell: _C1 = (scale of the radius), _C2.x = angle turned. Crown: _C1 = height of the blade, height of the flames, radius; _C2 = angle of the blade, part of a turn covered
            V vert(float4 p : POSITION, float2 u : TEXCOORD0)
            {
                V o; float2 s; [branch] if (_Tete > .5)
                {
                    float a = _C2.x - u.y * _C2.y * TWO_PI; sincos(a, s.y, s.x); float n = LIRE(float3(s * _C1.z * .8, _Time.y * .9), 0).x, y = _C1.x + u.x * _C1.y * (.30 + .70 * Lis(u.y, 0., .22)) + u.y * _C1.y * .25, r = _C1.z * (1. + (.05 + .16 * u.x) * n + .10 * u.x * u.y);
                    o.ws = float3(_TorPied.x + s.x * r, y, _TorPied.y + s.y * r); o.u = float4(u.x, u.y, y, 0.);
                }
                else
                {
                    float y = u.x * _TorPied.z; sincos(u.y * TWO_PI, s.y, s.x); o.u = float4(u.x, 16. * (u.y - _C2.x / TWO_PI), y, 0.); o.ws = float3(0., y, 0.); o.ws.xz = AxeTor(y) + s * RayonTor(u.x) * _C1.x * (1. + .10 * LIRE(float3(o.u.y * .5, y * .5, _Graine), 0).x);
                }
                o.cs = TransformWorldToHClip(o.ws * _SortT); return o;
            }
            float4 frag(V i) : SV_Target
            {
                float3 c = _WorldSpaceCameraPos / _SortT, v = normalize(i.ws - c); float t = _Time.y, h = i.u.x, y = i.u.z, bord = Fondre(i.cs, .35 * _SortT) * Lis(i.cs.w / _SortT, 1.4, 4.);
                [branch] if (_Tete > .5)
                {
                    float age = i.u.y; float3 q = i.ws * float3(1.7, .95, 1.7) - float3(0, t * 3.4, 0) + _Graine; q += LIRE(q * .9, 0).xyz * .55; float n = Lin(Bruit(q, 1.3, 3, .60), .28, .72), fil = Lin(Bruit(q * float3(3.6, 1.1, 3.6), 1.5, 3, .62), .30, .70);
                    float d = n * .95 + fil * .45 + .22 - h * 1.35 - age * age * .95 - .5 * (1. - Lis(h + (fil - .5) * .10, 0., .13)) - (1. - _Force) * 1.25, T = saturate(.14 + d * .70), a = Lis(d, 0., .24) * bord * (1. - Lis(age, .82, 1.)); { float so, ouvert, ombre; Ouvrir(c, v, _OrcVue.w, so, ouvert, ombre); a *= 1. - .80 * ouvert * (1. - Lis(distance(i.ws, c), so - 1.2, so + .4)); }
                    return float4(Pal(T) * (.42 + T * T * 1.6) * a, a * .60);
                }
                // threads: where a field stretched along the turn crosses zero. Hot where the ropes are thick, out everywhere else: the smoke must stay dark between them
                // everything is read in the frame of the spiral, 7.6 m per turn: tr across the threads, y along them. Read across it, the same noise stacked chevrons in upright columns
                float a16 = i.u.y, tr = y * 4.2 + 2. * a16; float3 w = LIRE(float3(a16, tr * .5, _Graine + t * .25), 0).xyz, W = LIRE(float3(y * .22 + _Graine, tr * .5, t * .15), 0).xyz; float3 q1 = float3(y * .55 + w.y * .6, tr + w.x * 1.1, _Graine + w.z * .5), q2 = float3(y * .9 + w.z * .9, tr * 2. + w.y * 1.9 + 4., _Graine + 5.);
                float n1 = LIRE(q1, Niveau(q1)).x, n2 = LIRE(q2, Niveau(q2)).y, l1 = lerp(.035, .18, Lis(w.z, -.35, .50)), p1 = fwidth(n1), p2 = fwidth(n2), L1 = sqrt(l1 * l1 + 5. * p1 * p1), L2 = sqrt(.0049 + 5. * p2 * p2), f1 = exp(-n1 * n1 / (L1 * L1)) * l1 / L1, f2 = exp(-n2 * n2 / (L2 * L2)) * .07 / L2,      // never thinner than a pixel, with the same light: no dotted lines
                    masse = Lis(W.x * 1.1 + .45 * w.y + .20 * n1, -.02, .50);
                float T = (f1 * (.16 + .92 * masse) + f2 * .55 * masse + .20 * masse) * lerp(1.10, .42, h) * _Chaleur - (1. - _Force) * .8 - _TorVent.w * (.9 + 1.4 * w.y); T = saturate(T);
                float so, ouvert, ombre; Ouvrir(c, v, _OrcVue.w, so, ouvert, ombre); float av = 1. - Lis(distance(i.ws, c), so - 1.2, so + .4), face = abs(dot(normalize(cross(ddx(i.ws), ddy(i.ws))), v)), k = bord * Lis(face, .04, .32) * Lis(y, .0, .55) * (1. - Lis(h, .70, 1.)) * (1. - ouvert * av) * (1. - .90 * ombre * (1. - av));
                return float4(Pal(.18 + .62 * T) * (T * .22 + T * T * 2.3) * k, saturate(T * .30 + masse * .10) * k);
            }
            ENDHLSL
        }
    }
}
