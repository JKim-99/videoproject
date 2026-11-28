# 영상 지시서 (Remotion)
- 1080x1920, 30fps, 쇼츠. 색: 네이비 #102542 / 주황 #FF7A1A / 흰색. 맑은 고딕 Bold.
- 장면 길이는 `audio/timing.json`의 duration에 맞춘다(하드코딩 금지).
- 기업은 로고 없이 텍스트 카드. 카드 = 기업명 / 과거 공고 시기 → 예상 시기 / 지원자격 1~2줄.
- 화면 하단 33%는 YouTube UI 영역이라 비운다.
- 항상 표시: "예측" 배지, "정보 기준일 YYYY.MM".
- 장면 전환 0.3초 이내, 한 화면 텍스트 3덩어리 이하.
- 컴포넌트는 `civiljobmap/remotion/`에 재사용 가능하게 만든다(Card, Calendar, Checklist, Hook).
