"""capture.py out_dir [names,...] : same poses, same cameras, light of the game (the two shadowless lights turn with the camera, as in Arene). Edit mode only, the scene is left untouched."""
import sys, pathlib
sys.path.insert(0, '/Users/christian/.claude/projects/-Users-christian-Documents-repo-unity-blademaster/memory/outils'); from direct import code
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); choix = sys.argv[2] if len(sys.argv) > 2 else ''
# name, clip, time (s), azimuth (0 = in front, 90 = its left), elevation, target (bone or height), offset up, distance, fov, w, h
V = [('tour_%02d' % i, 'Repos', 0, i*15, 6, 'z', 1.15, 6.6, 27, 900, 1000) for i in range(24)] + [
 ('visage_face', 'Repos', 0, 12, 0, 'head', .07, 1.55, 24, 1200, 1200), ('visage_34', 'Repos', 0, -30, -4, 'head', .07, 1.55, 24, 1200, 1200), ('visage_profil', 'Repos', 0, 100, 0, 'head', .07, 1.7, 26, 1200, 1200),
 ('buste', 'Repos', 0, 10, 4, 'spine_03', .10, 2.5, 28, 1200, 1100), ('dos', 'Repos', 0, 178, 8, 'spine_03', .15, 2.9, 28, 1200, 1100), ('epauliere', 'Repos', 0, -62, 12, 'R_arm_upper', .05, 2.0, 28, 1200, 1100),
 ('taille', 'Repos', 0, 8, 2, 'pelvis', -.02, 2.7, 28, 1200, 1100), ('taille_dos', 'Repos', 0, 172, 6, 'pelvis', -.05, 2.7, 28, 1200, 1100), ('jambes', 'Repos', 0, 14, 6, 'z', .42, 2.9, 26, 1200, 1100), ('pieds', 'Repos', 0, 38, 24, 'z', .12, 2.3, 26, 1200, 900),
 ('main_g', 'Repos', 0, 5, 4, 'L_hand', 0, 1.35, 26, 1100, 1100), ('main_d', 'Repos', 0, -20, 6, 'R_hand', .05, 1.5, 28, 1100, 1100), ('brassard_g', 'Repos', 0, 75, 10, 'L_arm_lower', -.05, 1.7, 28, 1100, 1100), ('sabre', 'Repos', 0, -78, 14, 'lame', 0, 3.4, 40, 1600, 900), ('manche', 'Repos', 0, -48, 8, 'R_hand', 0, 1.9, 30, 1300, 1000),
 ('macro_cuir', 'Repos', 0, 12, 4, 'spine_03', -.02, .95, 26, 1200, 1000), ('macro_tissu', 'Repos', 0, 4, 0, 'pelvis', .10, 1.0, 26, 1200, 1000), ('macro_metal', 'Repos', 0, -62, 12, 'R_arm_upper', .02, 1.0, 26, 1200, 1000), ('macro_brassard', 'Repos', 0, 75, 8, 'L_arm_lower', -.04, .95, 26, 1200, 1000), ('macro_lame', 'Repos', 0, -78, 10, 'lame', 0, 1.35, 30, 1200, 1000), ('macro_or', 'Repos', 0, -48, 10, 'R_hand', -.06, .85, 26, 1200, 1000), ('macro_botte', 'Repos', 0, 30, 14, 'z', .16, 1.7, 22, 1200, 1000), ('macro_queue', 'Repos', 0, 125, 4, 'head', .36, 1.9, 28, 1200, 1000), ('macro_barbe', 'Repos', 0, 14, -2, 'head', -.12, .8, 24, 1200, 1000), ('macro_jupe', 'Repos', 0, -38, 2, 'pelvis', -.22, 1.3, 26, 1200, 1000),
 ('ruban', 'Repos', 0, -22, 8, 'R_skirt_front_01', .02, 2.3, 30, 1600, 900), ('hero', 'Repos', 0, -23, -8, 'z', 1.18, 4.3, 34, 960, 1200),
 ('jeu', 'Repos', 0, 180, 16, 'z', 1.45, 5.2, 50, 1600, 900), ('jeu_face', 'Repos', 0, 28, 14, 'z', 1.45, 4.6, 50, 1600, 900), ('course', 'Course', .15, 75, 5, 'z', 1.15, 6.2, 34, 1300, 1000), ('course_dos', 'Course', .42, 160, 10, 'z', 1.15, 6.2, 34, 1300, 1000), ('marche', 'Marche', .3, -40, 5, 'z', 1.15, 6.2, 34, 1300, 1000), ('coup1', 'Combo', .30, 30, 6, 'z', 1.2, 7.4, 36, 1300, 1000), ('coup3', 'Combo', 1.55, 40, 4, 'z', 1.6, 8.6, 40, 1300, 1100)]
