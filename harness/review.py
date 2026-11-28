"""검토 자료 생성: python harness/review.py <episode_dir>

음성·자막 파일을 만들기 전에 실행한다. 출력 (<episode_dir>/review/):
- review.md      : 장면별 편집 블록(내레이션·TTS 읽기·자막·화면 텍스트·화면 연출) + 제목·고정 댓글 편집 블록
                   + 읽기 전용 정보(출처, 예상 길이). 사용자가 이 파일을 직접 고친 뒤
                   `python harness/apply_review.py <episode_dir>`로 script.json / publish.json에 반영한다.
- storyboard.png : 장면별 구도 목업(밝은 테마, 하단 33% UI 금지 영역, 예측 배지, 정보 기준일)

여기 보이는 'TTS 읽기'와 '자막'이 tts.py가 실제로 쓰는 값과 같다(common.tts_text / common.caption_chunks 공용).
"""
import re, sys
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


def frame(scene, cfg, as_of, idx=None, total=None, W=1080, H=1920):
    """장면 하나의 구도 목업 (에디토리얼형: 큰 번호·타임라인·캡처 자리·어학/자격 줄)."""
    b = cfg["brand"]
    bg, navy = hexrgb(b.get("bg", "#F4F1EA")), hexrgb(b.get("navy", "#102542"))
    sub, orange, white = hexrgb(b.get("subtext", "#5B6B82")), hexrgb(b["orange"]), hexrgb(b["white"])
    img = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(img)
    UI = int(H * (1 - cfg["caption"]["safe_bottom_ratio"]))
    Fb = lambda n: ImageFont.truetype(FONT_B, n); Fr = lambda n: ImageFont.truetype(FONT_R, n)
    d.text((60, 52), cfg.get("channel", ""), font=Fb(30), fill=navy)
    d.text((W - 60, 52), f"2027 상반기 공채 {cfg['rules']['forecast_label']} · {cfg['rules']['as_of_label']} {as_of}", font=Fr(26), fill=sub, anchor="ra")
    d.line((60, 105, W - 60, 105), fill=navy, width=3)
    lines = [x for x in (scene.get("onscreen_text") or "").split("\n") if x]
    kv = {}; rows = []; extra = []
    for ln in lines[1:]:
        m = re.match(r"^(접수|공고|1차 접수|2027 예상|어학|자격): (.*)$", ln)
        if m and m.group(1) in ("접수", "공고", "1차 접수"): kv["tl"] = m.group(2)
        elif m and m.group(1) == "2027 예상": kv["pred"] = m.group(2)
        elif m: rows.append((m.group(1), m.group(2)))
        else: extra.append(ln)
    title = lines[0] if lines else scene["id"]
    is_item = scene["id"].startswith("item")
    if not is_item: extra = []
    y = 125
    if is_item and idx:
        d.text((60, y), f"{idx:02d}", font=Fb(170), fill=navy); d.text((300, y + 95), f"/ {total:02d}", font=Fb(50), fill=sub); y += 235
        d.text((60, y), title, font=Fb(110 if len(title) <= 8 else 78), fill=navy); y += 190
    else:
        y = 330
        for t in lines:
            fs = 104 if len(t) <= 9 else 80
            while d.textlength(t, font=Fb(fs)) > W - 120: fs -= 4
            d.text((60, y), t, font=Fb(fs), fill=navy); tw_ = int(d.textlength(t, font=Fb(fs))); y += int(fs * 1.45)
        d.rectangle((60, y, 60 + tw_, y + 16), fill=orange)
        y += 200
    if "tl" in kv:
        d.text((60, y), "최근 3년 공고 시기", font=Fb(34), fill=sub); ty = y + 130
        d.line((60, ty + 40, W - 60, ty + 40), fill=navy, width=3)
        pts = [p.strip() for p in kv["tl"].split("·")]; n = len(pts) + (1 if "pred" in kv else 0); step = (W - 120) / n
        for i, p in enumerate(pts):
            m = re.match(r"^(\d\d)\.(.*)$", p); yr, mo = (f"20{m.group(1)}", m.group(2)) if m else ("", p); x = 60 + step * (i + .5)
            d.ellipse((x - 14, ty + 26, x + 14, ty + 54), fill=navy); d.text((x, ty - 30), mo, font=Fb(60), fill=navy, anchor="mm"); d.text((x, ty + 100), yr, font=Fr(30), fill=sub, anchor="mm")
        if "pred" in kv:
            x = 60 + step * (n - .5); mo = kv["pred"].split("(")[0].strip()
            d.line((60 + step * (n - 1.5), ty + 40, x - 22, ty + 40), fill=orange, width=3); d.ellipse((x - 22, ty + 18, x + 22, ty + 62), outline=orange, width=6, fill=bg)
            d.text((x, ty - 30), mo, font=Fb(56), fill=orange, anchor="mm"); d.text((x, ty + 100), "2027 예측", font=Fb(30), fill=orange, anchor="mm")
        y = ty + 190
    if scene.get("shot") or (is_item and scene.get("source")):
        d.rounded_rectangle((45, y, W - 45, y + 90), 6, fill=white, outline=(207, 201, 188), width=2)
        d.text((W / 2, y + 45), "공고 화면 캡처 (제작 시 삽입)", font=Fr(30), fill=sub, anchor="mm")
        d.text((60, y + 104), "출처: 공식 채용 공고문", font=Fr(26), fill=sub); y += 160
    for ex in extra:
        d.text((60, y), ex, font=Fb(46), fill=navy); y += 80
    if rows:
        d.line((60, y - 10, W - 60, y - 10), fill=(207, 201, 188), width=2); y += 20
        for k, v in rows:
            d.text((60, y + 6), k, font=Fb(36), fill=sub); d.text((210, y), v, font=Fb(46 if len(v) <= 16 else 38), fill=navy); y += 80
    cap_top = UI - 190
    d.rounded_rectangle((60, cap_top, W - 60, UI - 50), 24, fill=navy)
    d.text((W / 2, (cap_top + UI - 50) / 2), "자막 (14자 × 2줄)", font=Fb(40), fill=white, anchor="mm")
    ov = Image.new("RGBA", (W, H - UI), (255, 80, 80, 60)); img.paste(ov, (0, UI), ov)
    d.text((W / 2, UI + (H - UI) / 2), f"YouTube UI 영역 ({int(cfg['caption']['safe_bottom_ratio'] * 100)}%)", font=Fr(34), fill=(200, 60, 60), anchor="mm")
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
    items = [s["id"] for s in scenes if s["id"].startswith("item")]; n_items = len(items); item_no = {k: i + 1 for i, k in enumerate(items)}
    for i, s in enumerate(scenes):
        x, y = 20 + (i % cols) * (tw + 20), 20 + (i // cols) * (th + 60)
        sheet.paste(frame(s, cfg, script.get("as_of", ""), item_no.get(s["id"]), n_items).resize((tw, th)), (x, y))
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
