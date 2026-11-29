import json, re, subprocess
from pathlib import Path

ORDER = re.compile(r"^hook basis (item\d+ )+todo cta$")
SENT_SPLIT = re.compile(r"(?<=[.?!])\s+")


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def series_dir(episode_dir):
    return Path(episode_dir).resolve().parents[1]


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def parse_ts(t):
    h, m, rest = t.split(":"); s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def nchars(text):
    """말하기 속도 계산용 글자 수 (공백 제외)."""
    return len(re.sub(r"\s", "", text))


def tts_text(scene, pron):
    """TTS가 읽을 문장: scene.tts가 있으면 그것, 없으면 narration. 발음 사전은 여기에만 적용."""
    text = scene.get("tts") or scene["narration"]
    for k in sorted(pron, key=len, reverse=True):  # 긴 키 먼저 (부분 치환 방지)
        text = text.replace(k, pron[k])
    return text


def wrap_lines(text, max_chars):
    """단어 경계에서 max_chars 이하 줄로 나눔 (한 단어가 길면 그 단어 단독 줄)."""
    lines, cur = [], ""
    for w in text.split():
        cand = f"{cur} {w}" if cur else w
        if cur and len(cand) > max_chars:
            lines.append(cur); cur = w
        else:
            cur = cand
    if cur: lines.append(cur)
    return lines


def chunk_caption(text, max_chars, max_lines):
    """자막 덩어리 목록. 각 덩어리 = 최대 max_lines줄.
    마지막 덩어리에 짧은 한 줄만 남지 않도록(예: '없습니다.'), 줄 수가 max_lines의 배수가 되는
    더 좁은 폭(최대 5자 좁힘)이 있으면 그 폭으로 다시 줄바꿈해 줄 길이를 고르게 맞춘다."""
    lines = wrap_lines(text, max_chars)
    if len(lines) > 1 and len(lines) % max_lines:
        for mc in range(max_chars - 1, max_chars - 6, -1):
            alt = wrap_lines(text, mc)
            if len(alt) % max_lines == 0 and all(len(x) <= max_chars for x in alt):
                lines = alt; break
    return ["\n".join(lines[i:i + max_lines]) for i in range(0, len(lines), max_lines)]


def split_proportional(chunks, start, end):
    """[start, end] 구간을 덩어리 글자 수 비율로 배분."""
    weights = [max(nchars(c), 1) for c in chunks]
    total, t, out = sum(weights), start, []
    for c, w in zip(chunks, weights):
        d = (end - start) * w / total
        out.append((t, t + d, c)); t += d
    return out


EST_CPS = 4.8  # 추정용 말하기 속도(자/초, 공백 제외, 앞뒤 무음 포함). SunHi rate +12% 실측 ≈ 4.7


def caption_chunks(scene, cap):
    """장면의 최종 자막 덩어리 목록 (review.md에 보이는 것 = ko.srt에 나오는 것).
    scene.captions가 있으면 그대로, 없으면 narration을 문장별로 자동 분할."""
    if scene.get("captions"):
        return list(scene["captions"])
    mc, ml = cap["max_chars_per_line"], cap.get("max_lines", 2)
    out = []
    for sent in [x for x in SENT_SPLIT.split(scene["narration"].strip()) if x]:
        out += chunk_caption(sent, mc, ml)
    return out


def script_hash(script):
    import hashlib
    return hashlib.sha256(json.dumps(script, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


# ---- 썸네일 글자 (publish.json.thumbnail_text <-> review.md 블록) ----
def default_thumb(script):
    """publish.json에 thumbnail_text가 없을 때: hook 화면 텍스트 앞 2줄을 큰 글자로."""
    hook = next((s for s in script["scenes"] if s["id"] == "hook"), script["scenes"][0])
    ls = [x for x in (hook.get("onscreen_text") or "").split("\n") if x][:2]
    return {"badge": "예측", "corner": "2027 상반기", "lines": [{"text": t, "size": 200} for t in ls], "sub": []}


def thumb_to_md(t):
    L = [f"**배지** {t.get('badge', '')}", f"**우측 상단** {t.get('corner', '')}", "",
         "**큰 글자** (한 줄에 1줄, `글자 | 크기px`, 크기 생략 가능)"]
    L += [f"- {x['text']} | {x['size']}" for x in t.get("lines", [])]
    L += ["", "**보조 글자** (큰 글자 아래, 같은 형식)"]
    L += [f"- {x['text']} | {x['size']}" for x in t.get("sub", [])]
    return "\n".join(L)


def thumb_from_md(body):
    t = {"badge": "", "corner": "", "lines": [], "sub": []}; cur = None
    for line in body.split("\n"):
        if line.startswith("**배지**"): t["badge"] = line[len("**배지**"):].strip(); cur = None
        elif line.startswith("**우측 상단**"): t["corner"] = line[len("**우측 상단**"):].strip(); cur = None
        elif line.startswith("**큰 글자**"): cur = "lines"
        elif line.startswith("**보조 글자**"): cur = "sub"
        elif cur and line.startswith("- "):
            txt, _, sz = line[2:].partition("|")
            t[cur].append({"text": txt.strip(), "size": int(sz.strip()) if sz.strip().isdigit() else (200 if cur == "lines" else 56)})
    return t
