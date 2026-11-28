"""음성 검증: python harness/verify_audio.py <episode_dir> [--threshold 0.85]

tts.py로 만든 audio/scene_<id>.mp3를 faster-whisper(GPU)로 받아쓰기 해서, review.md에 보인 'TTS 읽기' 문장과
글자 유사도를 비교한다(공백·문장부호 제외, 아라비아 숫자는 한글 읽기 차이를 고려해 숫자 제외 비교도 함께).
유사도가 기준 미만인 장면은 ✗로 표시하고 종료코드 1 → 해당 장면 발음 교정(tts/pronunciation.json) 후 재생성.
"""
import difflib, re, sys
from pathlib import Path
from common import load, series_dir, tts_text


def norm(t, drop_digits=False):
    t = re.sub(r"[\s\.,!?·~\-:;\"'()\[\]/]", "", t)
    return re.sub(r"\d", "", t) if drop_digits else t


def main(argv):
    ep = Path(argv[0]); th = float(argv[argv.index("--threshold") + 1]) if "--threshold" in argv else 0.85
    sd = series_dir(ep); script = load(ep / "script.json")
    pron = load(sd / "pronunciation.json") if (sd / "pronunciation.json").exists() else {}
    from faster_whisper import WhisperModel
    try:
        model = WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")
    except Exception as e:  # GPU 불가 시 CPU
        print("GPU 사용 불가, CPU로 진행:", e); model = WhisperModel("medium", device="cpu", compute_type="int8")
    bad = 0
    for s in script["scenes"]:
        want = tts_text(s, pron)
        segs, _ = model.transcribe(str(ep / "audio" / f"scene_{s['id']}.mp3"), language="ko", beam_size=5)
        got = "".join(x.text for x in segs).strip()
        r1 = difflib.SequenceMatcher(None, norm(want), norm(got)).ratio()
        r2 = difflib.SequenceMatcher(None, norm(want, True), norm(got, True)).ratio()
        r = max(r1, r2); ok = r >= th; bad += not ok
        print(f"{'✓' if ok else '✗'} [{s['id']}] {r:.2f}" + ("" if ok else f"\n    기대: {want}\n    인식: {got}"))
    print("음성 검증 OK" if not bad else f"{bad}개 장면 확인 필요"); return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
