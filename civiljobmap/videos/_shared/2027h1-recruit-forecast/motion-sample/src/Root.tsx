import React from "react";
import {Composition, Series} from "remotion";
import {MonthTrack} from "./MonthTrack";

const S: React.FC = () => (
  <Series>
    <Series.Sequence durationInFrames={210}><MonthTrack org="도화·유신·건화" years={[{y: "2024", m: 10}, {y: "2025", m: 10}, {y: "2026", m: 10}]} predict={10} note="3년 연속 10월 접수" /></Series.Sequence>
    <Series.Sequence durationInFrames={210}><MonthTrack org="한국도로공사" years={[{y: "2024", m: 7}, {y: "2025", m: 6}, {y: "2026", m: 3}]} predict={3} advance note="해마다 앞당겨지는 중" /></Series.Sequence>
  </Series>
);
export const RemotionRoot: React.FC = () => <Composition id="Sample" component={S} durationInFrames={420} fps={30} width={1080} height={1920} />;
