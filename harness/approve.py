"""검토 승인 기록: python harness/approve.py <episode_dir>
사용자가 review.md를 확인·승인한 뒤 실행. 현재 script.json 해시를 episode.json.approved에 기록하고
status를 approved로 바꾼다. tts.py(음성·자막 생성)는 승인된 해시와 현재 script.json이 같을 때만 동작한다."""
import datetime, json, sys
from pathlib import Path
from common import load, script_hash
import apply_review

ep = Path(sys.argv[1])
if apply_review.main([str(ep), "--check"]):
    sys.exit("✗ review.md에 반영 안 된 수정이 있어 승인할 수 없습니다 → apply_review.py 먼저")
meta = load(ep / "episode.json")
meta["approved"] = {"script_hash": script_hash(load(ep / "script.json")), "at": datetime.datetime.now().isoformat(timespec="seconds")}
meta["status"] = "approved"
(ep / "episode.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("승인 기록:", meta["approved"])
