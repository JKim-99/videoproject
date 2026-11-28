# 제작 환경 (설치된 도구·스킬·GPU·업로드 인증)

> 2026-11-28 환경 구축 세션에서 설치하고 검증한 내용. 도구 사용법이 막히면 이 문서부터 확인할 것.
> 제작 규칙과 형식은 `FORMAT.md`, `<series>/guides/`가 기준이고, 이 문서는 "무엇이 설치돼 있고 어떻게 부르는지"만 다룬다.

## 1. 스킬 (전역 `~/.claude/skills`, 모든 세션에서 사용 가능)
| 단계 | 스킬 | 비고 |
|---|---|---|
| 전체 흐름 | `youtube-pipeline` | 이 프로젝트에서는 하네스(CLAUDE.md/FORMAT.md)를 우선한다 |
| 업로드 | `youtube-upload` | 하네스 publish.json을 그대로 읽음 (아래 4절) |
| 영상 구성·렌더 | Remotion 공식 플러그인 `remotion@remotion` | `/remotion:remotion-create`, remotion-render, remotion-captions 등 |
| ffmpeg 편집 등 | `claude-video-*` 16종 | edit, audio, caption, export, download, image, screenshot, promo, shorts, transcode, analyze 등 |
| 브라우저 | `ego-browser` | 로그인된 사이트 조사, 레퍼런스 확인 |

에이전트: `claude-video-producer`, `claude-video-encoder`, `claude-video-analyst` (`~/.claude/agents`).

## 2. CLI 도구 (모두 동작 확인함)
- ffmpeg 7.0.2 (libass 포함: subtitles/ass 필터로 자막 굽기 가능), ffprobe
- Python 3.14 + `pip --user`: yt-dlp, edge-tts, faster-whisper, youtube-transcript-api, scenedetect, pysrt, Pillow, google-api-python-client
- Node.js LTS v26 + npm/npx (Remotion용)
- edge-tts 한국어 음성: `ko-KR-SunHiNeural`(여), `ko-KR-InJoonNeural`(남), `ko-KR-HyunsuMultilingualNeural`(남)
- 콘솔이 cp949라서 Python/yt-dlp/edge-tts 앞에는 반드시 `PYTHONUTF8=1`을 붙인다. 안 붙이면 한글이 깨진다.
- `yt-dlp`나 `edge-tts`가 "command not found"이면 PATH에 `/c/Users/whddn/AppData/Roaming/Python/Python314/Scripts`가 빠진 것이다. 사용자 PATH에는 이미 등록돼 있으니, Claude Code를 재시작하면 잡힌다.

## 3. GPU (RTX 4060 Ti 8GB)
- 인코딩은 NVENC를 쓴다: `-c:v h264_nvenc -preset p5 -cq 23` (`hevc_nvenc`, `av1_nvenc`도 가능). 디코딩 가속은 `-hwaccel cuda`.
- PyTorch 2.14 cu130 설치됨 (`torch.cuda.is_available()` = True)
- faster-whisper GPU 설정: `WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")`, `language="ko"`
  - pip로 설치한 CUDA 12 DLL(`nvidia-cublas-cu12`, `nvidia-cudnn-cu12`)을 쓴다. `site-packages/nvidia/{cublas,cudnn,cuda_nvrtc}/bin`이 사용자 PATH에 등록돼 있다.
  - `cublas64_12.dll not found` 오류가 나면 PATH 미적용 상태다. 재시작하거나 위 경로를 PATH 앞에 추가한다.
  - PyAV는 `av<17`로 고정해야 한다. av 19는 faster-whisper 1.2.1과 호환되지 않는다.
- VRAM이 8GB라 무거운 모델(Whisper, Demucs, Real-ESRGAN)은 한 번에 하나만 돌린다.
- Real-ESRGAN, Demucs, whisperx는 미설치 상태다. torch 버전이 바뀔 위험이 있어서, 필요해지면 그때 따로 설치한다.

## 4. 유튜브 업로드 (인증 완료)
- 연결된 채널: **토목취업지도** (`UCNulWFbM21nCmxrWM-RMpHQ`)
  - Google 계정 podo12349999@gmail.com, GCP 프로젝트 `divine-catalyst-516104-t3`, OAuth 앱은 외부·테스트 모드
- 인증 파일은 `~/.youtube-upload/client_secret.json`과 `token.json`이다. 프로젝트 폴더에 복사하거나 커밋하지 말 것.
- 명령:
  ```
  PYTHONUTF8=1 python ~/.claude/skills/youtube-upload/scripts/yt_upload.py whoami
  PYTHONUTF8=1 python ~/.claude/skills/youtube-upload/scripts/yt_upload.py upload <episode_dir>/publish.json --dry-run
  PYTHONUTF8=1 python ~/.claude/skills/youtube-upload/scripts/yt_upload.py upload <episode_dir>/publish.json   # 사용자 승인 후에만
  ```
- 하네스 publish.json은 변환 없이 그대로 쓸 수 있다:
  - `category`는 "교육" 같은 이름을 categoryId(27)로 바꿔 읽는다.
  - `publish_at`을 쓴다. 빈 문자열은 미설정으로 처리한다.
  - `video` 값이 없으면 `final/` 안의 mp4 하나를 쓴다. 여러 개면 오류가 나므로 `video`를 지정한다.
  - `captions` 값이 없으면 `subs/ko.srt`를 자막으로 업로드한다.
  - `sources[].url` 중 설명란에 없는 링크는 자동으로 "출처" 항목으로 덧붙인다.
  - `pinned_comment`는 API로 고정할 수 없다. 게시 후 Studio에서 직접 고정해야 한다는 안내만 출력한다.
- 테스트 모드라 인증 토큰이 약 7일 뒤 만료될 수 있다. 만료되면 `yt_upload.py auth`를 실행해 사용자가 브라우저에서 다시 승인한다.
- 비공개 업로드가 기본이다. 공개 전환과 예약은 사용자 승인 후에만 한다. 쇼츠는 세로 9:16, 3분 이하로 만들고 제목이나 설명에 `#Shorts`를 넣는다.

## 5. 선택 API 키 (미설정)
Pexels/Pixabay(스톡 영상), Gemini(이미지·영상 생성, Gemini TTS), ElevenLabs(고품질 TTS). 키가 없으면 해당 claude-video 하위 기능만 못 쓴다.
