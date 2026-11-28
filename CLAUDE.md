# videoproject 하네스 (유튜브 시리즈 제작)

> 상세 규격: `harness/FORMAT.md`를 먼저 읽을 것.

구조: `harness/`(공용 스크립트) + `<series>/`(채널·시리즈별 설정과 지시서) + `<series>/videos/<날짜-slug>/`(편별 산출물).

## 규칙
- 시리즈 공통 값(음성, 색, 길이, 규칙)은 `<series>/series.json` 한 곳에서만 바꾼다.
- 편의 단일 원본은 `script.json`. 음성·자막·타이밍·영상은 여기서 파생한다.
- 작업 전 `<series>/guides/*.md`(대본/영상/TTS/자막/썸네일·게시 지시서)를 읽고 따른다.
- 수치·날짜는 `research/sources.md`에 출처와 확인일을 기록하고, 화면에 "예측", "정보 기준일"을 표기한다.
- 업로드는 비공개 기본, 사용자 승인 후에만. 단계별 오케스트레이션은 youtube-pipeline 스킬.

## 명령 (Git Bash, 앞에 PYTHONUTF8=1)
- 새 편: `python harness/new_episode.py civiljobmap <slug>`
- 검증: `python harness/validate.py <episode_dir>`
- 음성+자막+타이밍: `python harness/tts.py <episode_dir>`
- 영상: Remotion이 `audio/timing.json`을 읽어 렌더 → `final/`
