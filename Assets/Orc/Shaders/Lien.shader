// Golden thread that ties the monsters together: a ribbon turned to the camera, see Lien.cs. uv = (metres from the hand, side from -1 to 1, strength, half width). Three strands braided around a core, light that runs along them, a few hairs around: never a plain gradient.
Shader "Orc/Lien"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  _T ("Temps du fil, a l'envers quand il tire", Float) = 0  _C1 ("Coupe qui court : deux places en metres, force", Vector) = (0,0,0,0) }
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
            struct V { float4 cs : SV_POSITION; float4 u : TEXCOORD0; };
            V vert(float4 p : POSITION, float3 n : NORMAL, float4 u : TEXCOORD0) { V o; float3 x = cross(n, _WorldSpaceCameraPos - p.xyz); o.u = float4(u.x, u.y * u.w, u.zw); o.cs = TransformWorldToHClip(p.xyz + x / max(length(x), 1e-5) * (o.u.y * _SortT)); return o; }
            float4 frag(V i) : SV_Target
            {
                float m = i.u.x, s = i.u.y, f = i.u.z, px = fwidth(s), bord = 1. - Lis(abs(s) / max(i.u.w, 1e-4), .6, 1.); float3 g = LIRE(float3(m * 2.1 - _T * 9., 3., _T * 1.7), 0).xyz;
                float onde = _C1.z * (Gauss(m - _C1.x, .55) + Gauss(m - _C1.y, .55)), court = pow(.5 + .5 * sin(m * 1.9 - _T * 21. + g.x), 8.), c = 0., l = max(.0075, px * .75), vif = .55 + 1.1 * court + 2.5 * onde;
                for (int k = 0; k < 3; k++) { float a = m * 8.5 - _T * 16. + k * 2.094, y = (.040 + .030 * g.y + .05 * onde) * sin(a); c += Gauss(s - y, l) * (.50 + .42 * cos(a)); }       // the strands go behind the core and come back in front
                c += Gauss(s + g.x * .012, l * 1.5) * 1.15; float poil = Lin(LIRE(float3(m * 1.5 - _T * 5., s * 34., _T * 2.), 0).x, .12, .55) * exp(-s * s * 190.) * .55, halo = exp(-abs(s) * 17.) * (.13 + .10 * g.z);
                float x = (c + poil) * vif + halo * vif; x *= f * bord; return float4(PalOr(saturate(.34 + .36 * x)) * x * 1.5, saturate(c * f * .5));
            }
            ENDHLSL
        }
    }
}
