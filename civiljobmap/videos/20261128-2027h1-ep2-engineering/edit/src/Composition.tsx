import React from "react";
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring, Easing} from "remotion";
import data from "../public/data.json";
import {MonthTrack, C} from "./MonthTrack";

export const INTRO_SEC = 1;
const FONT = "'Malgun Gothic', 'Noto Sans KR', sans-serif";
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const fade = (f: number, a: number, b = a + 12) => interpolate(f, [a, b], [0, 1], clamp);

type Scene = (typeof data.scenes)[number];

/** 줄 단위 키네틱 타이포 */
const Kinetic: React.FC<{lines: string[]; top: number; size?: number; underlineLast?: boolean; start?: number}> = ({lines, top, size = 104, underlineLast, start = 4}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: "absolute", top, left: 80, right: 80, fontFamily: FONT}}>
      {lines.map((l, i) => {
        const o = fade(f, start + i * 10, start + i * 10 + 12);
        const last = underlineLast && i === lines.length - 1;
        return (
          <div key={i} style={{fontSize: size, fontWeight: 800, color: C.navy, lineHeight: 1.3, opacity: o, transform: `translateY(${(1 - o) * 40}px)`}}>
            <span style={{position: "relative"}}>
              {l}
              {last ? <span style={{position: "absolute", left: 0, bottom: -4, height: 14, background: C.orange, width: `${interpolate(f, [start + i * 10 + 10, start + i * 10 + 28], [0, 100], {...clamp, easing: Easing.out(Easing.cubic)})}%`}} /> : null}
            </span>
          </div>
        );
      })}
    </div>
  );
};

