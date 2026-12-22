"""piece.py -- group : builds one group of parts in an empty file and writes it to travail/. The groups do not depend on each other and run together."""
import bpy, sys, time, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.dont_write_bytecode = True
import look, body, gear, hair
G = dict(corps=(body.build_body, body.build_face, body.build_hands), bas=(gear.build_pants, gear.build_legs, gear.build_waist, gear.build_cloth), haut=(gear.build_chest, gear.build_pauldron, gear.build_bracers, gear.build_beads), cheveux=(hair.build_hair,), barbe=(hair.build_face_hair,))
if __name__ == '__main__':
    g = sys.argv[-1]; t0 = time.time()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    look.materials()
    for f in G[g]: f()
    bpy.data.libraries.write(f'{ICI}/../travail/piece_{g}.blend', {o for o in bpy.data.objects if o.type == 'MESH'}, fake_user=True); print('PIECE', g, len(bpy.data.objects), '%.1fs' % (time.time()-t0), flush=True)
