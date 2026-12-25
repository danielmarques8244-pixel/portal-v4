# Monta o MP4 final do portal v4: 1230 frames + audio de 51,25s.
import os, subprocess, sys

frames = sorted(f for f in os.listdir("frames") if f.endswith(".png"))
print("frames encontrados:", len(frames))
if len(frames) != 1230:
    sys.exit("ERRO: esperados 1230 frames, vieram %d" % len(frames))
subprocess.run([
    "ffmpeg", "-y", "-framerate", "24", "-i", "frames/frame_%04d.png",
    "-i", "entrada/audio-final-v4.wav",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-r", "24",
    "-c:a", "aac", "-b:a", "160k", "-t", "51.25", "-movflags", "+faststart",
    "portal-v4-480p-buildkite.mp4",
], check=True)
subprocess.run([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-show_entries", "stream=width,height,r_frame_rate,codec_type,nb_frames",
    "-of", "default=noprint_wrappers=1", "portal-v4-480p-buildkite.mp4",
], check=True)
print("video montado: portal-v4-480p-buildkite.mp4")
