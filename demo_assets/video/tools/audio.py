"""Mix narration, music and sound effects with FFmpeg; music ducks under the voice; loudness -14 LUFS."""
import json, os, subprocess
from plan import vo_times, seg_starts, VID

A = os.path.join(VID, "assets"); B = os.path.join(VID, "build")
_, TOTAL = seg_starts()
cues = [c for v in json.load(open(os.path.join(B, "cues.json"))).values() for c in v]
vo = vo_times()

ins, f = [], []
def add(path): ins.extend(["-i", path]); return len(ins) // 2 - 1

# narration
vl = []
for k, t in sorted(vo.items(), key=lambda x: x[1]):
    i = add(os.path.join(A, "voice", f"{k}.wav")); ms = int(t * 1000)
    f.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.0[v{i}]"); vl.append(f"[v{i}]")
f.append(f"{''.join(vl)}amix=inputs={len(vl)}:normalize=0,apad=whole_dur={TOTAL}[vo]")
f.append("[vo]asplit=2[vo1][vokey]")

# music: 614 for the opening and problem, 568 from the solution to the end
X = seg_starts()[0]["ch2"]
m1 = add(os.path.join(A, "music", "614.mp3")); m2 = add(os.path.join(A, "music", "568.mp3"))
f.append(f"[{m1}:a]aresample=48000,atrim=0:{X + 1.7},afade=t=in:d=0.5,afade=t=out:st={X - 0.2}:d=1.9,volume=0.55[ma]")
f.append(f"[{m2}:a]aresample=48000,atrim=0:{TOTAL - X},afade=t=in:d=1.5,afade=t=out:st={TOTAL - X - 4}:d=4,volume=0.5,adelay={int(X * 1000)}|{int(X * 1000)}[mb]")
f.append(f"[ma][mb]amix=inputs=2:normalize=0,apad=whole_dur={TOTAL}[mus]")
f.append("[mus][vokey]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450:makeup=1[duck]")

# effects
sl = []
for t, name, db in cues:
    i = add(os.path.join(A, "sfx", f"{name}.mp3")); ms = max(0, int(t * 1000))
    trim = ",atrim=0:2.2,afade=t=out:st=1.8:d=0.4" if name == "2531" else (",atrim=0:8.6,afade=t=out:st=8.0:d=0.6" if name == "1059" else "")
    f.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{trim},volume={db}dB,adelay={ms}|{ms}[s{i}]"); sl.append(f"[s{i}]")
f.append(f"{''.join(sl)}amix=inputs={len(sl)}:normalize=0,apad=whole_dur={TOTAL}[fx]")

f.append(f"[vo1][duck][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5:LRA=11,volume=-0.8dB[out]")
script = os.path.join(B, "mix.txt"); open(script, "w").write(";\n".join(f))
out = os.path.join(B, "mix.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-/filter_complex", script, "-map", "[out]", "-ar", "48000", out], check=True)
print("mixed", out, len(cues), "cues")
