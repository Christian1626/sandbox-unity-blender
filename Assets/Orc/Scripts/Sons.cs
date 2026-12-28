using System.Collections.Generic;
using System.Linq;
using UnityEngine;

[System.Serializable]
public class Sons
{
    public AudioClip ambiance, marche, course, frottement;
    public AudioClip[] lames;
    public AudioClip bois, dalles, guerrier, ogre;

    AudioSource[] graves; int tour;
    readonly AudioSource[] billes = new AudioSource[12]; Dictionary<string, AudioClip> perles; int bille;
    AudioSource pas, traine, lame, contact, sol, voix;
    float prochainFrottement, prochaineVoix;
    bool boisJoue;

    public void Preparer(GameObject orc)
    {
        // Separate 2D channels keep the mix steady when zooming and let the blade, wood and stone overlap.
        AudioSource Canal()
        {
            var source = orc.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.spatialBlend = 0;
            return source;
        }
        pas = Canal(); traine = Canal(); lame = Canal(); contact = Canal(); sol = Canal(); voix = Canal(); graves = new[] { Canal(), Canal(), Canal(), Canal() };
        for (int i = 0; i < billes.Length; i++) billes[i] = Canal(); perles = Resources.LoadAll<AudioClip>("Lien").ToDictionary(c => c.name);
        var fond = Canal();
        fond.clip = ambiance;
        fond.loop = true;
        fond.volume = Options.Ambiance;
        fond.Play();
        new GameObject("Ambiances").AddComponent<Ambiances>().fond = fond;
    }

    static void Jouer(AudioSource source, AudioClip clip, float gain = 1)
    {
        source.clip = clip;
        source.pitch = Random.Range(.95f, 1.05f);
        source.volume = gain * Random.Range(.9f, 1f) * Options.Effets;
        source.Play();
    }

    /// Deep layer under the recorded sounds: the same clips, slowed down.
    void Grave(AudioClip clip, float hauteur, float gain, float retard = 0)
    {
        var s = graves[tour++ % graves.Length]; s.clip = clip; s.pitch = hauteur * Random.Range(.95f, 1.05f); s.volume = gain * Options.Effets; s.PlayDelayed(retard);
    }
    /// One geyser of the rift, each a little lower and further.
    public void Jaillir(int i) => Grave(dalles, .85f - .05f * i, .55f - .04f * i);

    public void Pas(float avant, float apres, bool recule, bool courir)
    {
        // In reverse the foot lands at the end of the walk's 18-frame stance, not at its start.
        float appui = recule ? 18f / 28 : 0;
        if (Mathf.FloorToInt((avant - appui) * 2) != Mathf.FloorToInt((apres - appui) * 2))
            Jouer(pas, courir ? course : marche);
    }

    public void Frotter(float force)
    {
        traine.volume = Mathf.MoveTowards(traine.volume, force * Options.Effets, Time.deltaTime * 9);
        if (force < .25f || Time.time < prochainFrottement) return;
        Jouer(traine, frottement, force);
        prochainFrottement = Time.time + Random.Range(1.3f, 2.6f);
    }

    public void Balayer(int coup)
    {
        boisJoue = false;
        Jouer(lame, lames[coup]); Grave(lames[coup], coup == 2 ? .45f : .60f, coup == 2 ? .9f : .6f);
    }

    public void Toucher()
    {
        if (boisJoue) { Grave(bois, Random.Range(.7f, 1.2f), .5f); return; }
        boisJoue = true; Grave(bois, .5f, .8f);
        Jouer(contact, bois);
    }

    /// A blow on a heart: heavier than on a husk, and its light runs out.
    public void Entamer() { Jouer(contact, bois); contact.pitch *= .72f; Grave(bois, .42f, 1); Grave(dalles, .9f, .45f, .02f); }
    /// One of the roots that hold it breaks: three cracks, lower and lower, then the weight.
    public void Rompre() { for (int i = 0; i < 3; i++) Grave(bois, 1.5f - .42f * i, .7f + .12f * i, .045f * i); Grave(dalles, .5f, .9f, .12f); }

