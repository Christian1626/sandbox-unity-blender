// The dragged blade. _Poudre 0: groove left on the floor, uv = (time of birth, side, strength): white hot, then red, then a dark scratch that fades. _Poudre 1: soft puff of stone dust.
Shader "Orc/Traine"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {} _Poudre ("Poudre", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha  ZWrite Off  Cull Off  Offset -1, -1
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Ciel.hlsl"
            float _Poudre; float4 _BrumeTraine;
            struct V { float4 cs : SV_POSITION; float4 c : COLOR; float4 u : TEXCOORD0; float3 ws : TEXCOORD1; };
            V vert(float4 p : POSITION, float4 c : COLOR, float4 u : TEXCOORD0) { V o; o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); o.c = c; o.u = _Poudre > .5 ? u * 2. - 1. : u; return o; }
            float4 frag(V i) : SV_Target
            {
                if (_Poudre > .5)
                {
                    float r = length(i.u.xy); float4 n = LIRE(float3(i.ws.xy * .55 + i.c.a, i.ws.z * .55 + _Time.y * .05), 0), m = LIRE(i.ws * 1.7 + n.xyz * .8, 0); float a = i.c.a * Lis(1. - r + n.x * .55 + m.y * .35, .05, .85) * Lis(i.ws.y, -.02, .28);
                    float3 w = i.ws - _BrumeTraine.xyz; return float4((i.c.rgb * (.75 + .6 * m.x) + Pal(.42) * _BrumeTraine.w * 3. / (.12 + dot(w, w) * 2.5 / (_OrcT * _OrcT))) * a, a);   // lit from below by the sparks
                }
                float v = i.u.y, n = LIRE(float3(i.ws.xz * 1.3, .3), 0).x, m = LIRE(float3(i.ws.xz * 5., .7), 0).y, s = LIRE(float3(v * .8 + .1, i.ws.xz * .10), 0).z + .5 * LIRE(float3(v * 2.3, i.ws.xz * .16), 0).w;   // streaks run along the groove
                float age = _Time.y - i.u.x, f = i.u.z, bord = 1. - Lis(abs(v) + n * .5 + m * .3, .45, .8), h = f * exp(-age * (2.6 + 2. * n)), coeur = exp(-v * v * 13.), braise = h * h * (coeur * (1. + 1.8 * s) + .6 * bord * Lis(m + s, .1, .7));
                return float4(Pal(saturate(.40 + .55 * h * coeur)) * max(braise, 0.) * 4.5, .85 * saturate(f * 1.6) * (1. - Lis(age, 1.4, 4.4)) * bord * saturate(.55 + 1.3 * s));
            }
            ENDHLSL
        }
    }
}
