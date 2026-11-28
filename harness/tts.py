"""장면별 TTS + 병합 자막 + timing.json: python harness/tts.py <episode_dir>

- 음성: scene.tts(있으면) 또는 scene.narration에 발음 사전을 적용해 edge-tts로 생성
- 자막: 화면 표기용 scene.narration을 그대로 사용 (발음 교정이 자막에 노출되지 않음)
        caption.max_chars_per_line × caption.max_lines 단위로 쪼개고,
        edge-tts 문장 구간 안에서 글자 수 비율로 시간 배분, 겹침 제거
- 실제 음성 길이로 말하기 속도(rules.chars_per_sec_max)와 총 길이(format)를 검사
"""
import re, subprocess, sys, json
from pathlib import Path
from common import (load, series_dir, duration, ts, parse_ts, nchars, tts_text,
                    caption_chunks, split_proportional, SENT_SPLIT, script_hash)

CUE = re.compile(r"(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)\n(.*?)(?:\n\n|\Z)", re.S)


def scene_cues(scene, srt_text, cap):
    """장면 하나의 표시용 자막 [(start, end, text)] (장면 내부 상대 시각).
    덩어리는 common.caption_chunks (= review.md에 보인 자막 목록). 시간은 edge-tts 문장 구간에 맞춰 배분."""
    windows = [(parse_ts(a), parse_ts(b)) for a, b, _ in CUE.findall(srt_text)]
    if not windows:
        return []
    chunks = caption_chunks(scene, cap)
    sents = [x for x in SENT_SPLIT.split(scene["narration"].strip()) if x]
    if not scene.get("captions") and len(sents) == len(windows):  # 자동 분할: 문장별 구간에 배분
        out = []
        for sent, (a, b) in zip(sents, windows):
            out += split_proportional(caption_chunks({"narration": sent}, cap), a, b)
        return out
    return split_proportional(chunks, windows[0][0], windows[-1][1])


def main(ep):
    ep = Path(ep); sd = series_dir(ep)
    cfg = load(sd / "series.json"); v, cap, rules, fmt = cfg["voice"], cfg["caption"], cfg["rules"], cfg["format"]
    pron = load(sd / "pronunciation.json") if (sd / "pronunciation.json").exists() else {}
    script = load(ep / "script.json")
    force = "--force" in sys.argv
    meta = load(ep / "episode.json") if (ep / "episode.json").exists() else {}
    if not force:
        import apply_review
        if apply_review.main([str(ep), "--check"]):
            sys.exit("✗ review.md에 반영 안 된 수정이 있습니다 → apply_review.py 실행 후 다시 검토·승인")
        if meta.get("approved", {}).get("script_hash") != script_hash(script):
            sys.exit("✗ 승인되지 않은 대본입니다 (review 확인 후 python harness/approve.py <episode_dir>)")
    (ep / "audio").mkdir(exist_ok=True); (ep / "subs").mkdir(exist_ok=True)
    t, timing, cues, warns = 0.0, [], [], []
    scenes = script["scenes"]
    for i, s in enumerate(scenes):
        mp3, srt = ep / "audio" / f"scene_{s['id']}.mp3", ep / "audio" / f"scene_{s['id']}.srt"
        subprocess.run([sys.executable, "-m", "edge_tts", "--voice", v["name"], f"--rate={v['rate']}",
                        f"--pitch={v['pitch']}", "--text", tts_text(s, pron),
                        "--write-media", str(mp3), "--write-subtitles", str(srt)], check=True)
        d = duration(mp3)
        cps = nchars(s["narration"]) / d
        timing.append({"id": s["id"], "start": round(t, 3), "duration": round(d, 3),
                       "audio": mp3.name, "chars_per_sec": round(cps, 2)})
        if cps > rules["chars_per_sec_max"]:
            warns.append(f"[{s['id']}] 말하기 속도 {cps:.1f}자/초 > {rules['chars_per_sec_max']}")
        for a, b, x in scene_cues(s, srt.read_text(encoding="utf-8"), cap):
            cues.append([t + a, t + b, x])
        t += d + (v["scene_gap_sec"] if i < len(scenes) - 1 else 0)
    for cur, nxt in zip(cues, cues[1:]):  # 겹침 제거
        cur[1] = min(cur[1], nxt[0] - 0.01)
    (ep / "audio" / "timing.json").write_text(
        json.dumps({"total": round(t, 3), "scenes": timing}, ensure_ascii=False, indent=1), encoding="utf-8")
    (ep / "subs" / "ko.srt").write_text(
        "\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{x}\n" for i, (a, b, x) in enumerate(cues, 1)), encoding="utf-8")
    want = [c for sc in scenes for c in caption_chunks(sc, cap)]
    if [x for _, _, x in cues] != want:
        warns.append("ko.srt 자막이 review.md 자막 목록과 다름 (버그) — 렌더 중단")
    if not fmt["min_sec"] <= t <= fmt["max_sec"]:
        warns.append(f"총 길이 {t:.1f}s가 허용 범위 {fmt['min_sec']}~{fmt['max_sec']}s 밖")
    print(f"총 {t:.1f}s, 장면 {len(timing)}개, 자막 {len(cues)}개 → audio/timing.json, subs/ko.srt")
    for w in warns: print("⚠", w)
    return 1 if warns else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