if choix: V = [v for v in V if any(v[0].startswith(c) for c in choix.split(','))]
V = V[:1]+V                                                       # warm-up: fresh textures are not on the GPU for the very first frame
liste = ','.join('new object[]{"%s","%s",%sf,%sf,%sf,"%s",%sf,%sf,%sf,%d,%d}' % v for v in V)
C = '''
if (EditorApplication.isPlaying) return "PLAY";
var o = GameObject.FindWithTag("Player"); var an = o.GetComponentInChildren<Animator>(); var main = Camera.main; var os = o.GetComponentsInChildren<Transform>(); System.Func<string, Transform> B = n => os.First(t => t.name == n);
var clips = AssetDatabase.LoadAllAssetsAtPath("Assets/Orc/Modele/Orc.fbx").OfType<AnimationClip>().Where(k => !k.name.StartsWith("__")).ToDictionary(k => k.name);
var caches = new List<GameObject>(); foreach (var n in new[]{"Mannequins"}) { var x = GameObject.Find(n); if (x) { x.SetActive(false); caches.Add(x); } }
var aura = o.GetComponentsInChildren<SkinnedMeshRenderer>().First(rr => rr.name.StartsWith("FX_Lame_Aura")); bool auraOn = aura.enabled; aura.enabled = false;
var g = new GameObject("tmp_capture") { hideFlags = HideFlags.HideAndDontSave }; var c = g.AddComponent<Camera>(); c.CopyFrom(main); c.enabled = false; UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(c).renderPostProcessing = true; c.nearClipPlane = .05f;
var pts = UnityEngine.Object.FindObjectsByType<Light>(FindObjectsSortMode.None).Where(l => l.enabled && l.type == LightType.Point).ToArray(); foreach (var l in pts) l.enabled = false;
var peaux = o.GetComponentsInChildren<SkinnedMeshRenderer>().Where(x => x != aura).ToArray(); var moules = new List<GameObject>(); foreach (var s in peaux) { var x = new GameObject("tmp_moule") { hideFlags = HideFlags.HideAndDontSave }; x.AddComponent<MeshFilter>().sharedMesh = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; x.AddComponent<MeshRenderer>().sharedMaterial = s.sharedMaterial; moules.Add(x); s.forceRenderingOff = true; }   // skinning runs once per editor frame: each pose is baked instead
var L = UnityEngine.Object.FindObjectsByType<Light>(FindObjectsSortMode.None).Where(l => l.type == LightType.Directional && l.shadows == LightShadows.None).ToArray(); var q0 = L.Select(l => l.transform.rotation).ToArray(); var ar = UnityEngine.Object.FindFirstObjectByType<Arene>(); float ref0 = Quaternion.LookRotation(-ar.recul).eulerAngles.y; var ancien = RenderTexture.active; string r = "ok";
Shader.SetGlobalFloat("_BrumeForce", 1); Shader.SetGlobalVector("_ChocEcran", Vector4.zero); Vector4 vue = o.transform.position + Vector3.up * 1.2f; vue.w = 1; Shader.SetGlobalVector("_OrcVue", vue);
AnimationMode.StartAnimationMode();
try {
 foreach (var v in new object[][]{ LISTE }) {
  AnimationMode.BeginSampling(); AnimationMode.SampleAnimationClip(an.gameObject, clips[(string)v[1]], (float)v[2]); AnimationMode.EndSampling();
  for (int i = 0; i < peaux.Length; i++) { var mf = moules[i].GetComponent<MeshFilter>(); peaux[i].BakeMesh(mf.sharedMesh, true); mf.sharedMesh.RecalculateBounds(); moules[i].transform.SetPositionAndRotation(peaux[i].transform.position, peaux[i].transform.rotation); moules[i].transform.localScale = peaux[i].transform.lossyScale; }
  float az = (float)v[3], el = (float)v[4]; string cible = (string)v[5]; Vector3 p = cible == "z" ? new Vector3(B("pelvis").position.x, 0, B("pelvis").position.z) : cible == "lame" ? B("R_hand").position : B(cible).position;
  if (cible == "lame") p = moules[Array.FindIndex(peaux, x => x.name.StartsWith("Orc_Sabre"))].GetComponent<MeshRenderer>().bounds.center;
  p += Vector3.up * (float)v[6]; var q = Quaternion.Euler(el, o.transform.eulerAngles.y + 180 - az, 0); c.transform.SetPositionAndRotation(p - q * Vector3.forward * (float)v[7], q);
  for (int i = 0; i < L.Length; i++) L[i].transform.rotation = Quaternion.AngleAxis(Mathf.DeltaAngle(ref0, q.eulerAngles.y), Vector3.up) * q0[i];
  int w = (int)v[9], h = (int)v[10]; var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 8 }; c.targetTexture = rt; c.fieldOfView = (float)v[8]; c.aspect = (float)w / h; c.Render();
  RenderTexture.active = rt; var t = new Texture2D(w, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, w, h), 0, 0); System.IO.File.WriteAllBytes("OUT/" + v[0] + ".png", t.EncodeToPNG()); c.targetTexture = null; RenderTexture.active = ancien; UnityEngine.Object.DestroyImmediate(t); UnityEngine.Object.DestroyImmediate(rt); }
} catch (System.Exception e) { r = e.ToString(); } finally { AnimationMode.StopAnimationMode(); foreach (var s in peaux) s.forceRenderingOff = false; foreach (var x in moules) { UnityEngine.Object.DestroyImmediate(x.GetComponent<MeshFilter>().sharedMesh); UnityEngine.Object.DestroyImmediate(x); } foreach (var l in pts) l.enabled = true; for (int i = 0; i < L.Length; i++) L[i].transform.rotation = q0[i]; foreach (var x in caches) x.SetActive(true); aura.enabled = auraOn; UnityEngine.Object.DestroyImmediate(g); }
return r + " dirty=" + UnityEngine.SceneManagement.SceneManager.GetActiveScene().isDirty;
'''.replace('LISTE', liste).replace('OUT', str(out))
print(code(C, delai=400)[:1500])
