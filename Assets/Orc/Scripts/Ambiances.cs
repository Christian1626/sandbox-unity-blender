using System.Linq;
using UnityEngine;

/// What act 1 sounds like. Under the whole road, the ambience of always; over it, one loop for each place; now and then a single sound, placed on what is really there.
/// Nothing is ever switched: the share of each place follows the orc along the road, over sixty metres and in power, so that the next place is heard long before it is reached.
/// Without act 1, or without its recordings, the ambience of always is left alone.
public class Ambiances : MonoBehaviour
{
    const float SUR = 60, LISSE = 1.2f, SILENCE_MIN = 11, SILENCE_MAX = 22;      // metres a passage takes; seconds a jump takes; seconds between two single sounds (the longest lasts eight)

    static Vector3 V(float x, float y, float z) => new(x, y, z);
    /// For each place of Acte1.TABLE: level of its loop and of the common bed (dB), then what can be heard alone, and where, in the frame of the place.
    static readonly (float lieu, float lit, (string nom, Vector3[] ou)[] signes)[] TABLE =
    {
        (-1, -6, new[] { ("hulotte", new[] { V(-25, 9, 30), V(31, 9, 34), V(-32, 9, 10), V(27, 9, 20), V(13, 9, -25) }), ("clapot", new[] { V(-15.5f, 0, -4.6f), V(14.8f, 0, -1.2f), V(-21, 0, 5), V(22, 0, 10), V(9.5f, 0, -22) }) }),
        (0, -4, new[] { ("racine", new[] { V(7.4f, 4, -11), V(-7.4f, 4, -5), V(7.4f, 5, 1), V(-7.4f, 5, 7), V(7.4f, 4, 13), V(-7.8f, 4, 17) }) }),
        (0, -4, new[] { ("os", new[] { V(15, 4, 37), V(-14.6f, 1, 27), V(9, 1, 8), V(-9, 1, 0), V(9, 1, -12) }) }),
        (0, -7, new[] { ("ramure", new[] { V(-5.5f, 1, -11.5f), V(1.5f, 1, 4.5f), V(0, 1, 19.5f), V(5.5f, 1, 12), V(0, 1, -19) }) }),
        (0, -4, new[] { ("toile", new[] { V(-8, 4, 18), V(16, 4, 11), V(-10, 4, -13), V(-18, 4, -6), V(-16, 4, 11), V(18, 4, -3), V(9, 4, 19), V(13, 4, -11) }), ("corbeau", new[] { V(-13.5f, 12, 27), V(38, 14, 20), V(-40, 14, -8) }), ("cuir", new[] { V(-12, 2, 1.5f) }) }),
        (-4, -8, new[] { ("eclat", new[] { V(-13, 1, 14) }), ("braise", new[] { V(-14.6f, 2, 31.5f), V(15, 2, -15), V(24, 2, 12), V(-20, 2, -18), V(27, 2, 4), V(14, 2, 25) }) }),
        (0, -4, new[] { ("grain", new[] { V(8, 4, -14), V(-8, 4, 2), V(8, 4, 9.5f), V(-8, 4, 17), V(-8, 4, -6), V(8, 4, 25) }), ("garde", new[] { V(-8, 3, -14), V(8, 3, 17), V(-8, 3, 25) }) }),
        (0, -4, new[] { ("porte", new[] { V(-4.9f, 4, 0), V(4.9f, 4, 0) }), ("souffle", new[] { V(0, 0, 0) }) }),
    };

    public AudioSource fond;
    AudioSource[] boucles; AudioSource signe; AudioClip[] clips; readonly float[] part = new float[TABLE.Length]; float prochain; bool pose;

    public static Ambiances I { get; private set; }
    static float Puissance(float db) => Mathf.Pow(10, db / 10);

    void Start()
    {
        clips = Resources.LoadAll<AudioClip>("Ambiances"); var lieux = clips.Where(c => char.IsDigit(c.name[0])).OrderBy(c => c.name).ToArray();
        if (!Acte1.I || lieux.Length != TABLE.Length) { Destroy(gameObject); return; } I = this;
        // Priority: the blade, the steps and the spells are at 128. If voices ever run out, the ambience gives its own.
        AudioSource Canal(GameObject g) { var s = g.AddComponent<AudioSource>(); s.playOnAwake = false; s.priority = 200; s.dopplerLevel = 0; return s; }
        boucles = lieux.Select(c => { var s = Canal(gameObject); s.clip = c; s.loop = true; s.volume = 0; return s; }).ToArray();
        signe = Canal(new GameObject("Signe")); signe.transform.parent = transform; signe.spatialBlend = 1; signe.spread = 40; signe.minDistance = 24; signe.maxDistance = 500;
        prochain = Time.time + Random.Range(4f, 8f);
    }

    void Update()
    {
        float r = Acte1.I.Rang(Acte1.I.Long(Orc.I.transform.position), SUR), v = pose ? 1 - Mathf.Exp(-Time.deltaTime / LISSE) : 1; pose = true;
        for (int i = 0; i < part.Length; i++) part[i] += (Mathf.Max(0, 1 - Mathf.Abs(r - i)) - part[i]) * v;
        Doser(); if (Time.time > prochain) Signaler();
    }
    /// The volumes of this moment. Also during the pause, where the player sets them.
    public void Doser()
    {
        float lit = 0; for (int i = 0; i < part.Length; i++)
        {
            lit += part[i] * Puissance(TABLE[i].lit); var b = boucles[i]; b.volume = Mathf.Sqrt(part[i] * Puissance(TABLE[i].lieu)) * Options.Ambiance;
            if (part[i] > 1e-4f != b.isPlaying) if (b.isPlaying) b.Pause(); else b.Play();      // Play after Pause goes on from where it was
        }
        fond.volume = Mathf.Sqrt(lit) * Options.Ambiance;
    }

    /// One single sound: of a place that is heard now, more often of the one that is heard most; never the same recording twice running.
    void Signaler()
    {
        prochain = Time.time + Random.Range(SILENCE_MIN, SILENCE_MAX); float d = Random.value; int i = 0; while (i < part.Length - 1 && (d -= part[i]) > 0) i++;
        var l = Acte1.TABLE[i]; var (nom, ou) = TABLE[i].signes[Random.Range(0, TABLE[i].signes.Length)]; int k = 0; AudioClip pris = null; Vector3 o = Orc.I.transform.position, p = default; float pres = float.MaxValue;
        foreach (var c in clips) if (c != signe.clip && c.name.TrimEnd('1', '2', '3') == nom && Random.Range(0, ++k) == 0) pris = c;
        foreach (var x in ou) { var m = l.centre + l.sens * x; float e = Mathf.Max((m - o).magnitude, 34) + Random.value * 6; if (e < pres) { pres = e; p = m; } }      // any of those within reach of the ear, or else the nearest
        if (!pris) return; signe.transform.position = p; signe.clip = pris; signe.pitch = Random.Range(.95f, 1.05f); signe.volume = Options.Ambiance; signe.Play();
    }
}
