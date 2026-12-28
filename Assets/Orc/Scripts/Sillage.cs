using UnityEngine;

/// A second of actual travel, sampled independently of frame rate and facing direction.
sealed class Sillage
{
    const int FREQUENCE = 16;
    const float PAS = 1f / FREQUENCE;
    static readonly int TRACE = Shader.PropertyToID("_Sillage");
    readonly Vector3[] historique = new Vector3[FREQUENCE + 1]; // x, z, speed relative to running
    readonly Vector4[] trace = new Vector4[5];
    readonly ParticleSystem grains;
    readonly System.Random hasard = new(313);
    Vector3 avant;
    float reste, debit;
    bool initialise;

    public Sillage(ParticleSystem modele)
    {
        grains = Object.Instantiate(modele, modele.transform.parent);
        grains.name = "Sillage";
        grains.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        var m = grains.main; m.prewarm = false; m.maxParticles = 128; m.cullingMode = ParticleSystemCullingMode.AlwaysSimulate;
        var forme = grains.shape; forme.enabled = false;
        var emission = grains.emission; emission.enabled = false;
        var bruit = grains.noise; bruit.strength = .26f; bruit.frequency = 1.7f;
        grains.Play();
    }

    public void Effacer()
    {
        if (!initialise) return;
        initialise = false; reste = debit = 0;
        System.Array.Clear(trace, 0, trace.Length);
        Shader.SetGlobalVectorArray(TRACE, trace);
        if (grains) grains.Clear();
    }

    /// taille: size of the one who walks, 1 for the orc full grown.
    public void Avancer(Vector3 p, float dt, float course, float taille)
    {
        if (dt <= 0) return;
        Vector3 pas = p - avant; pas.y = 0;
        float distance = pas.magnitude, vitesse = distance / dt;
        if (!initialise || vitesse > 12 || dt >= 1) // spawn or teleport, not a step
        {
            Effacer();
            System.Array.Fill(historique, new Vector3(p.x, p.z, 0));
            avant = p; initialise = true;
            return;
        }

        float force = Mathf.Clamp01(vitesse / Mathf.Max(.01f, course));
        Vector3 ici = new(p.x, p.z, force);
        reste += dt;
        while (reste >= PAS)
        {
            reste -= PAS;
            System.Array.Copy(historique, 0, historique, 1, FREQUENCE);
            historique[0] = new Vector3(p.x - pas.x * reste / dt, p.z - pas.z * reste / dt, force);
        }
        avant = p;
        trace[0] = ici;
        for (int i = 1; i < trace.Length; i++)
        {
            int k = i * FREQUENCE / (trace.Length - 1);
            trace[i] = Vector3.Lerp(historique[k], historique[k - 1], reste / PAS);
        }
        Shader.SetGlobalVectorArray(TRACE, trace);
        if (distance > 0) Soulever(p, pas, distance, force, taille);
    }

    float Alea() => (float)hasard.NextDouble();
    void Soulever(Vector3 p, Vector3 pas, float distance, float force, float t)
    {
        Vector3 sens = pas / distance, droite = Vector3.Cross(Vector3.up, sens);
        debit += distance / t * (10 + 13 * force);
        while (debit >= 1)
        {
            debit--;
            Vector3 cote = hasard.Next(2) == 0 ? -droite : droite;
            grains.Emit(new ParticleSystem.EmitParams
            {
                position = p - pas * Alea() + (cote * (.16f + .20f * Alea()) + Vector3.up * (.08f + .18f * Alea())) * t,
                velocity = (cote * (.38f + .68f * Alea()) + Vector3.up * (.35f + .76f * Alea()) - sens * (.1f + .4f * Alea())) * t,
                startLifetime = .4f + .5f * Alea(), startSize = (.022f + .038f * Alea()) * t,
                startColor = new Color(.8f, .9f, 1, .45f + .45f * Alea())
            }, 1);
        }
    }
}
