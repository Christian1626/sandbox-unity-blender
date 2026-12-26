// The loading picture: _MainTex is the view with nothing ready, _Plein the same view with all ready, _Seuil when each point changes, for which share of the work. See Chargement.cs.
Shader "Orc/Chargement"
{
    Properties { _MainTex("Vide", 2D) = "black" {} _Plein("Plein", 2D) = "black" {} _Seuil("Seuil", 2D) = "black" {} _Bord("Bord", Color) = (.8, .9, 1, 1) }
    SubShader
    {
        Tags { "Queue" = "Overlay" } Cull Off ZWrite Off ZTest Always Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex, _Plein, _Seuil; float _Part, _Voile; float4 _Bord;
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(appdata_img i) { V o; o.p = UnityObjectToClipPos(i.vertex); o.uv = i.texcoord; return o; }
            float4 frag(V i) : SV_Target
            {
                // s: R when, G how softly, B where the moving edge glows
                float3 s = tex2D(_Seuil, i.uv).rgb; float a = smoothstep(s.r - s.g, s.r + s.g, _Part), d = (_Part - s.r) / .006;
                return float4(lerp(tex2D(_MainTex, i.uv).rgb, tex2D(_Plein, i.uv).rgb, a) + exp(-d * d) * s.b * _Bord.rgb, _Voile);
            }
            ENDHLSL
        }
    }
}
