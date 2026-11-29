import React from "react";
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from "remotion";

export const C = {bg: "#F6F1E7", navy: "#102542", orange: "#F26B21", sub: "#5B6B80", grid: "#D9D2C3", card: "#FFFFFF"};
const FONT = "'Malgun Gothic', 'Noto Sans KR', sans-serif";
const X0 = 250, STEP = 62, Y0 = 500, DY = 215;
const mx = (m: number) => X0 + (m - 1) * STEP;
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;

export type TrackProps = {org: string; years: {y: string; m: number; label?: string}[]; predict: number; predLabel?: string; note?: string; advance?: boolean; idx?: string; quals?: {org: string; req: string; pref: string}[]};

/** 날짜 이동 선 + 예측 펄스 + 앞당김 화살표 */
export const MonthTrack: React.FC<TrackProps> = ({org, years, predict, predLabel, note, advance, idx, quals}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const rows = [...years.map((d) => ({label: d.y, m: d.m, txt: d.label || `${d.m}월`, pred: false})), {label: "2027", m: predict, txt: predLabel || `${predict}월`, pred: true}];
  const T = (i: number) => 24 + i * 36; // 행별 시작 프레임
  const pts = rows.map((r, i) => ({x: mx(r.m), y: Y0 + i * DY}));
  const head = interpolate(f, [0, 14], [0, 1], clamp);
  const OUT0 = T(3) + 56; // 연도 막대가 사라지기 시작하는 프레임
  const barO = quals && quals.length ? interpolate(f, [OUT0, OUT0 + 14], [1, 0], clamp) : 1;
  const qIn = (i: number) => OUT0 + 18 + i * 12;
  const showQ = !!(quals && quals.length) && barO < 1;
  const qo = interpolate(f, [OUT0 + 4, OUT0 + 18], [0, 1], clamp);
  return (
    <AbsoluteFill style={{background: C.bg, fontFamily: FONT}}>
      <div style={{position: "absolute", top: 150, left: 80, right: 80, opacity: head, transform: `translateY(${(1 - head) * -20}px)`}}>
        <div style={{fontSize: 40, fontWeight: 800, color: C.orange, letterSpacing: 2}}>{showQ ? <span style={{opacity: qo}}>지원 자격 · 우대 (지난 공고 기준)</span> : "접수 시기 이동"}{idx ? <span style={{float: "right", color: C.navy, fontSize: 56}}>{idx}<span style={{fontSize: 34, color: C.sub}}> / 03</span></span> : null}</div>
        <div style={{fontSize: org.length <= 9 ? 96 : org.length <= 15 ? 72 : 46, fontWeight: 800, color: C.navy, lineHeight: 1.15}}>{org}</div>
        <div style={{height: 10, width: interpolate(f, [6, 26], [0, 220], {...clamp, easing: Easing.out(Easing.cubic)}), background: C.orange, marginTop: 10}} />
      </div>
      <AbsoluteFill style={{opacity: barO}}>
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
            fontWeight: 800, fontSize: pred ? 50 : 40, padding: pred ? "8px 28px" : "4px 22px", borderRadius: 999, whiteSpace: "nowrap"}}>{rows[i].txt}{pred ? " 예상" : ""}</div>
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
      {note ? <div style={{position: "absolute", left: 80, right: 80, top: Y0 + 3 * DY + 130, fontSize: 40, color: C.sub, fontWeight: 700, opacity: interpolate(f, [T(3) + 20, T(3) + 36], [0, 1], clamp)}}>{note}</div> : null}
      </AbsoluteFill>
      {showQ && quals ? (
        <div style={{position: "absolute", left: 60, right: 60, top: Y0 - 40, display: "flex", flexDirection: "column", gap: 28}}>
          {quals.map((q, i) => {
            const e = spring({frame: f - qIn(i), fps, config: {damping: 14}});
            const solo = quals.length === 1;
            return (
              <div key={i} style={{opacity: Math.min(1, Math.max(0, e)), transform: `translateY(${(1 - Math.min(1, Math.max(0, e))) * 40}px)`, background: C.card, borderLeft: `14px solid ${C.orange}`, borderRadius: 24, padding: solo ? "48px 44px" : "30px 40px", boxShadow: "0 6px 24px rgba(16,37,66,0.10)"}}>
                {solo ? null : <div style={{fontSize: 52, fontWeight: 800, color: C.navy, marginBottom: 14}}>{q.org}</div>}
                {[["필수", q.req, C.navy], ["우대", q.pref, C.orange]].map(([k0, v0, col], j) => { const lp = v0.includes("=") ? v0.split("=") : [k0, v0]; const k = lp[0], v = lp[1]; return (
                  <div key={j} style={{display: "flex", alignItems: "center", gap: 22, marginTop: j ? (solo ? 36 : 14) : 0}}>
                    <div style={{background: col, color: "#fff", fontWeight: 800, fontSize: solo ? 44 : 36, padding: "4px 22px", borderRadius: 999, flexShrink: 0}}>{k}</div>
                    <div style={{fontSize: solo ? 52 : 42, fontWeight: 700, color: C.navy, lineHeight: 1.25}}>{v}</div>
                  </div>
                ); })}
              </div>
            );
          })}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