/** 달력 넘김: 1~6월 한 장씩 넘어가며 '공채 없음' 도장, 8월에서 주황 원 */
const Calendar: React.FC<{top: number}> = ({top}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pages = ["1월", "2월", "3월", "4월", "5월", "6월", "8월"];
  const T0 = 16;
  const STEP = 12;
  return (
    <div style={{position: "absolute", top, left: 240, width: 600, height: 520, perspective: 1600, fontFamily: FONT}}>
      <div style={{position: "absolute", inset: 0, background: C.navy, borderRadius: 36, transform: "translateY(14px)", opacity: 0.12}} />
      {pages.map((m, i) => {
        const flipAt = T0 + i * STEP;
        const last = i === pages.length - 1;
        const rot = last ? 0 : interpolate(f, [flipAt, flipAt + 9], [0, -100], {...clamp, easing: Easing.in(Easing.quad)});
        const stampS = spring({frame: f - (flipAt - 7), fps, config: {damping: 8, stiffness: 160}});
        if (i > 0 && f < T0 + (i - 1) * STEP) return null;
        return (
          <div key={i} style={{position: "absolute", inset: 0, transformOrigin: "top", transform: `rotateX(${rot}deg)`, zIndex: pages.length - i, backfaceVisibility: "hidden",
            background: C.card, borderRadius: 36, boxShadow: "0 14px 40px rgba(16,37,66,0.16)", overflow: "hidden", display: rot < -95 ? "none" : "block"}}>
            <div style={{height: 110, background: last ? C.orange : C.navy, color: "#fff", fontSize: 44, fontWeight: 800, display: "flex", alignItems: "center", justifyContent: "center", letterSpacing: 6}}>2027</div>
            <div style={{textAlign: "center", fontSize: 220, fontWeight: 800, color: last ? C.orange : C.navy, marginTop: 40, lineHeight: 1}}>{m}</div>
            {!last ? (
              <div style={{position: "absolute", left: 90, right: 90, bottom: 56, textAlign: "center", border: `10px solid ${C.orange}`, color: C.orange, borderRadius: 18, fontSize: 64, fontWeight: 800, padding: "4px 0",
                transform: `rotate(-6deg) scale(${Math.max(0, Math.min(1.1, stampS))})`, opacity: stampS > 0.05 ? 1 : 0}}>공채 없음</div>
            ) : null}
            {last ? (
              <svg width={600} height={520} style={{position: "absolute", left: 0, top: 0}}>
                <ellipse cx={300} cy={300} rx={230} ry={150} fill="none" stroke={C.orange} strokeWidth={12} strokeLinecap="round" strokeDasharray={1500} strokeDashoffset={interpolate(f, [flipAt, flipAt + 22], [1500, 0], clamp)} />
              </svg>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

const Hook: React.FC<{s: Scene}> = ({s}) => (
  <AbsoluteFill style={{background: C.bg}}>
    <Kinetic lines={s.lines} top={170} size={100} underlineLast />
    <Calendar top={760} />
  </AbsoluteFill>
);

const Basis: React.FC<{s: Scene}> = ({s}) => {
  const f = useCurrentFrame();
  const years = ["2024", "2025", "2026", "2027"];
  const H = 190;
  const idx = interpolate(f, [8, 80], [0, 3], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const chips = ["한국종합기술", "도화", "유신", "건화", "KG엔지니어링", "삼안", "동명기술공단"];
  return (
    <AbsoluteFill style={{background: C.bg, fontFamily: FONT}}>
      <Kinetic lines={[s.lines[0]]} top={170} size={92} underlineLast />
      <div style={{position: "absolute", top: 440, left: 240, width: 600, height: H, overflow: "hidden", background: C.card, borderRadius: 36, boxShadow: "0 12px 36px rgba(16,37,66,0.12)"}}>
        <div style={{transform: `translateY(${-idx * H}px)`}}>
          {years.map((y, i) => (
            <div key={y} style={{height: H, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 150, fontWeight: 800, color: i === 3 ? C.orange : C.navy}}>{y}</div>
          ))}
        </div>
      </div>
      <div style={{position: "absolute", top: 700, left: 0, right: 0, textAlign: "center", fontSize: 46, fontWeight: 800, color: C.sub, opacity: fade(f, 40)}}>2024 · 2025 · 2026 공고 분석 → 2027 예측</div>
      <div style={{position: "absolute", top: 840, left: 90, right: 90, display: "flex", flexWrap: "wrap", gap: 20, justifyContent: "center"}}>
        {chips.map((c, i) => {
          const sp = spring({frame: f - 30 - i * 5, fps: 30, config: {damping: 11}});
          return (
            <div key={c} style={{transform: `scale(${Math.max(0, sp)})`, background: i % 2 ? C.card : C.navy, color: i % 2 ? C.navy : "#fff", border: `4px solid ${C.navy}`, borderRadius: 999, padding: "14px 34px", fontSize: 46, fontWeight: 800}}>{c}</div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Check: React.FC<{p: number; size?: number}> = ({p, size = 80}) => (
  <svg width={size} height={size} viewBox="0 0 80 80">
    <circle cx={40} cy={40} r={36} fill={C.orange} />
    <path d="M22 42 L35 55 L58 28" stroke="#fff" strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={80} strokeDashoffset={80 * (1 - p)} />
  </svg>
);

/** 공고 캡처: 아래에서 슬라이드 인 + 형광펜이 그어짐 */
const Capture: React.FC<{src: string; top: number; w: number; h: number; hl: {x: number; y: number; w: number; h: number; at: number}[]; label: string}> = ({src, top, w, h, hl, label}) => {
  const f = useCurrentFrame();
  const S = 960 / w;
  const sp = spring({frame: f - 64, fps: 30, config: {damping: 14}});
  const v = Math.min(1, Math.max(0, sp));
  return (
    <div style={{position: "absolute", left: 60, top: top + (1 - v) * 260, opacity: v, fontFamily: FONT}}>
      <div style={{position: "relative", width: 960, height: h * S, borderRadius: 20, overflow: "hidden", border: "4px solid #D9D2C3", boxShadow: "0 12px 36px rgba(16,37,66,0.16)", background: "#fff"}}>
        <img src={staticFile(src)} style={{width: 960, height: h * S, display: "block"}} />
        {hl.map((r, i) => (
          <div key={i} style={{position: "absolute", left: r.x * S - 8, top: r.y * S - 4, height: r.h * S + 8, width: (r.w * S + 16) * interpolate(f, [r.at, r.at + 14], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)}), background: "rgba(255,122,26,0.45)", mixBlendMode: "multiply", borderRadius: 6}} />
        ))}
      </div>
      <div style={{marginTop: 14, fontSize: 30, fontWeight: 700, color: C.sub}}>{label}</div>
    </div>
  );
};

const Quals: React.FC<{s: Scene}> = ({s}) => {
  const f = useCurrentFrame();
  const rows = s.lines.slice(1).map((l) => l.replace(/^자격:\s*/, ""));
  return (
    <AbsoluteFill style={{background: C.bg, fontFamily: FONT}}>
      <div style={{position: "absolute", top: 150, left: 80, fontSize: 40, fontWeight: 800, color: C.orange, letterSpacing: 2}}>지원 자격</div>
      <Kinetic lines={[s.lines[0]]} top={200} size={104} underlineLast />
      <div style={{position: "absolute", top: 480, left: 70, right: 70, display: "flex", flexDirection: "column", gap: 40}}>
        {rows.map((r, i) => {
          const sp = spring({frame: f - 16 - i * 22, fps: 30, config: {damping: 12}});
          const v = Math.min(1, Math.max(0, sp));
          return (
            <div key={i} style={{transform: `translateX(${(1 - v) * 300}px)`, opacity: v, background: C.card, borderRadius: 32, padding: "36px 40px", display: "flex", alignItems: "center", gap: 30, boxShadow: "0 12px 36px rgba(16,37,66,0.12)"}}>
              <div style={{transform: `scale(${v}) rotate(${(1 - v) * -30}deg)`}}>
                <Check p={interpolate(f, [30 + i * 22, 44 + i * 22], [0, 1], clamp)} size={110} />
              </div>
              <div style={{fontSize: 54, fontWeight: 800, color: C.navy, lineHeight: 1.25}}>{r}</div>
            </div>
          );
        })}
      </div>
      <Capture src="capture_kunhwa.png" top={940} w={700} h={130} hl={[{x: 51, y: 6, w: 184, h: 22, at: 100}, {x: 51, y: 106, w: 176, h: 22, at: 126}]} label="출처: 건화 2027년도 신입사원(공채) 공고 · 2026.10" />
    </AbsoluteFill>
  );
};

const Todo: React.FC<{s: Scene}> = ({s}) => {
  const f = useCurrentFrame();
  const items = s.lines.slice(1, 3).map((l) => l.replace(/^\d\.\s*/, ""));
  return (
    <AbsoluteFill style={{background: C.bg, fontFamily: FONT}}>
      <Kinetic lines={[s.lines[0]]} top={170} size={110} underlineLast />
      <div style={{position: "absolute", top: 460, left: 80, right: 80, display: "flex", flexDirection: "column", gap: 44}}>
        {items.map((t, i) => (
          <div key={i} style={{display: "flex", alignItems: "center", gap: 36, opacity: fade(f, 10 + i * 18)}}>
            <div style={{width: 110, height: 110, borderRadius: 28, border: `8px solid ${C.navy}`, background: C.card, display: "flex", alignItems: "center", justifyContent: "center"}}>
              <Check p={interpolate(f, [34 + i * 26, 48 + i * 26], [0, 1], clamp)} size={86} />
            </div>
            <div style={{fontSize: 62, fontWeight: 800, color: C.navy}}>{t}</div>
          </div>
        ))}
      </div>
      <div style={{position: "absolute", top: 900, left: 80, background: C.orange, color: "#fff", fontSize: 54, fontWeight: 800, padding: "16px 40px", borderRadius: 999, opacity: fade(f, 90), transform: `translateY(${(1 - fade(f, 90)) * 30}px)`}}>{s.lines[3]}</div>
    </AbsoluteFill>
  );
};

const Cta: React.FC<{s: Scene}> = ({s}) => {
  const f = useCurrentFrame();
  const pulse = 1 + 0.06 * Math.sin(f / 5);
  const sp = spring({frame: f - 6, fps: 30, config: {damping: 10}});
  return (
    <AbsoluteFill style={{background: C.bg, fontFamily: FONT, alignItems: "center"}}>
      <div style={{marginTop: 300, transform: `scale(${Math.max(0, sp)})`, width: 260, height: 260, borderRadius: 130, background: C.navy, display: "flex", alignItems: "center", justifyContent: "center"}}>
        <svg width={170} height={170} viewBox="0 0 100 100">
          <path d="M50 8 C30 8 20 24 20 38 C20 58 50 90 50 90 C50 90 80 58 80 38 C80 24 70 8 50 8Z" fill={C.orange} />
          <circle cx={50} cy={38} r={12} fill={C.navy} />
        </svg>
      </div>
      <div style={{marginTop: 40, fontSize: 76, fontWeight: 800, color: C.navy, opacity: fade(f, 14)}}>토목취업지도</div>
      <div style={{marginTop: 50, background: C.orange, color: "#fff", fontSize: 66, fontWeight: 800, padding: "20px 56px", borderRadius: 999, opacity: fade(f, 26), transform: `scale(${pulse})`}}>{s.lines[0]}</div>
      <div style={{marginTop: 40, fontSize: 48, fontWeight: 700, color: C.sub, opacity: fade(f, 40)}}>{s.lines[1]}</div>
    </AbsoluteFill>
  );
};

/** 장면 전환: 주황 면이 쓸고 지나감 */
const Wipe: React.FC = () => {
  const f = useCurrentFrame();
  const x = interpolate(f, [0, 14], [0, 110], {...clamp, easing: Easing.inOut(Easing.cubic)});
  if (f > 15) return null;
  return <AbsoluteFill style={{background: C.orange, transform: `translateX(${x}%)`}} />;
};

const SceneView: React.FC<{s: Scene}> = ({s}) => {
  if (s.id === "hook") return <Hook s={s} />;
  if (s.id === "basis") return <Basis s={s} />;
  if (s.id === "todo") return <Todo s={s} />;
  if (s.id === "cta") return <Cta s={s} />;
  if (s.id === "item4") return <Quals s={s} />;
  const t = (s as any).track;
  return <MonthTrack org={t.org} years={t.years} predict={t.pm} predLabel={t.pred} note={t.note} quals={t.quals} idx={`0${s.id.slice(-1)}`} />;
};

const TH = (data as any).thumb as {badge: string; corner: string; lines: {text: string; size: number}[]; sub: {text: string; size: number}[]};

const Thumb: React.FC = () => (
  <AbsoluteFill style={{background: C.bg, padding: 60, fontFamily: FONT}}>
    <div style={{flex: 1, background: C.card, borderRadius: 48, boxShadow: "0 12px 40px rgba(16,37,66,0.12)", position: "relative", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center"}}>
      <div style={{position: "absolute", top: 50, left: 50, background: C.orange, color: "#fff", fontWeight: 800, fontSize: 48, padding: "10px 40px", borderRadius: 999}}>{TH.badge}</div>
      <div style={{position: "absolute", top: 60, right: 50, color: C.sub, fontWeight: 800, fontSize: 48}}>{TH.corner}</div>
      <div style={{textAlign: "center"}}>
        {TH.lines.map((l, i) => (
          <div key={i} style={{fontSize: l.size, fontWeight: 800, color: C.navy, lineHeight: 1.15}}>
            {i === TH.lines.length - 1 ? <span style={{borderBottom: `24px solid ${C.orange}`, paddingBottom: 6}}>{l.text}</span> : l.text}
          </div>
        ))}
      </div>
      <div style={{marginTop: 70, textAlign: "center"}}>
        {TH.sub.map((l, i) => <div key={i} style={{fontSize: l.size, fontWeight: 800, color: C.sub, lineHeight: 1.4}}>{l.text}</div>)}
      </div>
    </div>
  </AbsoluteFill>
);

const Captions: React.FC = () => {
  const {fps} = useVideoConfig();
  const t = useCurrentFrame() / fps - INTRO_SEC;
  const c = data.cues.find((x) => t >= x.start && t < x.end);
  if (!c) return null;
  return (
    <div style={{position: "absolute", left: 60, right: 60, bottom: 357, background: C.navy, borderRadius: 28, padding: "22px 20px", textAlign: "center",
      color: "#fff", fontFamily: FONT, fontWeight: 800, fontSize: 52, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{c.text}</div>
  );
};

export const MyComposition: React.FC = () => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: C.bg}}>
      {data.scenes.map((s, i) => {
        const from = Math.round((s.start + INTRO_SEC) * fps);
        const next = data.scenes[i + 1];
        const dur = Math.round(((next ? next.start : data.total) - s.start) * fps);
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur}>
            <SceneView s={s} />
            {i > 0 ? <Wipe /> : null}
            <Audio src={staticFile(`audio/${s.audio}`)} />
          </Sequence>
        );
      })}
      <div style={{position: "absolute", top: 60, left: 60, background: C.orange, color: "#fff", fontFamily: FONT, fontWeight: 800, fontSize: 36, padding: "8px 28px", borderRadius: 999}}>예측</div>
      <div style={{position: "absolute", top: 70, right: 60, color: C.sub, fontFamily: FONT, fontSize: 32}}>정보 기준일 {data.as_of}</div>
      <Sequence durationInFrames={Math.round(INTRO_SEC * fps)}><Thumb /></Sequence>
      <Captions />
    </AbsoluteFill>
  );
};
