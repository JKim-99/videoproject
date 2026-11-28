# 하네스 형식 규격 (다른 세션은 이 문서를 먼저 읽을 것)

## 1. 폴더 구조
```
videoproject/
├─ CLAUDE.md                 # 진입 문서(규칙·명령)
├─ harness/                  # 공용 스크립트 (시리즈 무관)
│  ├─ new_episode.py  validate.py  review.py  apply_review.py  approve.py
│  ├─ tts.py  verify_audio.py  common.py
│  ├─ README.md (제작 요소 표)   FORMAT.md (이 문서)
└─ <series>/                 # 예: civiljobmap
   ├─ series.json            # 시리즈 공통 값
   ├─ pronunciation.json     # TTS 발음 교정 {"원문":"읽기"}
   ├─ guides/01~05-*.md      # 단계별 지시서
   ├─ templates/episode/     # 새 편 템플릿
   └─ videos/
      ├─ _shared/<group>/       # 여러 편이 공유하는 기획·레퍼런스·조사 원자료
      └─ <YYYYMMDD-slug>/       # 편별 산출물 (1편 = 1폴더)
      ├─ brief.md  episode.json  script.json  publish.json
      ├─ refs/  research/sources.md  assets/
      ├─ audio/ (scene_<id>.mp3/.srt, timing.json)   ← tts.py 생성
      ├─ subs/ko.srt                                  ← tts.py 생성
      ├─ review/ (review.md 편집 가능, storyboard.png)   ← review.py 생성, apply_review.py로 역반영
      ├─ edit/ (Remotion)  thumb/  final/  publish.json
```

## 2. 파일별 역할과 작성자
| 파일 | 역할 | 누가/언제 |
|---|---|---|
| series.json | 음성·색·길이·규칙·게시 기본값 | 사람 승인 후 수정, 편에서 직접 수정 금지 |
| guides/*.md | 단계별 규칙(대본/영상/TTS/자막/게시) | 규칙 변경 시에만 수정 |
| _shared/<group>/ | 시리즈 묶음 공통 기획(brief.md)·refs·research 원자료 | 기획·조사 단계 |
| brief.md | 이 편의 목표·구성(시리즈와 다른 점만) | 기획 단계 |
| research/sources.md | 이 편 대본에 쓰는 수치·날짜의 출처와 검증 상태 | 자료조사 단계 |
| script.json | **단일 원본** 대본 | 대본 단계 |
| audio/timing.json, subs/ko.srt | 파생물 | tts.py만 생성(수동 편집 금지) |
| publish.json | 제목·설명·태그·공개 설정 | 게시 단계 |

## 3. 스키마
**series.json**: channel, handle, language, format{type,width,height,fps,min_sec,max_sec}, voice{name,rate,pitch,scene_gap_sec}, brand{navy,orange,white,font}, caption{font,max_chars_per_line,max_lines,safe_bottom_ratio}, audio{lufs,bgm_duck_db}, rules{chars_per_sec_max,require_as_of,require_sources,as_of_label,forecast_label}, publish{privacy,category,tags}

**script.json**
```json
{"title":"", "as_of":"2026.11",
 "scenes":[{"id":"hook|basis|item1..|todo|cta", "narration":"", "tts":"(선택)", "visual":"", "onscreen_text":"", "source":"item*만 필수"}]}
```
- id는 영문 소문자/숫자/_, 순서대로 hook → basis → item1.. → todo → cta, 파일명에 쓰이므로 중복 금지.
- `narration` = **화면 자막 표기** (아라비아 숫자, 약어 원문). 음성은 narration에 pronunciation.json을 적용해 읽음.
- `tts` = 발음 사전으로 해결 안 될 때만 쓰는 읽기 전용 문장(자막에는 안 나옴).
- `captions`(선택) = 자동 분할이 어색할 때 쓰는 수동 자막 덩어리 목록(["줄1
줄2", ...]). 이어 붙이면 narration과 같아야 함(validate 검사).
- `source` = sources.md `항목` 값(여러 개는 쉼표).

**episode.json**: id, series, group(_shared 묶음명, 없으면 ""), title, as_of, sources_file, status (brief → refs → research → script → audio → render → thumb → ready → uploaded)

**research/sources.md**: 표 `| 항목 | 값 | 출처 URL | 검증 상태 | 확인일 |`. 검증 상태 = `원문 확인`(확인일 필수) / `검색 요약`. script.json의 source 값은 항목 열과 일치(validate.py 검사), 렌더 전 모두 `원문 확인`이어야 함.

**audio/timing.json**: `{"total":sec, "scenes":[{"id","start","duration","audio","chars_per_sec"}]}` — Remotion은 이 값으로 장면 길이를 정한다.

**subs/ko.srt**: narration 원문, 한 줄 ≤ max_chars_per_line, ≤ max_lines줄, 겹침 없음 (tts.py 생성).

**publish.json**: title, description, tags[], privacy, category, publish_at, thumbnail, pinned_comment, sources[{label,url}], credits{bgm[{title,artist,url,license}], assets[]}

## 4. 작업 순서와 명령 (Git Bash, PYTHONUTF8=1)
1. `python harness/new_episode.py <series> <slug> [group]` → 템플릿 복제 (+ `_shared/<group>/`)
2. brief.md → refs → research/sources.md (사용자 확인)
3. script.json·publish.json(제목·고정 댓글) 작성 → `python harness/validate.py <ep>`
4. `python harness/review.py <ep>` → review/review.md + storyboard.png **(음성·자막 파일은 아직 만들지 않음)**
5. 사용자가 review.md를 직접 수정 → `python harness/apply_review.py <ep>` (script.json/publish.json 반영 + 재검증 + review 재생성). 반복.
6. 사용자 승인 → `python harness/approve.py <ep>` (현재 script.json 해시 기록)
7. 제작: `python harness/tts.py <ep>` (승인 해시 불일치·review.md 미반영 수정이 있으면 거부) → `validate.py`(실측) → `verify_audio.py`(Whisper 받아쓰기로 'TTS 읽기'와 대조) → Remotion 렌더 → final/
   - 보장: ko.srt 자막 = review.md 자막 목록(불일치 시 중단), 음성 = review.md 'TTS 읽기' 문장
8. 썸네일 → youtube-upload dry-run → 사용자 승인 후 업로드(비공개) → 고정 댓글 작성·Studio에서 고정

## 5. 불변 규칙
- 예측은 "예측/예상"으로 표기, 화면에 "예측" 배지와 "정보 기준일" 표기.
- 출처 없는 수치 금지. 기업 로고 사용 금지(텍스트 표기). 해마다 크게 바뀌는 채용 인원은 쓰지 않음.
- URL은 화면에 넣지 않고 고정 댓글로(guides/05).
- 하단 33%는 자막·핵심 정보 배치 금지(YouTube UI 영역).
- 업로드·공개 전환은 반드시 사용자 승인.
