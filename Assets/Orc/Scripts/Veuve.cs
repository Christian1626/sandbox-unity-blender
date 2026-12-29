using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

/// The second hero, on trial. While she is out she stands in for the orc: his keys, his camera, his collisions and his monsters, her own body, clips and spell. Key V.
public class Veuve : MonoBehaviour
{
    public Animator animator; public AnimationClip repos, marche, course, lancer; public Rayon rayon; public SkinnedMeshRenderer[] peaux;
    const float LIBRE = 2.98f;                                                                       // walking away cuts the end of the gesture short
    PlayableGraph graphe; AnimationMixerPlayable melange; readonly AnimationClipPlayable[] clips = new AnimationClipPlayable[4]; float phase, tRepos, poids, t = 9; Transform mainG, mainD; static Veuve elle;
    /// Rooted by her spell, which no blow can break.
    public bool Incante => t < LIBRE; public Transform MainG => mainG; public Transform MainD => mainD;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Vider() => elle = null;
    /// Loads her behind the scenes and draws her and the whole spell in a tiny picture: nothing freezes later.
    public static void Preparer(Orc orc, Camera cam)
    {
        elle = Instantiate(Resources.Load<Veuve>("Veuve"), orc.transform); elle.transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity); elle.Poser(0, 0); elle.rayon.Preparer(elle, cam); elle.gameObject.SetActive(false);
    }
    /// Splinters of bark, also for the orc: see Partie.Eclats.
    public static ParticleSystem Echardes => elle.rayon.echardes; public static ParticleSystem Poudre => elle.rayon.poudre; public static ParticleSystem Pierres => elle.rayon.pierres;
    /// Swaps the two heroes on the spot.
    public static void Basculer(Orc orc)
    {
        if (!elle || elle.Incante) return; bool la = !orc.veuve; orc.veuve = la ? elle : null; elle.gameObject.SetActive(la); orc.animator.gameObject.SetActive(!la); foreach (var x in FindObjectsByType<Traine>(FindObjectsInactive.Include)) { x.enabled = !la; x.lampe.enabled = false; foreach (var p in x.GetComponentsInChildren<ParticleSystem>()) p.Clear(); }
        if (la) elle.Poser(0, 0);
    }
    void Awake()
    {
        graphe = PlayableGraph.Create("Veuve"); graphe.SetTimeUpdateMode(DirectorUpdateMode.Manual); melange = AnimationMixerPlayable.Create(graphe, 4); var L = new[] { repos, marche, course, lancer };
        for (int i = 0; i < 4; i++) { clips[i] = AnimationClipPlayable.Create(graphe, L[i]); clips[i].SetApplyFootIK(false); graphe.Connect(clips[i], 0, melange, i); } AnimationPlayableOutput.Create(graphe, "Corps", animator).SetSourcePlayable(melange); graphe.Play();
        var os = GetComponentsInChildren<Transform>(); mainG = System.Array.Find(os, x => x.name == "L_middle_01"); mainD = System.Array.Find(os, x => x.name == "R_middle_01");
    }
    void OnDestroy() { if (graphe.IsValid()) graphe.Destroy(); }
    public void Lancer() { if (Incante || !rayon.Pret) return; t = 0; rayon.Lancer(); }
    /// vitesse in metres per second, negative backwards. Her strides were made for the speeds of the orc.
    public void Poser(float dt, float vitesse)
    {
        float m = Mathf.Clamp01(Mathf.Abs(vitesse) / Orc.I.vMarche), c = Mathf.InverseLerp(Orc.I.vMarche, Orc.I.vCourse, vitesse); t += dt; tRepos += dt; phase = m < .01f ? 0 : Mathf.Repeat(phase + dt * Mathf.Sign(vitesse) * Mathf.Lerp(m / marche.length, 1 / course.length, c), 1);
        poids = Mathf.MoveTowards(poids, t < (vitesse != 0 ? LIBRE : lancer.length) ? 1 : 0, dt / (Incante ? .10f : .28f)); float p = Mathf.SmoothStep(0, 1, poids); clips[0].SetTime(tRepos % repos.length); clips[1].SetTime(phase * marche.length); clips[2].SetTime(phase * course.length); clips[3].SetTime(Mathf.Min(t, lancer.length));
        melange.SetInputWeight(0, (1 - m) * (1 - p)); melange.SetInputWeight(1, m * (1 - c) * (1 - p)); melange.SetInputWeight(2, m * c * (1 - p)); melange.SetInputWeight(3, p); graphe.Evaluate();
    }
}
