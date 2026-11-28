import React from "react";
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig, interpolate} from "remotion";
import data from "../public/data.json";

const B = data.brand;
const FONT = "'Malgun Gothic', 'Noto Sans KR', sans-serif";

const Scene: React.FC<{lines: string[]; id: string}> = ({lines, id}) => {
  const frame = useCurrentFrame();
  const [title, ...rest] = lines;
  const isCard = id.startsWith("item");
  return (
    <AbsoluteFill style={{padding: "170px 60px 0"}}>
      <div style={{background: B.card, borderRadius: 40, padding: "60px 50px", boxShadow: "0 12px 40px rgba(16,37,66,0.12)", fontFamily: FONT}}>
        <div style={{fontSize: isCard ? 76 : 70, fontWeight: 800, color: B.text, textAlign: "center", lineHeight: 1.25, borderBottom: `4px solid ${B.bg}`, paddingBottom: 30, whiteSpace: "pre-wrap"}}>{title}</div>
        <div style={{marginTop: 36, display: "flex", flexDirection: "column", gap: 22}}>
          {rest.map((r, i) => {
            const o = interpolate(frame, [i * 6, i * 6 + 12], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
            const hl = r.startsWith("2027 예상");
            return (
              <div key={i} style={{opacity: o, transform: `translateY(${(1 - o) * 20}px)`, textAlign: "center", fontSize: hl ? 52 : 42, fontWeight: hl ? 800 : 600,
                color: hl ? B.white : B.subtext, background: hl ? B.orange : "transparent", borderRadius: 999, padding: hl ? "14px 30px" : 0, alignSelf: "center"}}>{r}</div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const INTRO_SEC = 1;

const Thumb: React.FC = () => (
  <AbsoluteFill style={{background: B.bg, padding: 60, fontFamily: FONT}}>
    <div style={{flex: 1, background: B.card, borderRadius: 48, boxShadow: "0 12px 40px rgba(16,37,66,0.12)", position: "relative", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center"}}>
      <div style={{position: "absolute", top: 50, left: 50, background: B.orange, color: "#fff", fontWeight: 800, fontSize: 48, padding: "10px 40px", borderRadius: 999}}>예측</div>
      <div style={{position: "absolute", top: 60, right: 50, color: B.subtext, fontWeight: 800, fontSize: 48}}>2027 상반기</div>
      <div style={{fontSize: 260, fontWeight: 800, color: B.text, lineHeight: 1.15, textAlign: "center", borderBottom: `24px solid ${B.orange}`, paddingBottom: 10}}>공채<br />언제?</div>
      <div style={{marginTop: 70, fontSize: 56, fontWeight: 800, color: B.subtext, textAlign: "center", lineHeight: 1.4}}>토목 공기업<br />기관별 시기·어학·자격</div>
    </div>
  </AbsoluteFill>
);

const Captions: React.FC = () => {
  const {fps} = useVideoConfig();
  const t = useCurrentFrame() / fps - INTRO_SEC;
  const c = data.cues.find((x) => t >= x.start && t < x.end);
  if (!c) return null;
  return (
    <div style={{position: "absolute", left: 60, right: 60, top: 960, background: B.navy, borderRadius: 28, padding: "30px 20px", textAlign: "center",
      color: "#fff", fontFamily: FONT, fontWeight: 800, fontSize: 58, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{c.text}</div>
  );
};

export const MyComposition: React.FC = () => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: B.bg}}>
      <div style={{position: "absolute", top: 60, left: 60, background: B.orange, color: "#fff", fontFamily: FONT, fontWeight: 800, fontSize: 36, padding: "8px 28px", borderRadius: 999}}>예측</div>
      <div style={{position: "absolute", top: 70, right: 60, color: B.subtext, fontFamily: FONT, fontSize: 32}}>정보 기준일 {data.as_of}</div>
      {data.scenes.map((s, i) => {
        const from = Math.round((s.start + INTRO_SEC) * fps);
        const next = data.scenes[i + 1];
        const dur = Math.round(((next ? next.start : data.total) - s.start) * fps);
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur}>
            <Scene lines={s.lines} id={s.id} />
            <Audio src={staticFile(`audio/${s.audio}`)} />
          </Sequence>
        );
      })}
      <Sequence durationInFrames={Math.round(INTRO_SEC * fps)}><Thumb /></Sequence>
      <Captions />
    </AbsoluteFill>
  );
};
