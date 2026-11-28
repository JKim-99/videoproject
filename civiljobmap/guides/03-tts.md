# 음성(TTS) 지시서
- 엔진: edge-tts, 목소리/속도는 `series.json > voice` 한 곳에서만 바꾼다(시리즈 일관성).
- 장면별 mp3 생성 → `audio/scene_<id>.mp3`, 길이는 ffprobe로 측정해 `audio/timing.json`에 기록.
- 장면 사이 간격 `scene_gap_sec`.
- 발음 교정이 필요한 단어는 `civiljobmap/pronunciation.json`(원문→읽기)에 추가하고 harness가 자동 치환한다.
- 최종 믹스: 내레이션 기준 -14 LUFS, BGM은 내레이션 구간에서 -18dB 덕킹.
