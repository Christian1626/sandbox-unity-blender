// Writes the marks of feet and of the blade into the picture kept by Traces.cs. The picture wraps around: a texel holds the place of the ground nearest to the orc, and is wiped when that place changes.
Shader "Hidden/Orc/Traces"
{
    Properties { _MainTex ("", 2D) = "black" {} }
    SubShader
    {
        Pass
        {
            ZTest Always  ZWrite Off  Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            Texture2D _MainTex; SamplerState sampler_PointClamp; float4x4 unity_ObjectToWorld, unity_MatrixVP;
            float4 _Centres, _Ou[16], _Force[16]; float _Cote, _Oubli; int _N;          // centre of the picture now (x, z) and at the last writing; both ends of each mark; its half width, its depth
            struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(float4 p : POSITION, float2 uv : TEXCOORD0) { V o; o.cs = mul(unity_MatrixVP, mul(unity_ObjectToWorld, float4(p.xyz, 1.))); o.uv = uv; return o; }
            float4 frag(V i) : SV_Target
            {
                float2 u = i.uv * _Cote, p = u + _Cote * round((_Centres.xy - u) / _Cote), q = u + _Cote * round((_Centres.zw - u) / _Cote); float x = all(abs(p - q) < .01) ? max(_MainTex.SampleLevel(sampler_PointClamp, i.uv, 0).r - _Oubli, 0.) : 0.;
                [loop] for (int k = 0; k < _N; k++) { float2 a = p - _Ou[k].xy, b = _Ou[k].zw - _Ou[k].xy; float d = length(a - b * saturate(dot(a, b) / max(dot(b, b), 1e-5))) / _Force[k].x; x = max(x, _Force[k].y * (1. - smoothstep(.55, 1., d))); }
                return x;
            }
            ENDHLSL
        }
    }
}
