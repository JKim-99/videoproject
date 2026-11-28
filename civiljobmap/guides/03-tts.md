# 음성(TTS) 지시서
- 엔진: edge-tts, 목소리/속도는 `series.json > voice` 한 곳에서만 바꾼다(시리즈 일관성).
- 읽을 문장 = `scene.tts`가 있으면 그것, 없으면 `scene.narration` + 발음 사전 치환. **발음 사전은 음성에만 적용**되고 자막은 narration 원문을 쓴다.
- **승인 전에는 음성을 만들지 않는다.** review.md 'TTS 읽기'가 실제 읽는 문장이고, approve 후 tts.py → verify_audio.py(받아쓰기 대조)로 확인.
- 장면별 mp3 생성 → `audio/scene_<id>.mp3`, 실측 길이와 말하기 속도를 `audio/timing.json`에 기록.
- 장면 사이 간격 `scene_gap_sec` (마지막 장면 뒤에는 없음).
- 발음 교정 단어는 `civiljobmap/pronunciation.json`(원문→읽기)에 추가. 긴 키부터 치환한다.
- tts.py가 속도 초과·길이 범위 밖이면 ⚠ 경고 후 종료코드 1 → 대본 수정 후 재생성.
- 최종 믹스: 내레이션 기준 -14 LUFS, BGM은 내레이션 구간에서 -18dB 덕킹.
