"""Step 1: working copy, 30 fps, planar normals moved from the FN attribute to custom mesh normals so that they follow the bones."""
import bpy, numpy as np

def fix_normals():
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'FN' not in o.data.attributes: continue
        me = o.data; at = me.attributes['FN']; n = len(at.data); N = np.empty(n*3, np.float32); at.data.foreach_get('vector', N); N = N.reshape(-1, 3)
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:,None]
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        (me.normals_split_custom_set_from_vertices if at.domain == 'POINT' else me.normals_split_custom_set)(N.tolist())
        got = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', got); got = got.reshape(-1, 3)
        vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); ref = N[vi] if at.domain == 'POINT' else N
        print(o.name, at.domain, 'max deviation deg', round(float(np.degrees(np.arccos(np.clip((got*ref).sum(1), -1, 1))).max()), 3))
        me.attributes.remove(me.attributes['FN'])
    for m in bpy.data.materials:
        t = m.node_tree
        for l in [l for l in t.links if l.to_socket.name == 'Normal' and l.from_node.type == 'ATTRIBUTE' and l.from_node.attribute_name == 'FN']:
            n = l.from_node; t.links.remove(l); t.nodes.remove(n)