    public void Encaisser()
    {
        Jouer(contact, bois, .8f); contact.pitch *= .7f;
        Jouer(voix, ogre, .7f);
    }

    // ---- spells: the recorded sounds again, at other heights. Real ones still have to be chosen
    public void Crier() { Jouer(voix, ogre); voix.pitch *= .82f; Grave(guerrier, .62f, .9f); Grave(dalles, .55f, .8f, .08f); prochaineVoix = Time.time + 4; }
    public void Bander() { Jouer(lame, lames[0], .8f); lame.pitch *= 1.45f; }
    public void Serrer(bool brise) { Grave(lames[1], 1.5f, .7f); if (brise) { Grave(bois, 1.9f, .9f, .02f); Grave(dalles, 1.6f, .5f, .03f); } }
    public void Embraser() { Grave(dalles, .75f, .8f); Grave(lames[2], .40f, .8f); }
    /// Blocks slam onto him, lower and lower; then his steps; p from 0 to 1.
    public void Plaquer(float p) { Grave(dalles, 1.7f - .8f * p, .45f + .4f * p); if (p > .9f) Grave(lames[1], .45f, .8f); }
    public void Fouler() => Grave(dalles, Random.Range(.8f, 1f), .32f);
    public void Surfer() { Jouer(lame, lames[2], .9f); lame.pitch *= 1.2f; Grave(lames[1], .55f, .8f); }

    /// The whip of beads has its own recordings, and twelve channels: a chain of deaths would cut itself short on fewer.
    void Perle(string nom, float gain = 1, float hauteur = 1, float retard = 0)
    {
        var s = billes[bille++ % billes.Length]; s.clip = perles[nom]; s.pitch = hauteur; s.volume = gain * Options.Effets; s.PlayDelayed(retard);
    }
    /// It flies, cracks, ties one after the other, pulls; they land; the cut runs along the thread; the beads come home.
    public void Balancer() => Perle("lance");
    public void Claquer() => Perle("claque", 1, Random.Range(.97f, 1.03f));
    /// i: how many are tied, from two to eight.
    public void Nouer(int i) => Perle("noeud" + (1 + (i - 2) % 4), .62f + .06f * i, .88f + .055f * i);
    public void Tirer() { Perle("tire"); Jouer(voix, guerrier, .8f); prochaineVoix = Time.time + 6; }
    public void Poser(int i) => Perle("pose" + (1 + i % 3), .8f, Random.Range(.93f, 1.07f));
    /// n: how many died before, i: how far from the first one along the thread. The last of them scatters the beads.
    public void Egrener(int n, int i, bool dernier) { if (dernier) Perle("fin"); else Perle("rompt" + (1 + n % 4), .72f + .06f * Mathf.Min(i, 4), Random.Range(.95f, 1.05f) * (.94f + .035f * i)); }
    /// They need .58 s to come back; the recording clacks shut at .53 s.
    public void Rentrer() => Perle("retour", 1, 1, .05f);

    /// One turn of the whirlwind, louder and lower as it grows; then the moment where it becomes a tornado.
    public void Tournoyer(float p) { boisJoue = false; Jouer(lame, lames[1], .7f); lame.pitch *= 1.15f - .25f * p; Grave(lames[2], .75f - .35f * p, .35f + .6f * p); }
    public void Dechainer() { Jouer(voix, ogre); voix.pitch *= .7f; Grave(dalles, .38f, 1); Grave(lames[2], .30f, 1); prochaineVoix = Time.time + 4; }

    public void FrapperSol() { Jouer(sol, dalles); Grave(dalles, .42f, 1); Grave(dalles, .60f, .7f, .09f); }

    public void Effort()
    {
        if (Time.time < prochaineVoix) return;
        Jouer(voix, Random.value < .3f ? ogre : guerrier, .8f);
        prochaineVoix = Time.time + Random.Range(10f, 14f);
    }
}
