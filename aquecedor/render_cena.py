import bpy, sys, os

argv = sys.argv[sys.argv.index('--')+1:]
start, end, prefix = int(argv[0]), int(argv[1]), argv[2]
raiz = os.getcwd()

# --- Find Missing Files: relink por nome de arquivo, recursivo na raiz ---
indice = {}
for dp, dn, fn in os.walk(raiz):
    if 'blender-4.2.9-linux-x64' in dp:
        continue
    for f in fn:
        indice.setdefault(f.lower(), os.path.join(dp, f))

def relink(datablocks, tipo):
    faltando = []
    for db in datablocks:
        fp = getattr(db, 'filepath', '') or ''
        if not fp or fp == '<builtin>':
            continue
        if getattr(db, 'packed_file', None):
            continue
        resolvido = bpy.path.abspath(fp)
        if os.path.exists(resolvido):
            continue
        nome = os.path.basename(fp.replace('\\', '/')).lower()
        if nome in indice:
            db.filepath = indice[nome]
            print('RELINK', tipo, db.name, '->', indice[nome], flush=True)
        else:
            faltando.append((tipo, db.name, fp))
    return faltando

faltando = relink(bpy.data.images, 'image') + relink(bpy.data.fonts, 'font')
# recarrega imagens relinkadas
for img in bpy.data.images:
    if img.filepath and not img.packed_file:
        try:
            img.reload()
        except Exception as e:
            print('reload falhou', img.name, e, flush=True)
for tipo, nome, fp in faltando:
    print('FALTANDO', tipo, nome, fp, flush=True)
if faltando:
    print('ERRO: %d arquivos faltando apos relink' % len(faltando), flush=True)
    sys.exit(2)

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
