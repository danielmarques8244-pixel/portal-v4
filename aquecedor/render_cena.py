import bpy, sys, os
argv = sys.argv[sys.argv.index('--')+1:]
start, end, prefix = int(argv[0]), int(argv[1]), argv[2]
sc = bpy.context.scene
print('CENA', bpy.data.filepath, 'frames', sc.frame_start, sc.frame_end, 'fps', sc.render.fps, flush=True)
sc.render.engine = 'CYCLES'
sc.cycles.samples = 32
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.01
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    print('denoiser', e)
sc.render.resolution_x = 480
sc.render.resolution_y = 854
sc.render.resolution_percentage = 100
sc.render.use_motion_blur = False
sc.render.fps = 24
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
os.makedirs('frames', exist_ok=True)
sc.frame_start = start
sc.frame_end = end
sc.render.filepath = os.path.join(os.getcwd(), 'frames', prefix + '_')
bpy.ops.render.render(animation=True)
print('PRONTOS', len(os.listdir('frames')), flush=True)
