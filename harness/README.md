# 유튜브 제작 요소 정리

| 단계 | 필요한 것 | 지시/설정 파일 | 도구 |
|---|---|---|---|
| 기획 | 목표·타겟·포맷 | brief.md | - |
| 레퍼런스 | 훅·길이·자막 분석 | refs/ | yt-dlp |
| 자료조사 | 출처·기준일 | research/sources.md | WebSearch, ego-browser |
| 대본 | 장면별 narration/visual | guides/01-script.md, script.json | Claude |
| 음성 | 목소리·속도·발음사전 | guides/03-tts.md, series.json, pronunciation.json | edge-tts |
| 영상 | 레이아웃·브랜드·타이밍 | guides/02-visual.md, timing.json | Remotion |
| 자막 | 스타일·SRT | guides/04-subtitle.md, subs/ko.srt | harness/tts.py |
| 썸네일·게시 | 제목·설명·태그 | guides/05-thumbnail-publish.md, publish.json | Pillow, youtube-upload |

상세 규격은 `FORMAT.md` 참고.

시리즈 일관성은 `series.json`(값) + `guides/`(규칙) + `harness/`(자동화)로 확보하고, 새 편은 `new_episode.py`로 템플릿에서 복제한다.
