using System;
using UnityEngine;
using Random = UnityEngine.Random;

/// War drums that follow the killing. Each death fills a gauge, which falls as soon as the killing stops. The gauge opens the layers one by one over the ambience, and each death also plays a drum on the beat.
/// Disabled, it is silent and leaves the picture and the mix alone. It sits on the camera, next to the listener, so that OnAudioFilterRead receives everything that is heard.
public class Musique : MonoBehaviour
{
    public static Musique I;
    const double TEMPS = 60 / 112.5, PAS = TEMPS / 4; const float MAX = 18, REPIT = 3, CHUTE = 10;   // one beat and one sixteenth of the recordings; full gauge, seconds before it falls, seconds to fall from full to empty
    static readonly float[] SEUILS = { 3, 8, 15 }; static readonly int RYTHME = Shader.PropertyToID("_Rythme");
    readonly AudioSource[] couches = new AudioSource[3], coups = new AudioSource[16]; readonly AudioClip[] morts = new AudioClip[5]; readonly bool[] ouvertes = new bool[3]; readonly float[] niveaux = new float[3];
    double debut; long creneau, battement; int tour; float derniere;
    public float Jauge { get; private set; }
    /// 0 when calm, 1 at the height of the fight: for the picture.
    public float Force { get; private set; }

    void Awake()
    {
        var g = new GameObject("Musique"); g.transform.SetParent(transform);                    // apart: with a source beside the listener, Unity would filter that source and not the mix
        AudioSource Canal() { var s = g.AddComponent<AudioSource>(); s.playOnAwake = false; s.spatialBlend = 0; s.priority = 0; return s; }
        for (int i = 0; i < 3; i++) { couches[i] = Canal(); couches[i].clip = Resources.Load<AudioClip>("Musique/" + new[] { "1-tambour-grave", "2-tambours-rapides", "3-cors" }[i]); couches[i].loop = true; }
        for (int i = 0; i < coups.Length; i++) coups[i] = Canal(); for (int i = 0; i < 5; i++) morts[i] = Resources.Load<AudioClip>("Musique/mort-" + (i + 1));
        I = this;
    }
    /// The three layers always run together, unheard until they open: they can never drift apart.
    void OnEnable()
    {
        debut = AudioSettings.dspTime + .2; creneau = battement = -1; derniere = -99; Jauge = 0;
        for (int i = 0; i < 3; i++) { ouvertes[i] = false; couches[i].volume = niveaux[i] = 0; couches[i].PlayScheduled(debut); }
    }
    void OnDisable() { foreach (var s in couches) s.Stop(); foreach (var s in coups) s.Stop(); Force = 0; Shader.SetGlobalFloat(RYTHME, 0); }

    /// One death: its drum waits for the next free sixteenth, .15 s at most for the first one. Several at once make a roll, never longer than two beats.
    public void Tuer()
    {
        if (!enabled) return; bool suite = Time.time - derniere < .5f; derniere = Time.time; Jauge = Mathf.Min(MAX, Jauge + (suite ? 1.5f : 1));
        double ici = (AudioSettings.dspTime - debut) / PAS; long c = Math.Max(creneau + 1, (long)Math.Ceiling(ici + .15)); if (c - ici > 8) return;
        creneau = c; var s = coups[tour++ % coups.Length]; s.clip = morts[Mathf.Min(4, (int)(Jauge / MAX * 5))]; s.pitch = Random.Range(.97f, 1.03f); s.volume = (suite ? .75f : 1) * Options.Musique; s.PlayScheduled(debut + c * PAS);
    }
    void Update()
    {
        if (Time.time - derniere > REPIT) Jauge = Mathf.Max(0, Jauge - MAX / CHUTE * Time.deltaTime); float dt = Time.unscaledDeltaTime;
        Doser(false, false); Force = Mathf.Lerp(Force, Jauge / MAX, 1 - Mathf.Exp(-dt / .3f)); Shader.SetGlobalFloat(RYTHME, Force);
    }
    /// Opens and closes the layers. During the pause they close, but for the first one while the player sets how loud they are.
    public void Doser(bool pause, bool essai)
    {
        if (!enabled) return; float dt = Time.unscaledDeltaTime;
        long b = (long)Math.Floor((AudioSettings.dspTime - debut + .05) / TEMPS); bool temps = b != battement; battement = b;   // a layer opens just before a beat, so that its first drum is whole, and fades out at any time
        for (int i = 0; i < 3; i++) { bool veut = pause ? essai && i == 0 : Jauge >= SEUILS[i]; if (!veut) ouvertes[i] = false; else if (temps) ouvertes[i] = true; niveaux[i] = Mathf.Lerp(niveaux[i], ouvertes[i] ? 1 : 0, 1 - Mathf.Exp(-dt / (ouvertes[i] ? .02f : .7f))); couches[i].volume = niveaux[i] * Options.Musique; }
    }

    const float PLAFOND = .9f; float crete, relache; void Start() => relache = Mathf.Exp(-1 / (.12f * AudioSettings.outputSampleRate));
    /// Drums, blades and stone together go over full scale: the whole mix is held under the ceiling instead of crackling.
    void OnAudioFilterRead(float[] d, int canaux)
    {
        for (int i = 0; i < d.Length; i += canaux)
        {
            float m = 0; for (int c = 0; c < canaux; c++) m = Math.Max(m, Math.Abs(d[i + c])); crete = Math.Max(m, crete * relache);
            if (crete > PLAFOND) for (int c = 0; c < canaux; c++) d[i + c] *= PLAFOND / crete;
        }
    }
}
