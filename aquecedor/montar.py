import json, os, subprocess, glob, sys

def run(cmd):
    print('+', ' '.join(cmd), flush=True)
    subprocess.run(cmd, check=True)

def dur(path):
    out = subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path])
    return float(out.strip())

cenas = json.load(open('aquecedor/narracao.json'))
os.makedirs('audio', exist_ok=True)
os.makedirs('segmentos', exist_ok=True)
total_frames = 0
for nome, texto in cenas:
    frames = sorted(glob.glob(f'frames/{nome}_*.png'))
    print(nome, 'frames', len(frames), flush=True)
    if len(frames) != 72:
        print('ERRO frames faltando', nome, len(frames)); sys.exit(1)
    total_frames += len(frames)
    mp3 = f'audio/{nome}.mp3'
    run(['python3','-m','edge_tts','--voice','pt-BR-AntonioNeural','--rate=+8%','--text',texto,'--write-media',mp3])
    d = dur(mp3)
    alvo = max(3.0, d + 0.18)
    fator = alvo / 3.0
    print(nome, 'fala', round(d,2), 'alvo', round(alvo,2), 'fator', round(fator,3), flush=True)
    # video estica (slow) se a fala nao couber; audio com silencio ate o alvo
    run(['ffmpeg','-y','-framerate','24','-i',f'frames/{nome}_%04d.png','-i',mp3,
         '-filter_complex', f'[0:v]setpts={fator:.4f}*PTS,fps=24,format=yuv420p[v];[1:a]apad,atrim=0:{alvo:.3f}[a]',
         '-map','[v]','-map','[a]','-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-b:a','160k',
         '-t', f'{alvo:.3f}', f'segmentos/{nome}.mp4'])
print('TOTAL FRAMES', total_frames, 'de 1080', flush=True)
with open('segmentos/lista.txt','w') as f:
    for nome,_ in cenas:
        f.write(f"file '{nome}.mp4'\n")
run(['ffmpeg','-y','-f','concat','-safe','0','-i','segmentos/lista.txt','-c','copy','aquecedor-nuclear-v13-480p.mp4'])
print('DURACAO', dur('aquecedor-nuclear-v13-480p.mp4'), flush=True)
