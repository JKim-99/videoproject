"""새 편 생성: python harness/new_episode.py <series_dir> <slug>"""
import shutil, sys, datetime
from pathlib import Path
sd, slug = Path(sys.argv[1]), sys.argv[2]
dst = sd / "videos" / f"{datetime.date.today():%Y%m%d}-{slug}"
shutil.copytree(sd / "templates" / "episode", dst)
for d in ("research", "audio", "subs", "assets", "thumb", "final"): (dst / d).mkdir(exist_ok=True)
print(dst)
