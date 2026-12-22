"""Contact-sheet renders."""
import bpy, math
from mathutils import Vector

def shot(path, az=0, c=(0,0,1.2), h=2.7, size=(480,560), el=0, samples=10, gray=False):
    sc = bpy.context.scene; d = bpy.data.cameras.get('CAM_planche') or bpy.data.cameras.new('CAM_planche'); o = bpy.data.objects.get('CAM_planche') or bpy.data.objects.new('CAM_planche', d)
    if not o.users_collection: bpy.data.collections['Studio'].objects.link(o)
    d.type = 'ORTHO'; d.sensor_fit = 'VERTICAL'; d.ortho_scale = h; a, e = math.radians(az), math.radians(el); v = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    o.location = Vector(c)+v*8; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; bpy.data.objects['LGT_Rig'].rotation_euler = (0,0,a)
    r = sc.render; r.resolution_x, r.resolution_y = size; r.resolution_percentage = 100; sc.cycles.samples = samples; r.filepath = path; r.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
