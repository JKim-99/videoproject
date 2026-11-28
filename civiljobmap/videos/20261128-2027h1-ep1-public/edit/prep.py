"""script.json/timing.json/ko.srt/audio -> edit/public (렌더 입력). 실행: python edit/prep.py"""
import json, re, shutil
from pathlib import Path
ep = Path(__file__).resolve().parent.parent
pub = Path(__file__).resolve().parent / "public"; pub.mkdir(exist_ok=True)
(pub / "audio").mkdir(exist_ok=True)
script = json.load(open(ep / "script.json", encoding="utf-8"))
timing = json.load(open(ep / "audio/timing.json", encoding="utf-8"))
series = json.load(open(ep.parent.parent / "series.json", encoding="utf-8"))
def t(s):
    h, m, r = s.split(":"); sec, ms = r.split(","); return int(h)*3600+int(m)*60+int(sec)+int(ms)/1000
cues = []
for blk in re.split(r"\n\s*\n", (ep / "subs/ko.srt").read_text(encoding="utf-8").strip()):
    l = blk.splitlines(); a, b = l[1].split(" --> ")
    cues.append({"start": t(a), "end": t(b), "text": "\n".join(l[2:])})
tm = {s["id"]: s for s in timing["scenes"]}
scenes = []
for s in script["scenes"]:
    k = tm[s["id"]]
    scenes.append({"id": s["id"], "start": k["start"], "duration": k["duration"], "audio": k["audio"], "lines": s["onscreen_text"].split("\n")})
    shutil.copy(ep / "audio" / k["audio"], pub / "audio" / k["audio"])
json.dump({"total": timing["total"], "as_of": script["as_of"], "brand": series["brand"], "fps": series["format"]["fps"],
           "scenes": scenes, "cues": cues}, open(pub / "data.json", "w", encoding="utf-8"), ensure_ascii=False)
print("ok", len(scenes), len(cues))
