using UnityEngine;

[System.Serializable]
public class Sons
{
    public AudioClip ambiance, marche, course, frottement;
    public AudioClip[] lames;
    public AudioClip bois, dalles, guerrier, ogre;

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
        pas = Canal(); traine = Canal(); lame = Canal(); contact = Canal(); sol = Canal(); voix = Canal();
        var fond = Canal();
        fond.clip = ambiance;
        fond.loop = true;
        fond.Play();
    }

    static void Jouer(AudioSource source, AudioClip clip, float gain = 1)
    {
        source.clip = clip;
        source.pitch = Random.Range(.95f, 1.05f);
        source.volume = gain * Random.Range(.9f, 1f);
        source.Play();
    }

    public void Pas(float avant, float apres, bool recule, bool courir)
    {
        // In reverse the foot lands at the end of the walk's 18-frame stance, not at its start.
        float appui = recule ? 18f / 28 : 0;
        if (Mathf.FloorToInt((avant - appui) * 2) != Mathf.FloorToInt((apres - appui) * 2))
            Jouer(pas, courir ? course : marche);
    }

    public void Frotter(float force)
    {
        traine.volume = Mathf.MoveTowards(traine.volume, force, Time.deltaTime * 9);
        if (force < .25f || Time.time < prochainFrottement) return;
        Jouer(traine, frottement, force);
        prochainFrottement = Time.time + Random.Range(1.3f, 2.6f);
    }

    public void Balayer(int coup)
    {
        boisJoue = false;
        Jouer(lame, lames[coup]);
    }

    public void Toucher()
    {
        if (boisJoue) return;
        boisJoue = true;
        Jouer(contact, bois);
    }

    public void Encaisser()
    {
        Jouer(contact, bois, .8f); contact.pitch *= .7f;
        Jouer(voix, ogre, .7f);
    }

    public void FrapperSol() => Jouer(sol, dalles);

    public void Effort()
    {
        if (Time.time < prochaineVoix) return;
        Jouer(voix, Random.value < .3f ? ogre : guerrier, .8f);
        prochaineVoix = Time.time + Random.Range(10f, 14f);
    }
}
