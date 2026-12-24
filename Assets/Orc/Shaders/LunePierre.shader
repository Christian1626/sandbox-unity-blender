// Moon of the beam: a globe of real rock. Its plates are torn out of the floor, fly in, fit together, let the light through their cracks, open in front when the beam leaves, and fall back as stones. Mesh: Globe.cs. Everything follows _Temps, set by Rayon.cs.
// _Globe, the real Moon (NASA, CGI Moon Kit): R rock, G B slope east and north, A height.
Shader "Orc/LunePierre"
{
    Properties { [NoScaleOffset] _Bruit ("Bruit", 3D) = "" {}  [NoScaleOffset] _Globe ("Globe", 2D) = "grey" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" }
        Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #include "Ciel.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "OrcLumiere.hlsl"
        TEXTURE2D(_Globe); SAMPLER(sampler_Globe); float4 _Depart, _Axe, _Etat; float _Temps;                   // centre and radius; direction of the beam; x: power of the beam
        static const float TIRE = .62, LACHE = 2.80, G_ = 9.;
        static const float3 LILAS = float3(.46, .43, 1.), ARGENT = float3(.80, .79, 1.);
        float Fil(float x, float l) { return l / (abs(x) + l); }
        struct A { float3 pos : POSITION; float3 n : NORMAL; float4 u0 : TEXCOORD0; float4 u1 : TEXCOORD1; float2 u2 : TEXCOORD2; };
        struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float4 dir : TEXCOORD1; float3 n : TEXCOORD2; float3 boule : TEXCOORD3; nointerpolation float4 q : TEXCOORD4; float3 genre : TEXCOORD5; };
        float4 Tour(float3 k, float a) { float s, c; sincos(a * .5, s, c); return float4(k * s, c); }
        float4 Puis(float4 a, float4 b) { return float4(b.w * a.xyz + a.w * b.xyz + cross(b.xyz, a.xyz), b.w * a.w - dot(b.xyz, a.xyz)); }                 // a, then b
        float3 Va(float4 q, float3 v) { float3 t = 2. * cross(q.xyz, v); return v + q.w * t + cross(q.xyz, t); }
        float4 Hasard(float x) { return frac(sin(float4(x, x + .37, x + .71, x + 1.13) * float4(127.1, 311.7, 174.7, 269.5)) * 43758.5453); }
        float2 Carte(float3 d) { d = Va(float4(-.1650, .0868, .0147, .9824), normalize(d)); return float2(atan2(d.x, -d.z) / TWO_PI + .5, asin(clamp(d.y, -1., 1.)) / PI + .5); }     // she sees the seas above and the southern craters below
        /// Rotation that takes the rest globe to the world: +z along the beam.
        float4 Pose(float roule) { float3 d = _Axe.xyz; float lacet = atan2(d.x, d.z), pique = -asin(clamp(d.y, -1., 1.)); return Puis(Puis(Tour(float3(0, 0, 1), roule), Tour(float3(1, 0, 0), pique)), Tour(float3(0, 1, 0), lacet)); }
        V Sommet(A i)
        {
            V o; float R = _Depart.w, T = _Temps, genre = i.u2.y, creux = max(i.u2.x, 0.), e = 1.; float4 h = Hasard(i.u0.w * 17.3 + 1.7), k = Hasard(i.u0.w * 5.1 + 9.2); float3 c = i.u0.xyz, d0 = normalize(c + 1e-5), C = _Depart.xyz, p = i.pos - c;
            float tv = min(T, LACHE), roule = tv < TIRE ? 2.6 * (TIRE - tv) * (TIRE - tv) * 4. : -.30 * (tv - TIRE); float4 q = Pose(roule), vrille = float4(0, 0, 0, 1); float3 w; float tf = LACHE + .30 * h.y;
            if (genre > .5 && genre < 1.5)                                               // the core: an ember, then a ball of light held by the plates
            {
                e = lerp(.10, .70, Lis(T, .12, .56)) * (1. + .10 * exp(-max(T - TIRE, 0.) * 8.) * step(TIRE, T) + .012 * sin(T * 53.)) * (1. - Lis(T, LACHE - .02, LACHE + .16)); w = 0.;
            }
            else
            {
                if (genre < .5) p += i.u1.xyz * ((SAMPLE_TEXTURE2D_LOD(_Globe, sampler_Globe, Carte(i.u1.xyz), 1.).a - .5) * .19 - .016 * (1. - Lis(i.u1.w, 0., .035))) * (1. - creux);        // relief that changes the outline, worn edges
                if (genre < .5)
                {
                    float choc = max(T - TIRE, 0.), jeu = T < TIRE ? .012 - .022 * Lis(T, .52, TIRE) : .012 + .095 * exp(-choc * 6.) * saturate(choc * 40.) + .020 * Lis(choc, .1, .5) + .026 * Lis(choc, .4, 2.1) + .005 * sin(T * 71. + h.x * 40.);
                    w = c * (1. + jeu * (.6 + .9 * h.w) + (k.w - .5) * .030); vrille = Tour(normalize(k.xyz - .5), (jeu - .012) * (h.z - .5) * 3.2);
                    // in front of the beam nothing can stay: thrown out with it
                    float devant = step(.79, d0.z) * step(TIRE, T); w += devant * (float3(0, 0, 1) * 24. * choc + float3(d0.xy, 0) * 7. * choc); e *= 1. - devant * Lis(choc, .04, .26); vrille = devant > 0. ? Tour(normalize(k.xyz - .5), choc * 14.) : vrille;
                }
                else                                                                     // chips in orbit, each on its own circle
                {
                    float3 axe = normalize(lerp(float3(0, 0, 1), k.xyz - .5, .75)); w = Va(Tour(axe, tv * lerp(.8, 2.4, h.x) + h.y * 6.28), c) * (1. + .16 * exp(-max(tv - TIRE, 0.) * 3.) * step(TIRE, tv)); vrille = Tour(normalize(h.xyz - .5), T * 3. * (k.x + .3)); e *= Lis(T, .12 + .4 * h.z, .40 + .4 * h.z);
                }
            }
            q = Puis(vrille, q); w = Va(Pose(roule), w) * R;
            if (genre < .5 && T < TIRE)                                                  // torn out of the floor, drawn faster and faster, they snap into place
            {
                float arrive = lerp(.34, .57, saturate(.70 * h.x + .30 * (d0.y * .5 + .5))), s = saturate((T - arrive + .32) / .32), a = pow(s, 2.3); float2 au = float2(cos(h.y * 6.28), sin(h.y * 6.28)) * lerp(.9, 2.3, h.z); float3 sol = float3(au.x, _SolY - C.y - .22, au.y);
                w = lerp(sol, w, a) + float3(0, .40 * k.x * sin(PI * a), 0); w = lerp(w, Va(Tour(float3(0, 1, 0), 1.2), w), 1. - a); q = Puis(q, Tour(normalize(h.zxy - .5), (1. - a) * 5.)); e *= Lis(s, 0., .22) * lerp(.75, 1., a);
            }
            if (T > tf && (genre < .5 || genre > 1.5))                                   // the light goes, the stones fall, bounce once and sink
            {
                float u = T - tf, y0 = max(C.y + w.y - _SolY - .07 * R, .01); float3 v = normalize(w) * lerp(.4, 1.9, h.z) + float3(0, .9 * h.x, 0); float th = (v.y + sqrt(v.y * v.y + 2. * G_ * y0)) / G_, a = min(u, th), r = max(u - th, 0.), vb = (G_ * th - v.y) * .26;
                float y = r > 0. ? max(0., vb * r - .5 * G_ * r * r) : y0 + v.y * a - .5 * G_ * a * a; w = float3(w.xz + v.xz * a + v.xz * .4 * (1. - exp(-r * 4.)) / 4., 0).xzy; w.y = y + _SolY + .07 * R - C.y; q = Puis(q, Tour(normalize(h.yzx - .5), 2.6 * a + .7 * (1. - exp(-r * 5.))));
                float part = Lis(T, LACHE + 1.5 + h.w * .9, LACHE + 2.4 + h.w * .9); w.y -= .35 * part; e *= 1. - part;
            }
            o.boule = Va(q, i.pos); o.ws = C + w + Va(q, p) * R * e; o.n = Va(q, i.n); o.q = q; o.dir = i.u1; o.genre = float3(i.u2.x, genre, k.y); o.cs = TransformWorldToHClip(o.ws); return o;
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment frag
            float4 frag(V i) : SV_Target
            {
                float3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n), D = _Axe.xyz, haut = float3(0, 1, 0), cote = normalize(cross(haut, D)); float T = _Temps, tir = _Etat.x, loin = distance(i.ws, _WorldSpaceCameraPos);
                float forme = Lis(T, .18, .55) * (1. - Lis(T, LACHE, LACHE + .5)), feu = .55 * forme + 1.05 * tir + .6 * step(LACHE, T) * (1. - Lis(T, LACHE, LACHE + .9));      // light behind the plates, embers at the end
                if (i.genre.y > .5 && i.genre.y < 1.5)
                {
                    float4 b = LIRE(i.dir.xyz * 2.2 + float3(0, 0, -T * 2.6), 0), b2 = LIRE(i.dir.xyz * 6. + float3(0, T * 2., -T * 4.), 0); float nv = abs(dot(n, v)), nerf = Fil(b.x + .45 * b2.y, .035); return float4(Doux(lerp(LILAS * .55, ARGENT, saturate(pow(nv, 1.6) + .5 * b2.z)) * (.55 + .70 * feu) * (.70 + .6 * b.y) + ARGENT * nerf * .9), 1.);
                }
                n = dot(n, v) < 0. ? -n : n; float3 rond = n; float peau = step(i.genre.x, -.5), roc, abri = 1.;
                if (peau > .5)
                {
                    float3 d = normalize(i.dir.xyz), dT = Va(float4(-.1650, .0868, .0147, .9824), d), est = normalize(cross(dT, float3(0, 1, 0))), nord = cross(est, dT); float lod = max(0., log2(loin * .0011 / (_Depart.w * .0031)) + .35); float4 g = SAMPLE_TEXTURE2D_LOD(_Globe, sampler_Globe, Carte(d), lod);
                    float2 s = clamp(g.gb * 2. - 1., -.96, .96); s = .5 * log((1. + s) / (1. - s)) / 2.; float4 fin = LIRE(d * 34., max(0., log2(loin * .10)));
                    float3 r = dT - (est * s.x + nord * s.y) * 1.5 + fin.xyz * .16 * saturate(1.3 - lod * .5); r = Va(float4(.1650, -.0868, -.0147, .9824), normalize(r)); rond = normalize(Va(i.q, d)); n = Va(i.q, r); roc = pow(g.r, 1.5) * 1.42 * (1. + .22 * fin.w);
                }
                else { float4 g1 = LIRE(i.dir.xyz * 7. + i.genre.x * 3., 0), g2 = LIRE((i.dir.xyz + i.genre.x * .3) * 30., 1.); n = normalize(n + (g1.xyz * .55 + g2.xyz * .45)); roc = .42 + .30 * g1.w + .25 * g2.w; abri = lerp(1., .45, saturate(i.genre.x)); if (i.genre.y > 1.5) abri = 1.; }
                // moonlight from above, on her left, grazing the side she sees: craters throw their shade and one side stays in the dark, that is what makes it round
                float3 cle = normalize(haut * .66 - cote * .84 - D * .24); float nl = dot(n, cle), jour = saturate(nl * 1.15 + .02) * Lis(dot(rond, cle), -.34, .16), nv = saturate(dot(rond, v));
                float3 teinte = lerp(float3(.52, .53, .66), float3(1., .98, 1.), saturate(roc * 1.2)) * roc; float3 c = teinte * (jour * 1.22 + Ambiance(n) * 1.15) * abri;
                // the beam is on the other side: it wraps the outline
                float contre = Lis(dot(rond, D), -.42, .55) * pow(1. - nv, 1.6); c += (teinte * .8 + .2) * lerp(LILAS, ARGENT, .35) * contre * (.10 * forme + 1.5 * tir) * saturate(.55 + dot(n, D) * .9);
                c += teinte * LILAS * saturate(dot(n, D) * .75 + .22) * abri * (.10 * forme + .85 * tir);                                    // and reaches the dark side
                // light in the cracks, uneven, stronger as one looks deeper
                if (peau > .5) { float4 b = LIRE(i.dir.xyz * 3.2 + float3(0, T * .5, 0), 0); float x = i.dir.w, inegal = lerp(.12, 1.15, Lis(b.x + .5 * b.y, -.28, .34)), px = loin * .0011 / _Depart.w; c *= lerp(1., .50, Gauss(x, .030)); float cheveu = Gauss(b.z + .35 * LIRE(i.dir.xyz * 11., 0).x, .022 + px * 2.) * exp(-x / .09) * Lis(b.w, -.1, .3); c *= 1. - .55 * cheveu; c += LILAS * cheveu * inegal * feu * .8;      // hair cracks branch off
                    c += (ARGENT * Gauss(x, .007 + px) * .95 + LILAS * exp(-x / .030) * .42 + LILAS * exp(-x / .10) * .10) * inegal * feu; }
                else if (i.genre.y < .5) c += lerp(LILAS * .55, ARGENT, saturate(i.genre.x * 1.2)) * (.18 + 1.15 * i.genre.x * i.genre.x) * feu * (.6 + roc);
                return float4(Doux(c), 1.);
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
                o.cs = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.ws, normalize(o.n), l))); return o;
            }
            float4 fs(V i) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode" = "DepthOnly" }  ColorMask R
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment fd
            float4 fd(V i) : SV_Target { return i.cs.z; }
            ENDHLSL
        }
    }
}
