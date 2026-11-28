# 자막 지시서
- review.md '자막' 목록이 최종 자막이다(사용자가 거기서 직접 수정 → apply_review.py). tts.py는 승인 후 이 목록 그대로 시간만 입혀 ko.srt 생성(불일치 시 중단).
- TTS 편: harness/tts.py가 `subs/ko.srt`를 자동 생성(수동 편집 금지, 고칠 땐 script.json 수정 후 재생성).
  - 자막 문구 = narration 원문. 한 줄 `caption.max_chars_per_line`(14자), 최대 `caption.max_lines`(2줄)로 단어 경계에서 분할, 마지막에 짧은 한 줄만 남지 않도록 줄 길이를 고르게 맞춤.
  - 시간 = edge-tts 문장 구간 안에서 글자 수 비율 배분, 앞뒤 자막 겹침 없음.
  - 끊김이 어색하면 script.json 장면에 `captions`(수동 덩어리)를 넣고 재생성.
- 쇼츠는 화면 내 스타일 자막이 기본(Remotion이 같은 ko.srt를 읽어 표시). 업로드용 SRT도 함께 제출한다.
- 하단 16% 영역 밖에 배치. 강조 단어(숫자·날짜)는 주황색.
