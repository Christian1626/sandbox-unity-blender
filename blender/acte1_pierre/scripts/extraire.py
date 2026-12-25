"""Takes the realistic male body out of the CC0 bundle of Blender Studio (Human Base Meshes 1.4.1) and keeps it in sources/homme.blend. Once:
  Blender -b --disable-autoexec human_base_meshes_bundle.blend --python extraire.py"""
import bpy, os
S = os.path.dirname(os.path.abspath(__file__))+'/../sources'; c = bpy.data.collections['Body Male - Realistic']; print('LICENCE', c.asset_data.license, c.asset_data.author); L = set()
for o in c.objects:
    if 'eye' in o.name: continue
    if o.name not in bpy.context.scene.objects: bpy.context.scene.collection.objects.link(o)
    m = o.modifiers[0]
    for n, k in (('cage', 0), ('fin', 3)):
        m.levels = min(k, m.total_levels); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); x = bpy.data.objects.new('HOMME_'+n, me); L.add(x); print(n, len(me.vertices), m.total_levels)
bpy.data.libraries.write(S+'/homme.blend', L, fake_user=True)
