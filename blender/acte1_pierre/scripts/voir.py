"""Quick clay views: Blender -b X.blend --python voir.py -- prefix [centre z] [height]. From behind, three quarters, side, front."""
import bpy, sys, math
a = sys.argv[sys.argv.index('--')+1:]; sc = bpy.context.scene; z = float(a[1]) if len(a) > 1 else .92; H = float(a[2]) if len(a) > 2 else 2.0; angles = [float(x) for x in a[3].split(',')] if len(a) > 3 else [180, 150, 215, 90, 0]
sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.show_cavity = True; s.cavity_type = 'BOTH'; s.color_type = 'SINGLE'; s.single_color = (.55, .55, .56); s.show_shadows = True; sc.display.light_direction = (-.5, .55, .62)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = H; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; sc.render.resolution_x = int(1100*float(a[4])) if len(a) > 4 else 760; sc.render.resolution_y = 1100
for n in angles:
    r = math.radians(n); e = math.radians(-4); o.location = (math.sin(r)*5, -math.cos(r)*5, z+5*math.sin(e)); o.rotation_euler = (math.pi/2-e, 0, r); sc.render.filepath = f'{a[0]}_{int(n)}.png'; bpy.ops.render.render(write_still=True)
