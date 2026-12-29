import json, os, subprocess, glob, sys, time

def run(cmd):
    print('+', ' '.join(cmd), flush=True)
    subprocess.run(cmd, check=True)

def dur(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path])
    return float(out.strip())

cenas = json.load(open('aquecedor/narracao.json'))
os.makedirs('audio', exist_ok=True)
os.makedirs('segmentos', exist_ok=True)

total_frames = 0
for nome, _ in cenas:
    frames = sorted(glob.glob(f'frames/{nome}_*.png'))
    print(nome, 'frames', len(frames), flush=True)
    if len(frames) != 72:
        print('ERRO frames faltando', nome, len(frames)); sys.exit(1)
    total_frames += len(frames)
print('TOTAL FRAMES', total_frames, 'de 1008', flush=True)

def gerar_tts(rate):
    durs = {}
    for nome, texto in cenas:
        mp3 = f'audio/{nome}.mp3'
        for tent in range(4):
            try:
                run(['python3', '-m', 'edge_tts', '--voice', 'pt-BR-AntonioNeural',
                     f'--rate=+{rate}%', '--text', texto, '--write-media', mp3])
                break
            except subprocess.CalledProcessError:
                if tent == 3:
                    raise
                time.sleep(5 * (tent + 1))
        # corta silencio do comeco/fim
        limpo = f'audio/{nome}-limpo.mp3'
        run(['ffmpeg', '-y', '-v', 'error', '-i', mp3,
             '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
             limpo])
        durs[nome] = dur(limpo)
    return durs

def alvo_de(d):
    # cena estica/acelera so o necessario; minimo 2.2s, respiro 0.08s
    return max(2.2, d + 0.08)

# velocidade adaptativa: a menor que fecha perto de ~40s (sem cena 14)
durs = None
for rate in (25, 40, 55, 70, 85, 100):
    durs = gerar_tts(rate)
    total = sum(alvo_de(d) for d in durs.values())
    print(f'rate +{rate}% total estimado {total:.2f}s', flush=True)
    if total <= 42.0:
        break

FPS_ORIG = {}  # v45: 24fps uniforme nas 14 cenas, conferido pelo Tot
for nome, _ in cenas:
    d = durs[nome]
    alvo = alvo_de(d)
    base = 72.0 / FPS_ORIG.get(nome, 24)
    fator = alvo / base
    print(nome, 'fala', round(d, 2), 'alvo', round(alvo, 2), 'fator', round(fator, 3), flush=True)
    frames = sorted(glob.glob(f'frames/{nome}_*.png'))
    with open(f'segmentos/{nome}.txt', 'w') as f:
        for fr in frames:
            f.write(f"file '{os.path.abspath(fr)}'\nduration {1/24:.6f}\n")
        f.write(f"file '{os.path.abspath(frames[-1])}'\n")
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', f'segmentos/{nome}.txt',
         '-i', f'audio/{nome}-limpo.mp3',
         '-filter_complex', f'[0:v]setpts={fator:.4f}*PTS,fps=24,format=yuv420p[v];[1:a]apad,atrim=0:{alvo:.3f}[a]',
         '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
         '-c:a', 'aac', '-b:a', '160k', '-t', f'{alvo:.3f}', f'segmentos/{nome}.mp4'])

with open('segmentos/lista.txt', 'w') as f:
    for nome, _ in cenas:
        f.write(f"file '{nome}.mp4'\n")
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', 'segmentos/lista.txt',
     '-c', 'copy', 'aquecedor-nuclear-v45-480p.mp4'])
print('DURACAO', dur('aquecedor-nuclear-v45-480p.mp4'), flush=True)
