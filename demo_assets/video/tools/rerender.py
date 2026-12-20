"""Re-render only the named segments (then run audio.py and join)."""
import json, os, sys
from multiprocessing import Pool
from edit import render_seg, OUT
if __name__ == "__main__":
    with Pool(min(6, len(sys.argv) - 1)) as pool: res = pool.map(render_seg, sys.argv[1:])
    path = os.path.join(OUT, "cues.json"); cues = json.load(open(path))
    cues.update(dict(res)); json.dump(cues, open(path, "w"), indent=1)
    print("re-rendered", sys.argv[1:])
