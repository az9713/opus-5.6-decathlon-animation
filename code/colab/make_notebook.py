"Packs the renderer, soundtrack code and Blender sequence into one Colab notebook."
import json,gzip,base64,os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R=lambda p:open(os.path.join(D,p)).read()
seq=base64.b64encode(gzip.compress(R('sequence.txt').encode(),9,mtime=0)).decode()
cells=[]
def md(t): cells.append(dict(cell_type='markdown',metadata={},source=t.strip().splitlines(True)))
def code(t,title=None): cells.append(dict(cell_type='code',metadata=dict(cellView='form') if title else {},execution_count=None,outputs=[],source=((f'#@title {title}\n' if title else '')+t.strip('\n')).splitlines(True)))
md("""# The Last Chance: 100 metres, rendered on a Colab GPU

1. Menu **Runtime > Change runtime type**, choose a **GPU** (T4 is fine), then **Save**.
2. Menu **Runtime > Run all**. Colab asks to use your Google Drive: allow it, so finished parts are kept.
3. Keep this tab open until the movie appears at the bottom.

If Colab disconnects, choose **Run all** again. It carries on from the last finished part.""")
code("""
QUALITY = "Standard: 1280 x 536" #@param ["Quick check: 640 x 268", "Standard: 1280 x 536", "High: 1920 x 804"]
SAVE_TO_DRIVE = True #@param {type:"boolean"}
W, H, SAMPLES = {"Q": (640, 268, 24), "S": (1280, 536, 64), "H": (1920, 804, 128)}[QUALITY[0]]

import os, sys, subprocess, shutil, time, math, hashlib, gzip, base64, glob
HAS_GPU = shutil.which("nvidia-smi") is not None and subprocess.run(["nvidia-smi"], capture_output=True).returncode == 0
if not HAS_GPU and not os.environ.get("ALLOW_CPU"):
    raise RuntimeError("No GPU is switched on. Menu: Runtime > Change runtime type > choose a GPU > Save. Then Run all again.")
if HAS_GPU: print(subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout)
WORK = os.path.abspath("last_chance"); os.makedirs(WORK + "/cpp", exist_ok=True); OUT = WORK + "/output"
if SAVE_TO_DRIVE:
    try:
        from google.colab import drive
        drive.mount("/content/drive"); OUT = "/content/drive/MyDrive/the_last_chance/100m"
    except ImportError: print("Not running in Colab: saving locally instead")
os.makedirs(OUT, exist_ok=True); print("Saving to", OUT)
""","1. Settings, GPU check and Google Drive")
code("%%writefile last_chance/cpp/sprint.cpp\n"+R('cpp/sprint.cpp'))
code("%%writefile last_chance/cpp/sound.cpp\n"+R('cpp/sound.cpp'))
code(f'''
SEQUENCE = "{seq}"
open(WORK + "/sequence.txt", "wb").write(gzip.decompress(base64.b64decode(SEQUENCE)))
N, _, FPS = open(WORK + "/sequence.txt").readline().split(); N = int(N); FPS = float(FPS); print(N, "frames from Blender at", FPS, "frames per second")
''',"2. The movement and camera from Blender")
code("""
def run(cmd, **k):
    r = subprocess.run(cmd, shell=True, cwd=WORK + "/cpp", capture_output=True, text=True, **k)
    if r.returncode: raise RuntimeError(cmd[:80] + "\\n" + (r.stdout + r.stderr)[-3000:])
    return r.stdout
CC = "-O3 -march=native -ffast-math -fopenmp -Wno-narrowing"
run(f"g++ -std=c++17 -w {CC} sprint.cpp -o sprint_cpu"); run("g++ -O2 -w sound.cpp -o sound")
if HAS_GPU:
    nvcc = shutil.which("nvcc") or next(iter(glob.glob("/usr/local/cuda*/bin/nvcc")), None)
    if not nvcc: raise RuntimeError("This Colab machine has a GPU but no nvcc compiler. Tell Claude.")
    run(f'{nvcc} -O3 -w -arch=sm_75 -x cu -std=c++17 --use_fast_math -Xcompiler "{CC}" sprint.cpp -o sprint')
else: shutil.copy(WORK + "/cpp/sprint_cpu", WORK + "/cpp/sprint")

# same frame on the processor and on the GPU: they must look the same
import numpy as np
def picture(exe, f, w, h, s, d):
    os.makedirs(d, exist_ok=True); log = run(f"./{exe} {d} {f} {f} {w} {h} {s}"); raw = open(f"{d}/{f:04d}.ppm", "rb").read()
    return np.frombuffer(raw[-w*h*3:], np.uint8).reshape(h, w, 3).astype(float), log
for f in (60, 110, 215):
    a, _ = picture("sprint_cpu", f, 320, 134, 48, WORK + "/test_cpu"); b, log = picture("sprint", f, 320, 134, 48, WORK + "/test_gpu")
    match = 99 if (a == b).all() else 10 * math.log10(255**2 / ((a - b)**2).mean()); print(f"frame {f}: match {match:.1f} dB")
    if match < 28: raise RuntimeError("The GPU picture does not match the processor picture. Stop here and tell Claude.")
t = 0
for f in (60, 110, 215):
    _, log = picture("sprint", f, W, H, SAMPLES, WORK + "/test_full"); s = float(log.strip().splitlines()[-1].split()[-2]); t += s * {60: 72, 110: 96, 215: 72}[f]
print(f"\\nExpected time for the whole scene: about {t/60:.1f} minutes")
""","3. Build, compare GPU with processor, and estimate the time")
code("""
key = hashlib.md5((open(WORK + "/cpp/sprint.cpp").read() + open(WORK + "/sequence.txt").read()).encode()).hexdigest()[:8]
PARTS = f"{OUT}/parts_{W}x{H}_{SAMPLES}_{key}"; os.makedirs(PARTS, exist_ok=True); STEP = 24; t0 = time.time(); parts = []
for a in range(1, N + 1, STEP):
    b = min(N, a + STEP - 1); part = f"{PARTS}/{a:04d}.mp4"; parts.append(part)
    if os.path.exists(part): print(f"frames {a}-{b}: already done"); continue
    fr = WORK + "/frames"; shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr); run(f"./sprint {fr} {a} {b} {W} {H} {SAMPLES}")
    tmp = WORK + "/part.mp4"; run(f"ffmpeg -v error -y -framerate {FPS} -start_number {a} -i {fr}/%04d.ppm -c:v libx264 -crf 14 -pix_fmt yuv420p {tmp}")
    shutil.copy(tmp, part + ".tmp"); os.replace(part + ".tmp", part); print(f"frames {a}-{b}: done, {(time.time() - t0)/60:.1f} min so far", flush=True)
""","4. Render (picks up where it stopped)")
code("""
open(WORK + "/list.txt", "w").write("".join(f"file '{p}'\\n" for p in parts)); MOVIE = f"{OUT}/100m_{W}x{H}.mp4"; made = WORK + "/movie.mp4"
run("./sound out.wav"); run(f"ffmpeg -v error -y -f concat -safe 0 -i {WORK}/list.txt -i out.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t {N/FPS} -movflags +faststart {made}")
n = run(f"ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 {made}").strip().strip(",")
if int(n) != N: raise RuntimeError(f"The movie has {n} frames instead of {N}. Tell Claude.")
shutil.copy(made, MOVIE); print("Finished:", MOVIE)
from IPython.display import Video, display
display(Video(made, embed=True, width=960))
""","5. Join the parts, add the sound, and show the movie")
nb=dict(nbformat=4,nbformat_minor=0,metadata=dict(accelerator='GPU',colab=dict(name='the_last_chance_100m.ipynb',provenance=[],gpuType='T4'),kernelspec=dict(name='python3',display_name='Python 3')),cells=cells)
p=os.path.join(D,'colab','the_last_chance_100m.ipynb'); json.dump(nb,open(p,'w')); print(p,os.path.getsize(p)//1024,'KB')
