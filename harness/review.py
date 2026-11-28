"""검토 자료 생성: python harness/review.py <episode_dir>

음성·자막 파일을 만들기 전에 실행한다. 출력 (<episode_dir>/review/):
- review.md      : 장면별 편집 블록(내레이션·TTS 읽기·자막·화면 텍스트·화면 연출) + 제목·고정 댓글 편집 블록
                   + 읽기 전용 정보(출처, 예상 길이). 사용자가 이 파일을 직접 고친 뒤
                   `python harness/apply_review.py <episode_dir>`로 script.json / publish.json에 반영한다.
- storyboard.png : 장면별 구도 목업(밝은 테마, 하단 33% UI 금지 영역, 예측 배지, 정보 기준일)

여기 보이는 'TTS 읽기'와 '자막'이 tts.py가 실제로 쓰는 값과 같다(common.tts_text / common.caption_chunks 공용).
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from common import load, series_dir, nchars, tts_text, caption_chunks, EST_CPS

FONT_B = "C:/Windows/Fonts/malgunbd.ttf"
FONT_R = "C:/Windows/Fonts/malgun.ttf"


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def read_sources(path):
    rows = {}
    if not path.exists(): return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 5 and c[0] != "항목" and not set(c[0]) <= set("-: "):
            rows[c[0]] = {"value": c[1], "url": c[2], "status": c[3], "date": c[4]}
    return rows


def frame(scene, cfg, as_of, W=1080, H=1920):
    """장면 하나의 구도 목업 (밝은 테마)."""
    b = cfg["brand"]
    bg, card, text = hexrgb(b.get("bg", "#F4F6FA")), hexrgb(b.get("card", "#FFFFFF")), hexrgb(b.get("text", b["navy"]))
    sub, orange, white = hexrgb(b.get("subtext", "#5B6B82")), hexrgb(b["orange"]), hexrgb(b["white"])
    img = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(img)
    safe_top = int(H * (1 - cfg["caption"]["safe_bottom_ratio"]))
    # 상단 고정: 예측 배지 + 정보 기준일
    d.rounded_rectangle([50, 70, 230, 140], radius=35, fill=orange)
    d.text((140, 105), cfg["rules"]["forecast_label"], font=ImageFont.truetype(FONT_B, 40), fill=white, anchor="mm")
    d.text((W - 50, 105), f"{cfg['rules']['as_of_label']} {as_of}", font=ImageFont.truetype(FONT_R, 34), fill=sub, anchor="rm")
    d.text((W / 2, 205), scene["id"].upper(), font=ImageFont.truetype(FONT_B, 32), fill=orange, anchor="mm")
    lines = [x for x in (scene.get("onscreen_text") or "").split("\n")]
    # 카드
    top, bottom = 260, safe_top - 290
    d.rounded_rectangle([60, top + 8, W - 60, bottom + 8], radius=40, fill=tuple(max(0, v - 18) for v in bg))
    d.rounded_rectangle([60, top, W - 60, bottom], radius=40, fill=card)
    y = top + 60
    if lines and lines[0]:
        f_t = ImageFont.truetype(FONT_B, 84 if len(lines[0]) <= 9 else 66)
        d.text((W / 2, y), lines[0], font=f_t, fill=text, anchor="ma"); y += 140
        d.line([140, y - 30, W - 140, y - 30], fill=(225, 230, 238), width=3)
    for ln in lines[1:]:
        hi = "예상" in ln or "2027" in ln
        f_b = ImageFont.truetype(FONT_B if hi else FONT_R, 50 if len(ln) <= 18 else 40)
        bb = d.textbbox((W / 2, y), ln, font=f_b, anchor="ma")
        if hi: d.rounded_rectangle([bb[0] - 30, bb[1] - 18, bb[2] + 30, bb[3] + 18], radius=22, fill=orange)
        d.text((W / 2, y), ln, font=f_b, fill=white if hi else text, anchor="ma"); y += 120
    # 자막 영역
    d.rounded_rectangle([90, safe_top - 240, W - 90, safe_top - 50], radius=24, fill=(16, 37, 66))
    d.text((W / 2, safe_top - 145), "자막 (14자 × 2줄)", font=ImageFont.truetype(FONT_B, 40), fill=white, anchor="mm")
    # 하단 33% UI 금지 영역
    ov = Image.new("RGBA", (W, H - safe_top), (255, 80, 80, 60)); img.paste(ov, (0, safe_top), ov)
    d.text((W / 2, safe_top + (H - safe_top) / 2), "YouTube UI 영역 (배치 금지)", font=ImageFont.truetype(FONT_R, 40),
           fill=(200, 60, 60), anchor="mm")
    return img


def main(ep):
    ep = Path(ep); sd = series_dir(ep)
    cfg = load(sd / "series.json"); script = load(ep / "script.json")
    pron = load(sd / "pronunciation.json") if (sd / "pronunciation.json").exists() else {}
    pub = load(ep / "publish.json") if (ep / "publish.json").exists() else {}
    sources = read_sources(ep / "research" / "sources.md")
    cap, gap = cfg["caption"], cfg["voice"]["scene_gap_sec"]
    out = ep / "review"; out.mkdir(exist_ok=True)
    scenes = script["scenes"]

    # storyboard
    tw, th, cols = 270, 480, 5
    rows_n = (len(scenes) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 20) + 20, rows_n * (th + 60) + 20), (255, 255, 255))
    ds = ImageDraw.Draw(sheet); f_cap = ImageFont.truetype(FONT_B, 22)
    for i, s in enumerate(scenes):
        x, y = 20 + (i % cols) * (tw + 20), 20 + (i // cols) * (th + 60)
        sheet.paste(frame(s, cfg, script.get("as_of", "")).resize((tw, th)), (x, y))
        ds.rectangle([x, y, x + tw - 1, y + th - 1], outline=(210, 215, 225))
        ds.text((x, y + th + 10), f"{i + 1}. {s['id']}  ≈{nchars(s.get('tts') or s['narration']) / EST_CPS:.1f}s", font=f_cap, fill=(30, 40, 60))
    sheet.save(out / "storyboard.png")

    est = sum(nchars(s.get("tts") or s["narration"]) / EST_CPS for s in scenes) + gap * (len(scenes) - 1)
    v = cfg["voice"]; L = []
    L += [f"# 검토 자료: {script['title']}", "",
          f"> 정보 기준일 {script.get('as_of')} · review.py가 script.json·publish.json에서 생성",
          "> **편집 방법**: `<!-- edit:... -->` 블록 안의 내용만 고치세요. 저장 후 `python harness/apply_review.py <편 폴더>`(또는 Claude에게 \"반영해줘\")로 script.json/publish.json에 반영되고 이 파일이 다시 생성됩니다.",
          "> 블록 밖(출처, 예상 길이 등)은 읽기 전용이라 고쳐도 반영되지 않습니다.", "",
          "## 1. 개요",
          f"- 포맷: {cfg['format']['type']} {cfg['format']['width']}x{cfg['format']['height']}, 허용 {cfg['format']['min_sec']}~{cfg['format']['max_sec']}초 · **예상 길이 ≈ {est:.0f}초** (음성 생성 후 실측)",
          f"- 음성: {v['name']} · 속도 {v['rate']} · 장면 간격 {gap}초 → 아래 'TTS 읽기' 문장을 그대로 읽음 (발음 사전 `pronunciation.json` 적용 결과)",
          f"- 자막: 아래 '자막' 목록이 그대로 `subs/ko.srt`와 화면 자막이 됨 (한 항목 = 자막 1개, ` / ` = 줄바꿈, {cap['max_chars_per_line']}자 × {cap.get('max_lines', 2)}줄 이하)",
          "- 구도 목업: `review/storyboard.png` · 링크(URL)는 화면에 넣지 않고 고정 댓글로만 안내", "",
          "## 2. 장면별 편집"]
    for i, s in enumerate(scenes, 1):
        sec = nchars(s.get("tts") or s["narration"]) / EST_CPS
        L += [f"### {i}. `{s['id']}` · 예상 {sec:.1f}초", f"<!-- edit:{s['id']} -->", "**내레이션**", s["narration"], "",
              "**TTS 읽기** (내레이션과 다르게 읽혀야 할 때만 수정)", tts_text(s, pron), "",
              "**자막** (한 줄에 자막 1개, ` / ` = 줄바꿈)"]
        L += [f"- {c.replace(chr(10), ' / ')}" for c in caption_chunks(s, cap)]
        L += ["", "**화면 텍스트** (한 줄 = 화면 한 줄)"]
        L += [f"- {x}" for x in (s.get("onscreen_text") or "").split("\n") if x]
        L += ["", "**화면 연출**", s.get("visual", ""), f"<!-- /edit:{s['id']} -->"]
        if s.get("source"):
            L.append("\n출처 (읽기 전용):")
            for k in [x.strip() for x in s["source"].split(",")]:
                r = sources.get(k)
                L.append(f"- {k}: {r['value']} · {r['status']} {r['date']}" if r else f"- {k}: ⚠ sources.md에 없음")
        L.append("")
    L += ["## 3. 게시 정보 (publish.json)", "**제목**", "<!-- edit:title -->", pub.get("title", ""), "<!-- /edit:title -->", "",
          "**고정 댓글** (링크는 여기에만. 게시 후 Studio에서 직접 고정)", "<!-- edit:pinned_comment -->",
          pub.get("pinned_comment", ""), "<!-- /edit:pinned_comment -->", ""]
    used = {k.strip() for s in scenes for k in s.get("source", "").split(",") if k.strip()}
    ok = sum(1 for k in used if sources.get(k, {}).get("status") == "원문 확인")
    L += ["## 4. 출처 검증 현황", f"- 대본이 쓰는 출처 {len(used)}건 중 원문 확인 {ok}건 (`research/sources.md`)", "",
          "## 5. 확인 체크리스트"]
    L += [f"- [ ] {c}" for c in ["내레이션 내용·말투", "예측 표현(예상/예측)이 빠진 곳 없음", "지원자격 양식 통일(어학 / 자격증)",
                                  "자막 끊김 위치", "TTS 읽기(숫자·약어 발음)", "화면 텍스트 분량과 구도(storyboard.png)",
                                  "고정 댓글 링크와 문구", "출처와 숫자 일치"]]
    (out / "review.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"→ {out / 'review.md'}\n→ {out / 'storyboard.png'}  (예상 {est:.0f}초)")


if __name__ == "__main__":
    main(sys.argv[1])
