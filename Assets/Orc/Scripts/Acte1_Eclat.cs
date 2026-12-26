using UnityEngine;

/// Sits on the shard of the Moon: tells the ash around where its light comes from, and makes it breathe. See Acte1_Eclat.hlsl.
public class Acte1_Eclat : MonoBehaviour
{
    static readonly int ECLAT = Shader.PropertyToID("_EclatLune"), AXE = Shader.PropertyToID("_EclatAxe");
    void Update() { Vector4 p = transform.TransformPoint(1.8f, 0, -2.2f); p.w = 1 + .10f * Mathf.Sin(Time.time * .9f) + .05f * Mathf.Sin(Time.time * 2.3f + 1); Shader.SetGlobalVector(ECLAT, p); Vector3 v = transform.TransformDirection(.5f, 0, -.87f), c = transform.position; Shader.SetGlobalVector(AXE, new(c.x, c.z, v.x, v.z)); }      // at the mouth of the cleft, not in the middle of the rock
    void OnDisable() => Shader.SetGlobalVector(ECLAT, Vector4.zero);
}
