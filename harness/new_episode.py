"""새 편 생성: python harness/new_episode.py <series_dir> <slug> [group]

group: 여러 편이 공유하는 자료 묶음 이름 → <series>/videos/_shared/<group>/ (없으면 생성)
"""
import json, shutil, sys, datetime
from pathlib import Path

sd, slug = Path(sys.argv[1]), sys.argv[2]
group = sys.argv[3] if len(sys.argv) > 3 else ""
ep_id = f"{datetime.date.today():%Y%m%d}-{slug}"
dst = sd / "videos" / ep_id
if dst.exists():
    sys.exit(f"이미 있음: {dst}")
shutil.copytree(sd / "templates" / "episode", dst)
for d in ("refs", "research", "audio", "subs", "assets", "thumb", "final"):
    (dst / d).mkdir(exist_ok=True)
meta = json.loads((dst / "episode.json").read_text(encoding="utf-8"))
meta["id"], meta["group"] = ep_id, group
(dst / "episode.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
if group:
    (sd / "videos" / "_shared" / group).mkdir(parents=True, exist_ok=True)
print(dst)
