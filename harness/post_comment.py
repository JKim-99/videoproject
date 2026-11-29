"""고정 댓글 게시: python harness/post_comment.py <episode_dir>
publish.json.pinned_comment를 episode.json.youtube 영상에 댓글로 올린다(고정은 Studio에서 수동). 인증은 youtube-upload 스킬의 토큰을 쓴다."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/youtube-upload/scripts"))
import yt_upload

ep = Path(sys.argv[1])
meta = json.load(open(ep / "episode.json", encoding="utf-8"))
text = json.load(open(ep / "publish.json", encoding="utf-8"))["pinned_comment"]
vid = meta["youtube"].rstrip("/").split("/")[-1]
yt = yt_upload.get_service()
r = yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()
meta["pinned_comment_id"] = r["id"]
json.dump(meta, open(ep / "episode.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("댓글 게시 완료:", r["id"], "→ Studio에서 직접 고정하세요")
