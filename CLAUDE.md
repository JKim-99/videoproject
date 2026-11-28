# videoproject 하네스 (유튜브 시리즈 제작)

> 상세 규격: `harness/FORMAT.md`를 먼저 읽을 것.
> 설치된 도구·스킬·GPU·유튜브 업로드 인증 상태: `harness/ENVIRONMENT.md` (업로드는 하네스 publish.json 그대로 사용 가능, 채널 토목취업지도 인증 완료).

구조: `harness/`(공용 스크립트) + `<series>/`(채널·시리즈별 설정과 지시서) + `<series>/videos/<날짜-slug>/`(편별 산출물).

## 규칙
- 시리즈 공통 값(음성, 색, 길이, 규칙)은 `<series>/series.json` 한 곳에서만 바꾼다.
- 편의 단일 원본은 `script.json`. 음성·자막·타이밍·영상은 여기서 파생한다.
- 작업 전 `<series>/guides/*.md`(대본/영상/TTS/자막/썸네일·게시 지시서)를 읽고 따른다.
- 수치·날짜는 `research/sources.md`에 출처와 확인일을 기록하고, 화면에 "예측", "정보 기준일"을 표기한다.
- 업로드는 비공개 기본, 사용자 승인 후에만. 단계별 오케스트레이션은 youtube-pipeline 스킬.

## 명령 (Git Bash, 앞에 PYTHONUTF8=1)
- 새 편: `python harness/new_episode.py civiljobmap <slug> [group]` (group = 여러 편 공유 자료 `videos/_shared/<group>/`)
- 검증: `python harness/validate.py <episode_dir>`
- 검토 자료(음성·자막 생성 전): `python harness/review.py <episode_dir>` → review/review.md(사용자가 직접 편집) + storyboard.png
- 편집 반영: `python harness/apply_review.py <episode_dir>` (review.md → script.json/publish.json)
- 승인 기록: `python harness/approve.py <episode_dir>` (사용자 승인 후에만)
- 제작: `python harness/tts.py <episode_dir>` (승인된 대본만) → `validate.py` → `python harness/verify_audio.py <episode_dir>` → Remotion 렌더 → `final/`
