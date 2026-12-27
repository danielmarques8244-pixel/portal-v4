import bpy, os, sys
args = sys.argv[sys.argv.index('--') + 1:]
start, end = int(args[0]), int(args[1])
sc = bpy.context.scene
sc.cycles.use_denoising = False
sc.cycles.samples = 128
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.0045
sc.cycles.adaptive_min_samples = 48
sc.cycles.sample_clamp_indirect = 0.9
sc.cycles.sample_clamp_direct = 2.0
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.max_bounces = 2
sc.cycles.diffuse_bounces = 1
sc.cycles.glossy_bounces = 0
sc.cycles.transparent_max_bounces = 6
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 480, 854
sc.render.resolution_percentage = 100
os.makedirs('frames', exist_ok=True)
for fr in range(start, end + 1):
    out = f'frames/frame_{fr:04d}.png'
    if os.path.exists(out):
        print('FRAME_OK', fr, 'cache', flush=True); continue
    sc.frame_set(fr)
    sc.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    print('FRAME_OK', fr, flush=True)
print('CHUNK_FIM', start, end, flush=True)
