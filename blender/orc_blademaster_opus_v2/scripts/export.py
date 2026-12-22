"""Puts the three unwrapped meshes back on the skeleton, then runs the exporter of the first version (clips and FBX)."""
import bpy, os, runpy, sys
ICI = os.path.dirname(os.path.abspath(__file__)); D = bpy.data; A = D.objects['ARM_Orc']; sys.dont_write_bytecode = True
for o in list(D.objects):
    if o.name not in ('ARM_Orc', 'FX_Lame_Aura'): D.objects.remove(o)
for g in ('Corps', 'Tenue', 'Sabre', 'Cheveux'):
    with D.libraries.load(f'{ICI}/../travail/atlas_{g}.blend') as (_, b): b.objects = ['Orc_'+g]
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); o.parent = A; o.modifiers.new('Armature', 'ARMATURE').object = A; assert o.name == 'Orc_'+g and all(v.name in A.data.bones for v in o.vertex_groups)
runpy.run_path(ICI+'/../../orc_blademaster_opus_unity/scripts/anim.py', run_name='__main__')
