import React from "react";
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from "remotion";

export const C = {bg: "#F6F1E7", navy: "#102542", orange: "#F26B21", sub: "#5B6B80", grid: "#D9D2C3", card: "#FFFFFF"};
const FONT = "'Malgun Gothic', 'Noto Sans KR', sans-serif";
const X0 = 250, STEP = 62, Y0 = 640, DY = 260;
const mx = (m: number) => X0 + (m - 1) * STEP;
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;

export type TrackProps = {org: string; years: {y: string; m: number}[]; predict: number; note?: string; advance?: boolean};

/** 날짜 이동 선 + 예측 펄스 + 앞당김 화살표 */
export const MonthTrack: React.FC<TrackProps> = ({org, years, predict, note, advance}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const rows = [...years.map((d) => ({label: d.y, m: d.m, pred: false})), {label: "2027", m: predict, pred: true}];
  const T = (i: number) => 24 + i * 36; // 행별 시작 프레임
  const pts = rows.map((r, i) => ({x: mx(r.m), y: Y0 + i * DY}));
  const head = interpolate(f, [0, 14], [0, 1], clamp);
  return (
    <AbsoluteFill style={{background: C.bg, fontFamily: FONT}}>
      <div style={{position: "absolute", top: 130, left: 80, right: 80, opacity: head, transform: `translateY(${(1 - head) * -20}px)`}}>
        <div style={{fontSize: 40, fontWeight: 800, color: C.orange, letterSpacing: 2}}>접수 시기 이동</div>
        <div style={{fontSize: 96, fontWeight: 800, color: C.navy, lineHeight: 1.15}}>{org}</div>
        <div style={{height: 10, width: interpolate(f, [6, 26], [0, 220], {...clamp, easing: Easing.out(Easing.cubic)}), background: C.orange, marginTop: 10}} />
      </div>
      {/* 월 눈금 */}
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        {rows.map((r, i) => {
          const o = interpolate(f, [T(i) - 8, T(i)], [0, 1], clamp);
          const y = Y0 + i * DY;
          return (
            <g key={i} opacity={o}>
              <line x1={mx(1) - 20} x2={mx(12) + 20} y1={y} y2={y} stroke={C.grid} strokeWidth={4} strokeLinecap="round" />
              {Array.from({length: 12}, (_, k) => (
                <g key={k}>
                  <line x1={mx(k + 1)} x2={mx(k + 1)} y1={y - 8} y2={y + 8} stroke={C.grid} strokeWidth={3} />
                  {(k + 1) % 3 === 1 && Math.abs(k + 1 - r.m) > 1 ? <text x={mx(k + 1)} y={y + 66} textAnchor="middle" fontSize={28} fill={C.sub} fontWeight={700}>{k + 1}월</text> : null}
                </g>
              ))}
              <text x={70} y={y + 14} fontSize={46} fontWeight={800} fill={r.pred ? C.orange : C.navy}>{r.label}</text>{r.pred ? <text x={70} y={y + 58} fontSize={32} fontWeight={800} fill={C.orange}>예측</text> : null}
            </g>
          );
        })}
        {/* 이동 선: 점에서 점으로 그려짐 */}
        {pts.slice(1).map((p, i) => {
          const a = pts[i];
          const len = Math.hypot(p.x - a.x, p.y - a.y);
          const pr = interpolate(f, [T(i + 1) - 14, T(i + 1) + 6], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
          const pred = i === pts.length - 2;
          return <line key={i} x1={a.x} y1={a.y} x2={p.x} y2={p.y} stroke={pred ? C.orange : C.navy} strokeWidth={8} strokeLinecap="round"
            strokeDasharray={pred ? "6 18" : `${len}`} strokeDashoffset={pred ? 0 : len * (1 - pr)} opacity={pred ? (pr > 0 ? 1 : 0) : 1} style={pred ? {clipPath: undefined} : undefined} />;
        })}
        {/* 점 */}
        {pts.map((p, i) => {
          const pred = rows[i].pred;
          const s = spring({frame: f - T(i), fps, config: {damping: 9, stiffness: 140}});
          const r = (pred ? 34 : 24) * Math.max(0, s);
          const pulse = pred ? ((f - T(i) - 6) % 45) / 45 : 0;
          return (
            <g key={i}>
              {pred && f > T(i) + 6 ? <circle cx={p.x} cy={p.y} r={34 + pulse * 70} fill="none" stroke={C.orange} strokeWidth={6} opacity={1 - pulse} /> : null}
              <circle cx={p.x} cy={p.y} r={r} fill={pred ? C.orange : C.navy} stroke={C.bg} strokeWidth={6} />
            </g>
          );
        })}
      </svg>
      {/* 월 라벨 풍선 */}
      {pts.map((p, i) => {
        const pred = rows[i].pred;
        const s = spring({frame: f - T(i) - 4, fps, config: {damping: 12}});
        return (
          <div key={i} style={{position: "absolute", left: p.x, top: p.y - 120, transform: `translateX(-50%) scale(${Math.max(0, s)})`, background: pred ? C.orange : C.navy, color: "#fff",
            fontWeight: 800, fontSize: pred ? 50 : 40, padding: pred ? "8px 28px" : "4px 22px", borderRadius: 999, whiteSpace: "nowrap"}}>{rows[i].m}월{pred ? " 예상" : ""}</div>
        );
      })}
      {/* 앞당김 화살표 */}
      {advance ? rows.slice(1).map((r, i) => {
        const d = rows[i].m - r.m;
        if (d <= 0) return null;
        const o = interpolate(f, [T(i + 1) + 8, T(i + 1) + 20], [0, 1], clamp);
        const y = Y0 + (i + 0.5) * DY;
        const xa = mx(rows[i].m), xb = mx(r.m);
        const xm = (xa + xb) / 2;
        return (
          <div key={i} style={{opacity: o}}>
            <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
              <path d={`M ${xa + 36} ${y} L ${xb + 14} ${y}`} stroke={C.orange} strokeWidth={6} strokeLinecap="round" fill="none" />
              <path d={`M ${xb + 14} ${y} l 22 -16 M ${xb + 14} ${y} l 22 16`} stroke={C.orange} strokeWidth={6} strokeLinecap="round" fill="none" />
            </svg>
            <div style={{position: "absolute", left: Math.max(xm + 60, 640), top: y - 28, color: C.orange, fontWeight: 800, fontSize: 40, background: C.bg, padding: "0 10px"}}>{d}개월 빨라짐</div>
          </div>
        );
      }) : null}
      {note ? <div style={{position: "absolute", left: 80, right: 80, top: Y0 + 3 * DY + 120, fontSize: 40, color: C.sub, fontWeight: 700, opacity: interpolate(f, [T(3) + 20, T(3) + 36], [0, 1], clamp)}}>{note}</div> : null}
    </AbsoluteFill>
  );
};
