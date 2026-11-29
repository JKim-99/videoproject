"""script.json 검증: python harness/validate.py <episode_dir>

✗ 오류(종료코드 1) / ⚠ 경고(종료코드 0)
- TTS 전: 장면 순서·id·필수 필드·source↔sources.md 일치·기준일, 예상 길이(추정)
- TTS 후(audio/timing.json이 script.json보다 새로우면): 실제 음성 길이로 속도·총 길이 검사
"""
import re, sys
from pathlib import Path
from common import load, series_dir, nchars, ORDER

EST_CPS = 4.8  # 추정용 말하기 속도(자/초, 공백 제외, 앞뒤 무음 포함). SunHi rate +12% 실측 ≈ 4.7


def read_sources(path):
    """sources.md 표 → {항목: 검증 상태}"""
    rows = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or cells[0] in ("항목", "") or set(cells[0]) <= set("-: "):
            continue
        rows[cells[0]] = cells[3] if len(cells) >= 5 else ""
    return rows


def main(ep):
    ep = Path(ep); sd = series_dir(ep)
    cfg = load(sd / "series.json"); script = load(ep / "script.json")
    rules, fmt, gap = cfg["rules"], cfg["format"], cfg["voice"]["scene_gap_sec"]
    errs, warns = [], []
    scenes = script.get("scenes", [])
    ids = [s.get("id", "") for s in scenes]

    if not scenes: errs.append("scenes 비어 있음")
    if len(set(ids)) != len(ids): errs.append(f"id 중복: {ids}")
    bad = [i for i in ids if not re.fullmatch(r"[a-z0-9_]+", i)]
    if bad: errs.append(f"id는 영문 소문자/숫자/_ 만: {bad}")
    if not ORDER.match(" ".join(ids)): errs.append(f"장면 순서는 hook → basis → item1.. → todo → cta: {ids}")
    if rules["require_as_of"] and not re.fullmatch(r"\d{4}\.\d{2}", script.get("as_of", "")):
        errs.append("as_of(정보 기준일) 없음 또는 형식 오류(YYYY.MM)")

    src_path = ep / "research" / "sources.md"
    sources = read_sources(src_path) if src_path.exists() else None
    if rules["require_sources"] and sources is None: errs.append("research/sources.md 없음")

    est = 0.0
    for s in scenes:
        n = s.get("narration", "").strip()
        if not n: errs.append(f"[{s.get('id')}] narration 없음"); continue
        est += nchars(s.get("tts") or n) / EST_CPS
        if s.get("captions"):
            mc, ml = cfg["caption"]["max_chars_per_line"], cfg["caption"].get("max_lines", 2)
            if re.sub(r"\s", "", "".join(s["captions"])) != re.sub(r"\s", "", n):
                errs.append(f"[{s['id']}] captions를 이어 붙인 글자가 narration과 다름")
            for c in s["captions"]:
                ls = c.split("\n")
                if len(ls) > ml or any(len(x) > mc for x in ls): errs.append(f"[{s['id']}] captions 규격 초과({mc}자×{ml}줄): {c!r}")
        if s["id"].startswith("item"):
            src = s.get("source", "").strip()
            if not src: errs.append(f"[{s['id']}] source 없음")
            elif sources is not None:
                for key in [x.strip() for x in src.split(",")]:
                    if key not in sources: errs.append(f"[{s['id']}] source '{key}'가 sources.md 항목에 없음")
                    elif sources[key] not in ("원문 확인", "교차 확인"): warns.append(f"[{s['id']}] '{key}' 검증 상태: {sources[key] or '미기재'} (교차 확인 전)")
        if s["id"] == "hook" and nchars(n) / EST_CPS > 3.5:
            warns.append(f"[hook] 예상 {nchars(n) / EST_CPS:.1f}s (권장 3초 이내)")
    est += gap * max(len(scenes) - 1, 0)
    print(f"예상 길이 ≈ {est:.0f}s (추정, 허용 {fmt['min_sec']}~{fmt['max_sec']}s)")
    if not fmt["min_sec"] <= est <= fmt["max_sec"]: warns.append("예상 길이가 범위 밖 (TTS 후 실측으로 최종 판단)")

    tj = ep / "audio" / "timing.json"
    if tj.exists():
        if tj.stat().st_mtime < (ep / "script.json").stat().st_mtime:
            warns.append("timing.json이 script.json보다 오래됨 → tts.py 재실행 필요")
        else:
            timing = load(tj)
            print(f"실측 길이 = {timing['total']:.1f}s")
            if not fmt["min_sec"] <= timing["total"] <= fmt["max_sec"]: errs.append("실측 길이 범위 벗어남")
            for t in timing["scenes"]:
                if t.get("chars_per_sec", 0) > rules["chars_per_sec_max"]:
                    errs.append(f"[{t['id']}] 실측 속도 {t['chars_per_sec']}자/초 > {rules['chars_per_sec_max']}")

    for e in errs: print("✗", e)
    for w in warns: print("⚠", w)
    print("OK" if not errs else f"{len(errs)}건 실패"); return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
