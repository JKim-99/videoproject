"""review.md 편집 내용을 script.json / publish.json에 반영: python harness/apply_review.py <episode_dir> [--check]

- 장면 블록 <!-- edit:<id> --> … <!-- /edit:<id> -->
    **내레이션**   → scene.narration
    **TTS 읽기**   → 자동 결과(내레이션 + 발음 사전)와 같으면 scene.tts 제거, 다르면 scene.tts
    **자막**       → 자동 분할 결과와 같으면 scene.captions 제거, 다르면 scene.captions (" / " = 줄바꿈)
    **화면 텍스트** → scene.onscreen_text,  **화면 연출** → scene.visual
- <!-- edit:title -->, <!-- edit:pinned_comment -->, <!-- edit:thumbnail --> → publish.json (thumbnail_text: 배지·큰 글자·보조 글자의 줄과 크기)
- 반영 후 validate → review.md 재생성. 반영 결과 script.json이 바뀌면 승인(approve)은 다시 받아야 한다.
- --check: 반영하지 않고 review.md와 script.json/publish.json이 일치하는지만 검사(불일치 시 종료코드 1)
"""
import json, re, sys
from pathlib import Path
from common import load, series_dir, tts_text, caption_chunks, thumb_from_md, default_thumb

BLOCK = re.compile(r"<!-- edit:([a-z0-9_]+) -->\n(.*?)\n<!-- /edit:\1 -->", re.S)
LABELS = {"내레이션": "narration", "TTS 읽기": "tts", "자막": "captions", "화면 텍스트": "onscreen", "화면 연출": "visual"}


def parse_scene(body):
    out, cur = {}, None
    for line in body.split("\n"):
        m = re.match(r"^\*\*(.+?)\*\*", line)
        if m and m.group(1) in LABELS:
            cur = LABELS[m.group(1)]; out[cur] = []; continue
        if cur is not None: out[cur].append(line)
    res = {}
    for k, lines in out.items():
        if k in ("captions", "onscreen"):
            res[k] = [l[2:].strip() for l in lines if l.startswith("- ")]
        else:
            res[k] = " ".join(l.strip() for l in lines if l.strip())
    return res


def merged(ep):
    """review.md 내용을 적용한 (script, publish) 사본과 변경 목록."""
    sd = series_dir(ep); cfg = load(sd / "series.json")
    pron = load(sd / "pronunciation.json") if (sd / "pronunciation.json").exists() else {}
    script = load(ep / "script.json"); pub = load(ep / "publish.json") if (ep / "publish.json").exists() else {}
    blocks = dict(BLOCK.findall((ep / "review" / "review.md").read_text(encoding="utf-8")))
    changes, cap = [], cfg["caption"]
    for s in script["scenes"]:
        if s["id"] not in blocks: changes.append(f"[{s['id']}] review.md에 블록 없음(무시)"); continue
        e = parse_scene(blocks[s["id"]]); before = json.dumps(s, ensure_ascii=False, sort_keys=True)
        if e.get("narration"): s["narration"] = e["narration"]
        auto_tts = tts_text({"narration": s["narration"]}, pron)
        if "tts" in e:
            if e["tts"] and e["tts"] != auto_tts: s["tts"] = e["tts"]
            else: s.pop("tts", None)
        if "captions" in e:
            caps = [c.replace(" / ", "\n") for c in e["captions"]]
            if not caps or caps == caption_chunks({"narration": s["narration"]}, cap): s.pop("captions", None)
            else: s["captions"] = caps
        if "onscreen" in e: s["onscreen_text"] = "\n".join(e["onscreen"])
        if "visual" in e: s["visual"] = e["visual"]
        if json.dumps(s, ensure_ascii=False, sort_keys=True) != before: changes.append(f"[{s['id']}] 변경")
    for key in ("title", "pinned_comment"):
        if key in blocks:
            val = blocks[key].strip("\n") if key == "pinned_comment" else blocks[key].strip()
            if pub.get(key, "") != val: pub[key] = val; changes.append(f"[publish.{key}] 변경")
    if "thumbnail" in blocks:
        new = thumb_from_md(blocks["thumbnail"]); old = pub.get("thumbnail_text") or default_thumb(script)
        if new != old: pub["thumbnail_text"] = new; changes.append("[publish.thumbnail_text] 변경")
    return script, pub, changes


def main(argv):
    ep = Path(argv[0]); check = "--check" in argv
    script, pub, changes = merged(ep)
    real = [c for c in changes if c.endswith("변경")]
    if check:
        for c in real: print("✗ review.md에 반영 안 된 수정:", c)
        print("OK (review.md = script.json/publish.json)" if not real else "→ python harness/apply_review.py 로 반영 필요")
        return 1 if real else 0
    if not real: print("변경 없음"); return 0
    (ep / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if pub: (ep / "publish.json").write_text(json.dumps(pub, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for c in changes: print("•", c)
    import validate, review
    rc = validate.main(str(ep))
    review.main(str(ep))
    print("반영 완료. script.json이 바뀌었으면 다시 검토 후 approve 필요." + (" (validate 실패 항목 확인)" if rc else ""))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
