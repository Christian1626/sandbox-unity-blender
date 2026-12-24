using System;
using UnityEngine;

/// One sampled curve of the Blender scene: l values per step, one step every half video frame (30 frames per second).
[Serializable] public class Canal
{
    public string n; public int l; public float[] d;
    public const float PAS = .5f;
    public bool Fixe => d.Length <= l;
    public float Lire(float v, int k = 0, float pas = PAS)
    {
        if (Fixe) return d[k];
        float x = Mathf.Clamp(v / pas, 0, d.Length / l - 1); int i = Mathf.Min((int)x, d.Length / l - 2); return Mathf.Lerp(d[i * l + k], d[(i + 1) * l + k], x - i);
    }
    public Vector3 Vec(float v, float pas = PAS) => new Vector3(Lire(v, 0, pas), Lire(v, 1, pas), Lire(v, 2, pas));
    public Quaternion Rot(float v)
    {
        if (Fixe) return new Quaternion(d[0], d[1], d[2], d[3]);
        float x = Mathf.Clamp(v / PAS, 0, d.Length / 4 - 1); int i = Mathf.Min((int)x, d.Length / 4 - 2), a = i * 4, b = a + 4;
        return Quaternion.Slerp(new Quaternion(d[a], d[a + 1], d[a + 2], d[a + 3]), new Quaternion(d[b], d[b + 1], d[b + 2], d[b + 3]), x - i);
    }
}
[Serializable] public class Coup { public float v0, v1, ext; }
[Serializable] public class Contact { public float v; public Vector3 p, d; }

/// Everything the game needs to know about the combo, on the video time of the validated render.
public class Donnees : ScriptableObject
{
    public Canal racine, lame;                 // root motion (x, y, z, yaw) every 0.25 frame; blade base and tip every 0.125 frame
    public Coup[] coups; public Contact[] contacts; public Vector3 impact;
    public Effet[] demesure;                   // oversized layers: crescent, ring, charge, blast, rift, burst on a monster. See Editor/Demesure.cs
    public Effet[] sorts; public AnimationClip surf; public Material bande, flamme, flammeFroide, orbe, mur, escarbille, tornade, faux, coque, roche; public Mesh carte; public Mesh[] dalles;   // spells: pulse, wake, start of the surf, fire armour, burning claw, broken magic, one turn of the whirlwind, the tornado bursts out, it lets go, a heavy step, the armour bursts. See Editor/Sortileges.cs
    public Mesh colosse; public Material basalte; public string[] colosseOs; public Vector3[] colosseCentres, colosseDehors;   // armour: one mesh, then for each block the bone it sits on, its place and its way out in the rest pose
    public Effet[] salves; public AnimationClip salve; public Canal salveAvance; public Material salveLame;   // the salvo: one effect per crescent, metres walked at each video frame. See Editor/Salves.cs
    public Effet[] liens; public Mesh perle; public Material matPerle, fil, paillette;   // the link: a knot, the crack of the whip, feet that plough the floor, a cut that arrives; one bead of his necklace. See Editor/Liens.cs
    public Effet[] aciers; public AnimationClip acier; public Canal acierAvance; public Material acierMatiere, acierTraine; public Mesh acierLame; public Vector3 acierPos, acierEchelle; public Quaternion acierRot; public Vector2[] acierFil; public float acierLong;   // the giant steel: trench, bite, slam, torn out; metres walked; the blade at full size, its place in the hand, its scale when it is as small as his sword, its edge. See Editor/Aciers.cs
    public Canal auraOpacite, auraTeinte, lamePos, lameEnergie, secx, secy, focale; public Canal[] studio;
    public Mesh[] racines; public Mesh crane; public Material bois, os;   // what lies on the floor of the arena
}
