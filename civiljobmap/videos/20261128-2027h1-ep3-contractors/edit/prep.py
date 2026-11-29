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
    k = tm[s["id"]]; lines = s["onscreen_text"].split("\n")
    sc = {"id": s["id"], "start": k["start"], "duration": k["duration"], "audio": k["audio"], "lines": lines}
    if s["id"].startswith("item") and any(x.startswith("접수:") for x in lines):
        yrs = []; pred = ""; extra = []; quals = []
        for x in lines[1:]:
            if x.startswith("접수:"):
                for p in x[3:].split("·"):
                    m = re.match(r"^\s*(\d\d)\.(.*)$", p); yrs.append({"y": "20" + m.group(1), "label": m.group(2).strip(), "m": int(re.search(r"\d+", m.group(2)).group())})
            elif x.startswith("자격:"):
                o, r, pf = [v.strip() for v in x[3:].split("|")]; quals.append({"org": o, "req": r, "pref": pf})
            elif x.startswith("2027 예상:"): pred = x.split(":", 1)[1].strip()
            else: extra.append(x)
        sc["track"] = {"org": lines[0], "years": yrs, "pred": pred, "pm": int(re.search(r"\d+", pred).group()), "note": " · ".join(extra), "quals": quals}
    scenes.append(sc)
    shutil.copy(ep / "audio" / k["audio"], pub / "audio" / k["audio"])
pubj = json.load(open(ep / "publish.json", encoding="utf-8")) if (ep / "publish.json").exists() else {}
thumb = pubj.get("thumbnail_text") or {"badge": "예측", "corner": "2027 상반기", "lines": [], "sub": []}
from PIL import ImageFont
def fit(txt, sz, maxw=920):
    while sz > 40 and ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", sz).getlength(txt) > maxw: sz -= 4
    return sz
for x in thumb["lines"] + thumb["sub"]: x["size"] = fit(x["text"], x["size"])
json.dump({"thumb": thumb, "total": timing["total"], "as_of": script["as_of"], "brand": series["brand"], "fps": series["format"]["fps"],
           "scenes": scenes, "cues": cues}, open(pub / "data.json", "w", encoding="utf-8"), ensure_ascii=False)
print("ok", len(scenes), len(cues))
