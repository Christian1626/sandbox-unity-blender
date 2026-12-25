using UnityEngine;

/// Sits on the shard of the Moon: tells the ash around where its light comes from, and makes it breathe. See Acte1_Eclat.hlsl.
public class Acte1_Eclat : MonoBehaviour
{
    static readonly int ECLAT = Shader.PropertyToID("_EclatLune");
    void Update() { Vector4 p = transform.position; p.w = 1 + .10f * Mathf.Sin(Time.time * .9f) + .05f * Mathf.Sin(Time.time * 2.3f + 1); Shader.SetGlobalVector(ECLAT, p); }
    void OnDisable() => Shader.SetGlobalVector(ECLAT, Vector4.zero);
}
