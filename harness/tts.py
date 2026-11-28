"""장면별 TTS + 병합 자막 + timing.json: python harness/tts.py <episode_dir>"""
import re, subprocess, sys, json
from pathlib import Path
from common import load, series_dir, duration, ts, parse_ts

CUE = re.compile(r"(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)\n(.*?)(?:\n\n|\Z)", re.S)

def main(ep):
    ep = Path(ep); sd = series_dir(ep)
    cfg = load(sd / "series.json"); v = cfg["voice"]
    pron = load(sd / "pronunciation.json") if (sd / "pronunciation.json").exists() else {}
    script = load(ep / "script.json")
    (ep / "audio").mkdir(exist_ok=True); (ep / "subs").mkdir(exist_ok=True)
    t, timing, cues = 0.0, [], []
    for s in script["scenes"]:
        text = s["narration"]
        for k, r in pron.items(): text = text.replace(k, r)
        mp3, srt = ep / "audio" / f"scene_{s['id']}.mp3", ep / "audio" / f"scene_{s['id']}.srt"
        subprocess.run([sys.executable, "-m", "edge_tts", "--voice", v["name"], f"--rate={v['rate']}", f"--pitch={v['pitch']}",
                        "--text", text, "--write-media", str(mp3), "--write-subtitles", str(srt)], check=True)
        d = duration(mp3)
        timing.append({"id": s["id"], "start": round(t, 3), "duration": round(d, 3), "audio": mp3.name})
        for a, b, body in CUE.findall(srt.read_text(encoding="utf-8")):
            cues.append((t + parse_ts(a), t + parse_ts(b), body.strip()))
        t += d + v["scene_gap_sec"]
    (ep / "audio" / "timing.json").write_text(json.dumps({"total": round(t, 3), "scenes": timing}, ensure_ascii=False, indent=1), encoding="utf-8")
    (ep / "subs" / "ko.srt").write_text("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{x}\n" for i, (a, b, x) in enumerate(cues, 1)), encoding="utf-8")
    print(f"총 {t:.1f}s, 장면 {len(timing)}개 → audio/timing.json, subs/ko.srt")

if __name__ == "__main__":
    main(sys.argv[1])
