"""Narration with Kokoro-82M (local, on this machine). Writes assets/voice/<id>.wav and prints durations."""
import json, os, sys, tempfile, shutil
import kokoro_onnx, soundfile as sf, espeakng_loader
from kokoro_onnx.config import EspeakConfig
M = os.path.expanduser("~/.cache/hyperframes/tts/models/kokoro-v1.0.onnx")
V = os.path.expanduser("~/.cache/hyperframes/tts/voices/voices-v1.0.bin")
target = os.path.join(tempfile.gettempdir(), "hyperframes-espeak-ng-data")
if not os.path.isdir(target): shutil.copytree(espeakng_loader.get_data_path(), target)
k = kokoro_onnx.Kokoro(M, V, espeak_config=EspeakConfig(data_path=target))
SAY = [("Nabhkanta", "Nubh-kaanta"), ("Ghazipur", "Gaa-zee-pur"), ("Bandhwari", "Bahnd-wahree"), ("Sentinel-2", "Sentinel two"), ("PDFs", "P D Fs")]
only = set(sys.argv[1:])
tot = 0
for l in json.load(open("vo_script.json", encoding="utf-8")):
    if only and l["id"] not in only: continue
    t = l["text"]
    for a, b in SAY: t = t.replace(a, b)
    audio, sr = k.create(t, voice="af_heart", speed=1.0, lang="en-us")
    sf.write(f"assets/voice/{l['id']}.wav", audio, sr)
    tot += len(audio) / sr; print(l["id"], round(len(audio) / sr, 2), flush=True)
print("total", round(tot, 1))
