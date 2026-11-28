# 대본 지시서 (script.json 작성 규칙)
- 단일 원본은 `script.json`. 음성·자막·타이밍·영상이 모두 여기서 파생된다.
- 장면 id 순서: hook → basis → item1, item2 … → todo → cta (validate.py가 검사)
- hook(≤3초): 질문/숫자로 시작. 인사말 금지.
- 필드
  - `narration`: **화면 자막에 그대로 표시되는 문장**. 숫자는 아라비아 숫자(2027년, 3월, 192명), 약어는 원문(LH, NCS, TOEIC).
  - `tts`(선택): narration과 다르게 읽혀야 할 때만 쓴다. 발음 사전으로 해결되면 쓰지 않는다.
  - `captions`(선택): 자동 자막 끊김이 어색할 때만 수동 덩어리 목록 ["줄1
줄2", …]. 이어 붙이면 narration과 같아야 함.
  - `onscreen_text`: 카드·그래픽에 들어갈 요약 텍스트. `visual`: 화면 연출 메모.
  - `source`(item* 필수): research/sources.md의 `항목` 값. 여러 개면 쉼표로 구분.
- narration: 한 장면 1~2문장. 초당 7.5자 이하(series.json rules, TTS 후 실측으로 검사).
- 예측은 반드시 "예상", "예측"을 말로 밝히고, 확정 표현 금지.
- 영어 약어 발음은 `pronunciation.json`에 등록(음성에만 적용, 자막은 원문 유지).
- cta: "공고 뜨면 바로 정리해 드립니다. 구독" 계열 한 문장.
