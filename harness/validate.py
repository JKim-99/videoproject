"""script.json 검증: python harness/validate.py <episode_dir>"""
import sys
from pathlib import Path
from common import load, series_dir

def main(ep):
    ep = Path(ep); sd = series_dir(ep)
    cfg = load(sd / "series.json"); script = load(ep / "script.json")
    rules, fmt = cfg["rules"], cfg["format"]
    errs, total = [], 0.0
    scenes = script.get("scenes", [])
    if not scenes: errs.append("scenes 비어 있음")
    for s in scenes:
        n = s.get("narration", "").strip()
        if not n: errs.append(f"[{s.get('id')}] narration 없음"); continue
        sec = len(n.replace(" ", "")) / 5.5
        total += sec
        if len(n.replace(" ", "")) / max(sec, 1) > rules["chars_per_sec_max"]: errs.append(f"[{s['id']}] 너무 빠름")
        if s["id"].startswith("item") and not s.get("source"): errs.append(f"[{s['id']}] source 없음")
    if rules["require_as_of"] and not script.get("as_of"): errs.append("as_of(기준일) 없음")
    if rules["require_sources"] and not (ep / "research" / "sources.md").exists(): errs.append("research/sources.md 없음")
    print(f"예상 길이 ≈ {total:.0f}s (허용 {fmt['min_sec']}~{fmt['max_sec']}s)")
    if not fmt["min_sec"] <= total <= fmt["max_sec"]: errs.append("길이 범위 벗어남(추정치)")
    for e in errs: print("✗", e)
    print("OK" if not errs else f"{len(errs)}건 실패"); return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
