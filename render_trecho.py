# Render de um trecho do portal v4 (Buildkite). Qualidade media: 32 amostras + denoiser.
# Uso: blender -b portal-v4.blend --python render_trecho.py -- INICIO FIM
import bpy, os, sys

argv = sys.argv[sys.argv.index("--") + 1:]
inicio, fim = int(argv[0]), int(argv[1])
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 480, 854
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.render.engine = "CYCLES"
sc.cycles.samples = 32
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.02
sc.cycles.adaptive_min_samples = 8
sc.cycles.use_denoising = True
sc.render.image_settings.file_format = "PNG"
os.makedirs("frames", exist_ok=True)
for f in range(inicio, fim + 1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join("frames", "frame_%04d.png" % f)
    bpy.ops.render.render(write_still=True)
    print("frame pronto", f, flush=True)
print("trecho completo", inicio, fim)
