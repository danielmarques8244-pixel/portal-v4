import bpy, os, sys, time
# v31: render final completo (905 frames) em chunks paralelos no Actions
# 96 amostras (moderadas, ordem Daniel 28/12: granulado PS1 pode ficar de
# proposito; prioridade e animacao consistente, render mais rapido)
args = sys.argv[sys.argv.index('--')+1:]
start, end = int(args[0]), int(args[1])
sc = bpy.context.scene
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.006; sc.cycles.adaptive_min_samples = 40
sc.cycles.sample_clamp_indirect = 0.8; sc.cycles.sample_clamp_direct = 2.0
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1
sc.cycles.transparent_max_bounces = 8; sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = 480, 854
sc.render.resolution_percentage = 100; sc.render.use_persistent_data = True
os.makedirs("frames", exist_ok=True)
for fr in range(start, end + 1):
    out = f"frames/frame_{fr:04d}.png"
    if os.path.exists(out):
        print("FRAME_OK", fr, "cache", flush=True); continue
    t = time.time(); sc.frame_set(fr)
    sc.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    print("FRAME_OK", fr, round(time.time()-t,1), flush=True)
print("CHUNK_FIM", start, end, flush=True)
