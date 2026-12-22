"""blender -b fichier.blend --python rendu.py -- dossier pourcentage images(ex 0-31 ou 6,9,12)"""
import bpy, sys
d, pc, im = sys.argv[sys.argv.index('--')+1:]; sc = bpy.context.scene; sc.render.resolution_percentage = int(pc); sc.render.image_settings.file_format = 'PNG'
F = range(int(im.split('-')[0]), int(im.split('-')[1])+1) if '-' in im else [float(x) if '.' in im else int(x) for x in im.split(',')]                 # with decimals: sub-frames, named 000.50.png
for f in F: sc.frame_set(int(f), subframe=f % 1); sc.render.filepath = f'{d}/{f:06.2f}.png' if '.' in im else f'{d}/{f:03d}.png'; bpy.ops.render.render(write_still=True)
