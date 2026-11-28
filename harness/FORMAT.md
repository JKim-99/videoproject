# 하네스 형식 규격 (다른 세션은 이 문서를 먼저 읽을 것)

## 1. 폴더 구조
```
videoproject/
├─ CLAUDE.md                 # 진입 문서(규칙·명령)
├─ harness/                  # 공용 스크립트 (시리즈 무관)
│  ├─ new_episode.py  validate.py  tts.py  common.py
│  ├─ README.md (제작 요소 표)   FORMAT.md (이 문서)
└─ <series>/                 # 예: civiljobmap
   ├─ series.json            # 시리즈 공통 값
   ├─ pronunciation.json     # TTS 발음 교정 {"원문":"읽기"}
   ├─ guides/01~05-*.md      # 단계별 지시서
   ├─ templates/episode/     # 새 편 템플릿
   └─ videos/<YYYYMMDD-slug>/   # 편별 산출물
      ├─ brief.md  episode.json  script.json
      ├─ refs/  research/sources.md  assets/
      ├─ audio/ (scene_<id>.mp3/.srt, timing.json)   ← tts.py 생성
      ├─ subs/ko.srt                                  ← tts.py 생성
      ├─ edit/ (Remotion)  thumb/  final/  publish.json
```

## 2. 파일별 역할과 작성자
| 파일 | 역할 | 누가/언제 |
|---|---|---|
| series.json | 음성·색·길이·규칙·게시 기본값 | 사람 승인 후 수정, 편에서 직접 수정 금지 |
| guides/*.md | 단계별 규칙(대본/영상/TTS/자막/게시) | 규칙 변경 시에만 수정 |
| brief.md | 이 편의 목표·구성(시리즈와 다른 점만) | 기획 단계 |
| research/sources.md | 모든 수치·날짜의 출처 | 자료조사 단계 |
| script.json | **단일 원본** 대본 | 대본 단계 |
| audio/timing.json, subs/ko.srt | 파생물 | tts.py만 생성(수동 편집 금지) |
| publish.json | 제목·설명·태그·공개 설정 | 게시 단계 |

## 3. 스키마
**series.json**: channel, handle, language, format{type,width,height,fps,min_sec,max_sec}, voice{name,rate,pitch,scene_gap_sec}, brand{navy,orange,white,font}, caption{font,max_chars_per_line,safe_bottom_ratio}, audio{lufs,bgm_duck_db}, rules{chars_per_sec_max,require_as_of,require_sources,as_of_label,forecast_label}, publish{privacy,category,tags}

**script.json**
```json
{"title":"", "as_of":"2026.11",
 "scenes":[{"id":"hook|basis|item1..|todo|cta", "narration":"", "visual":"", "onscreen_text":"", "source":"item*만 필수"}]}
```
- id는 영문/숫자, 순서대로 hook → basis → item* → todo → cta, 파일명에 쓰이므로 중복 금지.
- narration은 TTS가 읽는 문장 그대로(숫자·약어는 읽는 형태로).

**episode.json**: id, series, title, as_of, sources_file, status (brief → refs → research → script → audio → render → thumb → ready → uploaded)

**research/sources.md**: 표 `| 항목 | 값 | 출처 URL | 확인일 |`, script.json의 source 값은 항목 열과 일치.

**audio/timing.json**: `{"total":sec, "scenes":[{"id","start","duration","audio"}]}` — Remotion은 이 값으로 장면 길이를 정한다.

## 4. 작업 순서와 명령 (Git Bash, PYTHONUTF8=1)
1. `python harness/new_episode.py <series> <slug>` → 템플릿 복제
2. brief.md → refs → research/sources.md (사용자 확인)
3. script.json 작성 → `python harness/validate.py <episode_dir>`
4. `python harness/tts.py <episode_dir>` → audio/, subs/
5. Remotion 렌더(timing.json 사용) → final/
6. 썸네일·publish.json → 사용자 승인 후 youtube-upload (비공개 기본)

## 5. 불변 규칙
- 예측은 "예측/예상"으로 표기, 화면에 "예측" 배지와 "정보 기준일" 표기.
- 출처 없는 수치 금지. 기업 로고 사용 금지(텍스트 표기).
- 하단 33%는 자막·핵심 정보 배치 금지(YouTube UI 영역).
- 업로드·공개 전환은 반드시 사용자 승인.
